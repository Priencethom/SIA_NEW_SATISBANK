"""Real isolated persistence, access control, restoration, integrity and failure checks."""
import sys,json,re
from datetime import datetime
from unittest.mock import patch
from urllib.parse import urlsplit,parse_qs
from bs4 import BeautifulSoup
from werkzeug.datastructures import MultiDict
from mysql.connector import Error
from snapshot_bookmarks import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG,get_db_connection
from fixtures import create,client_for,PASSWORD
import comparison_store as store
import module_data as data
from bookmarks_data import context,saved_date
checks={}
def check(n,v):checks[n]=bool(v)
def soup(r):return BeautifulSoup(r.data,"html.parser")
with snapshot.isolated() as dbname:
    DB_CONFIG["database"]=dbname;app.testing=True
    a,email=create(dbname);b,_=create(dbname)
    client=client_for(app,a);other=client_for(app,b)
    def post(path,values,c=client,csrf=True,follow=False):
        c.get("/save-banks")
        with c.session_transaction() as s:token=s.get("csrf_token")
        return c.post(path,data=MultiDict([("csrf_token",token)]+list(values.items())) if csrf and not isinstance(values,MultiDict) else MultiDict([("csrf_token",token)]+list(values.items(multi=True))) if csrf else values,follow_redirects=follow)
    def banks(user=a):
        with get_db_connection() as c:return data.saved_banks(c,user)
    def comparisons(user=a):
        with get_db_connection() as c:return store.list_saved(c,user)
    empty=client.get("/save-banks");page=soup(empty)
    check("initial title and purpose",b"Bookmarks" in empty.data and b"Access your favorite banks and saved bank comparisons." in empty.data)
    check("default banks tab",page.select_one("[data-bm-tab=banks]")["aria-selected"]=="true")
    check("two independent empty states",bool(page.select_one("[data-bm-panel=banks]")) and "No Saved Comparisons at the Moment" in page.get_text())
    check("actual zero summary",all(n.get_text()=="0" for n in page.select("[data-bm-total]")))
    check("no unnecessary empty search",not page.select("#bm-search"))
    check("browse canonical profile and compare routes",bool(page.select('a[href="/bank-profile"]')) and bool(page.select('a[href="/comparison"]')))
    for args in ("tab=bad","tab=banks&tab=comparisons","user_id="+str(b)):
        check("invalid query "+args,client.get("/save-banks?"+args).status_code==400)
    check("guest login required",app.test_client().get("/save-banks").status_code==302)
    guest=app.test_client()
    with guest.session_transaction() as s:s["guest"]=True
    check("explicit guest denied",guest.get("/save-banks").status_code==302)
    check("CSRF save bank",post("/save-banks",dict(action="save",bank="SB-001"),csrf=False).status_code==400)
    for key in ("user_id","owner_id","user"):
        check("tampered owner "+key,post("/save-banks",dict(action="save",bank="SB-001",**{key:b})).status_code==400)
    check("invalid bank rejected",post("/save-banks",dict(action="save",bank="BAD")).status_code==400)
    check("invalid action rejected",post("/save-banks",dict(action="drop",bank="SB-001")).status_code==400)
    check("save canonical bank",post("/save-banks",dict(action="save",bank="SB-001")).status_code==302 and len(banks())==1)
    original=banks()[0]
    post("/save-banks",dict(action="save",bank="SB-001"))
    check("bank duplicate preserves timestamp",len(banks())==1 and banks()[0]["created_at"]==original["created_at"])
    check("bank actual timestamp supported",isinstance(original["created_at"],datetime) and original["saved_epoch"] is not None)
    populated=soup(client.get("/save-banks"))
    check("bank canonical link",bool(populated.select('a[href="/bank-profile?bank=SB-001"]')))
    check("no fake satisfaction or classification",b"Overall Satisfaction:" in client.get("/save-banks").data and "N/A" in populated.select_one(".bm-bank").get_text())
    check("own bank only",len(populated.select("[data-bm-bank]"))==1 and not soup(other.get("/save-banks")).select("[data-bm-bank]"))
    check("bank profile saved icon",soup(client.get("/bank-profile?bank=SB-001")).select_one("[data-bookmark-button]")["aria-pressed"]=="true")
    check("invalid profile identifier rejected",client.get("/bank-profile?bank=BAD").status_code==400)
    check("profile data unavailable bookmark retained",bool(soup(client.get("/save-banks")).select("[data-bm-bank]")) and len(banks())==1)
    check("missing date no invention",saved_date(None)=="Date unavailable")
    # A valid bank may be saved through each existing consumer, never a second table.
    check("Bank Profile shared save",post("/bank-profile?bank=SB-002",dict(bank="SB-002",action="save")).status_code==302 and len(banks())==2)
    check("Recommendations shared save",post("/recommendations",dict(bank="SB-006",action="save")).status_code==302 and len(banks())==3)
    check("recommendation duplicate safe",post("/recommendations",dict(bank="SB-006",action="save")).status_code==302 and len(banks())==3)
    check("profile exact bookmark tooltip",soup(client.get("/bank-profile?bank=SB-002")).select_one("[data-bookmark-button]")["title"]=="Remove from Bookmarks")
    check("removal requires confirmation",post("/save-banks",dict(kind="bank",record="SB-001",action="remove")).status_code==400 and len(banks())==3)
    check("another account cannot remove own bookmark",post("/save-banks",dict(kind="bank",record="SB-001",action="remove",confirm="yes"),c=other).status_code==404 and len(banks())==3)
    for order,service,title in [(["SB-002","SB-001"],"","Two"),(["SB-006","SB-001","SB-002"],"SVC_SAVINGS","Three")]:
        result=post("/comparison",MultiDict([("comparison_action","save"),("service",service),("comparison_name",title)]+[("bank",k) for k in order]))
        check("save "+title+" comparison",result.status_code==302)
    records=comparisons();check("two comparison configurations stored",len(records)==2)
    two=next(r for r in records if len(r["banks"])==2);three=next(r for r in records if len(r["banks"])==3)
    check("actual original bank order",two["banks"]==["SB-002","SB-001"] and three["banks"]==["SB-006","SB-001","SB-002"])
    check("All Services null representation",two["service_id"] is None)
    check("actual creation timestamp",all(isinstance(r["created_at"],datetime) for r in records))
    post("/comparison",MultiDict([("comparison_action","save"),("comparison_name","Changed"),("bank","SB-001"),("bank","SB-002")]))
    again=next(r for r in comparisons() if r["comparison_id"]==two["comparison_id"])
    check("order insensitive duplicate no overwrite",len(comparisons())==2 and again["banks"]==two["banks"] and again["created_at"]==two["created_at"] and again["updated_at"]==two["updated_at"] and again["comparison_name"]=="Two")
    with client.session_transaction() as s:check("duplicate message",any("already saved" in m[1] for m in s.get("_flashes",[])))
    post("/comparison",MultiDict([("comparison_action","save"),("service","SVC_SAVINGS"),("bank","SB-002"),("bank","SB-001")]))
    check("different category distinct comparison",len(comparisons())==3)
    for values in (dict(bank=["SB-001","SB-001"]),dict(bank=["SB-001","BAD"]),dict(bank=["SB-001"]),dict(bank=["SB-001","SB-002"],service="BAD")):
        form=MultiDict([("comparison_action","save")])
        for k,v in values.items():
            for item in v if isinstance(v,list) else [v]:form.add(k,item)
        check("invalid comparison "+str(values),post("/comparison",form).status_code==400)
    check("comparison CSRF",post("/comparison",dict(comparison_action="save"),csrf=False).status_code==400)
    check("cross owner open opaque 404",other.get("/comparison?open="+str(two["comparison_id"])).status_code==404)
    check("cross owner remove opaque 404",post("/save-banks",dict(kind="comparison",record=two["comparison_id"],action="remove",confirm="yes",tab="comparisons"),c=other).status_code==404)
    check("other user comparison list private",not soup(other.get("/save-banks?tab=comparisons")).select("[data-bm-comparison]"))
    for record in (two,three):
        response=client.get("/comparison?open="+str(record["comparison_id"]))
        restored=parse_qs(urlsplit(response.location).query)
        check(str(len(record["banks"]))+" restore original order category",restored["bank"]==record["banks"] and restored.get("service",[""])[0]==(record["service_id"] or ""))
        result=client.get(response.location)
        check(str(len(record["banks"]))+" restored results current engine",result.status_code==200 and len(soup(result).select("[data-comp-bank-card]"))==len(record["banks"]))
        check(str(len(record["banks"]))+" saved button state",soup(result).select_one("#comp-save-form button").has_attr("disabled"))
    with patch("modules.comparison_store.validate",side_effect=store.ComparisonInputError("Saved bank or service category is unavailable.")):
        response=client.get("/comparison?open="+str(two["comparison_id"]))
        check("unavailable configuration retained explained",response.status_code==409 and b"Saved Comparison Unavailable" in response.data and len(comparisons())==3)
    for record in ("bad","0","-1","9"*100,"18446744073709551616"):
        check("bad comparison removal ID "+record[:22],post("/save-banks",dict(kind="comparison",record=record,action="remove",confirm="yes")).status_code==400)
    check("GET never removes",client.get("/save-banks?action=remove&bank=SB-001").status_code==200 and len(banks())==3)
    with patch("module_data.saved_banks",side_effect=Error("Private fictional database error")):
        fail=client.get("/save-banks");p=soup(fail)
        check("DB error not empty account",fail.status_code==503 and "Unable to Load Bookmarks" in p.get_text() and all(x.get_text()=="N/A" for x in p.select("[data-bm-total]")) and b"Private fictional" not in fail.data)
    with patch("app.mysql.connector.connect",side_effect=Error("Private fictional unavailable")):
        check("early auth DB failure specific",client.get("/save-banks").status_code==503 and b"Unable to Load Bookmarks" in client.get("/save-banks").data)
    with patch("mysql.connector.connection_cext.CMySQLConnection.commit",side_effect=Error("Fictional commit failure")):
        failure=post("/save-banks",dict(bank="SB-007",action="save"))
        check("failed bank save not success",failure.status_code==503)
    check("bank transaction rolled back",len(banks())==3)
    with patch("mysql.connector.connection_cext.CMySQLConnection.commit",side_effect=Error("Fictional commit failure")):
        failure=post("/comparison",MultiDict([("comparison_action","save"),("bank","SB-007"),("bank","SB-009")]))
        check("failed comparison save not success",failure.status_code==503)
    check("comparison transaction rolled back",len(comparisons())==3)
    # Verified research contract is only an in-memory test fixture.
    sys.path.insert(0,str(APP/"database/enhancements/nearby_banks_redesign/scripts"))
    from nearby_fixtures import bank_rows,measurements
    with patch("module_data.recommendation_rows",return_value=[dict(r,bank_classification="FICTIONAL VERIFIED TEST CLASS") for r in bank_rows()]),patch("module_data.satisfaction",return_value=measurements()):
        rated=soup(client.get("/save-banks"))
        check("eligible bank rating actual scale count", "4.50/5" in rated.select_one('[data-bm-bank="SB-001"]').get_text() and "25 valid observations" in rated.get_text())
        check("verified classification contract displayed","FICTIONAL VERIFIED TEST CLASS" in rated.get_text())
    with patch("module_data.recommendation_rows",return_value=bank_rows()),patch("module_data.satisfaction",return_value=measurements(True)):
        check("synthetic ratings excluded","4.50/5" not in soup(client.get("/save-banks")).get_text())
    # Malicious saved names escape in card and confirmation data attributes.
    with get_db_connection() as db,db.cursor() as cur:
        cur.execute("UPDATE sb_saved_comparisons SET comparison_name=%s WHERE comparison_id=%s",('<script>alert("test")</script>',two["comparison_id"]));db.commit()
    malicious=client.get("/save-banks?tab=comparisons")
    check("saved name XSS escaped",b'<script>alert("test")</script>' not in malicious.data and b"&lt;script&gt;" in malicious.data)
    removed=post("/save-banks",dict(kind="bank",record="SB-001",action="remove",confirm="yes"),follow=True)
    check("bank relationship removed only",removed.status_code==200 and len(banks())==2 and len(comparisons())==3)
    check("profile unsaved sync",soup(client.get("/bank-profile?bank=SB-001")).select_one("[data-bookmark-button]")["aria-pressed"]=="false")
    post("/save-banks",dict(kind="comparison",record=two["comparison_id"],action="remove",confirm="yes",tab="comparisons"))
    check("comparison removal preserves banks",len(comparisons())==2 and len(banks())==2)
    check("removed comparison reopened 404",client.get("/comparison?open="+str(two["comparison_id"])).status_code==404)
    for r in comparisons():post("/save-banks",dict(kind="comparison",record=r["comparison_id"],action="remove",confirm="yes",tab="comparisons"))
    check("last comparison removal empty",len(comparisons())==0 and "No Saved Comparisons at the Moment" in soup(client.get("/save-banks?tab=comparisons")).get_text())
    check("comparison unsaved sync after removal",not soup(client.get("/comparison?bank=SB-006&bank=SB-001&bank=SB-002&service=SVC_SAVINGS")).select_one("#comp-save-form button").has_attr("disabled"))
    # Persist one bank and comparison through actual logout/login.
    post("/comparison",MultiDict([("comparison_action","save"),("bank","SB-001"),("bank","SB-002")]))
    client.get("/logout");client.get("/login")
    with client.session_transaction() as state:token=state["csrf_token"]
    login=client.post("/login",data=dict(csrf_token=token,email=email,password=PASSWORD))
    check("actual login restores owned saved records",login.status_code==302 and len(soup(client.get("/save-banks")).select("[data-bm-bank]"))==2 and len(soup(client.get("/save-banks?tab=comparisons")).select("[data-bm-comparison]"))==1)
    for r in banks():post("/save-banks",dict(kind="bank",record=r["bank_id"],action="remove",confirm="yes"))
    check("last bank removal empty",not banks() and "No Saved Banks at the Moment" in soup(client.get("/save-banks")).get_text())
    with get_db_connection() as c:
        check("bank identities preserved",len(data.bank_identities(c))==49)
    # Existing bank/profile/nearby and recommendation modules remain navigable.
    for path in ("/dashboard","/bank-profile","/comparison","/recommendations","/nearby-banks","/analytics","/profile","/survey","/how-it-works"):
        check("preserved GET "+path,client.get(path).status_code==200)
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
 policy="All mutations exclusively in a unique disposable restore with two temporary accounts. No live user records exported or changed.")
(OUT/"validation/functional_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Functional",result["passed"],"passed;",result["failed"],"failed",flush=True)
if result["failed"]:raise AssertionError([n for n,v in checks.items() if not v])
