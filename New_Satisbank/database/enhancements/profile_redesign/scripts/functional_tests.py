"""Isolated Profile/account/onboarding integration; report booleans only, no private rows or credentials."""
import sys,json,secrets
from datetime import datetime
from unittest.mock import patch
from urllib.parse import urlencode
from bs4 import BeautifulSoup
from werkzeug.datastructures import MultiDict
from werkzeug.security import check_password_hash
from mysql.connector import Error
from snapshot_profile import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG,get_db_connection
from fixtures import create,client_for,PASSWORD
from profile_data import initials,view
from onboarding import load_catalog,get_user_preferences
import module_data as data
checks={}
def check(name,value):checks[name]=bool(value)
def soup(response):return BeautifulSoup(response.data,"html.parser")
with snapshot.isolated() as name:
    DB_CONFIG["database"]=name;app.testing=True
    user,email=create(name,address=None);target,target_email=create(name,"prospective",address="Other fictional private address")
    c=client_for(app,user);other=client_for(app,target)
    def record(uid=user):
        with get_db_connection() as db,db.cursor(dictionary=True) as cur:
            cur.execute("SELECT * FROM users WHERE id=%s",(uid,));return cur.fetchone()
    def pref():
        with get_db_connection() as db,db.cursor(dictionary=True) as cur:
            cur.execute("SELECT responses,updated_at FROM user_preferences WHERE user_id=%s",(user,));return cur.fetchone()
    def post(path,values,client=c,csrf=True,follow=False):
        client.get("/profile")
        with client.session_transaction() as s:token=s.get("csrf_token")
        if not token:
            client.get("/login")
            with client.session_transaction() as s:token=s.get("csrf_token")
        values=MultiDict(values)
        if csrf:values.add("csrf_token",token)
        return client.post(path,data=values,follow_redirects=follow)
    def personal(**extra):
        row=record();return dict(profile_action="edit_profile",full_name=row["full_name"],email=row["email"],address=row["address"] or "",**extra)
    def change(**extra):
        value=dict(profile_action="change_password",current_password=PASSWORD,new_password="new-"+secrets.token_urlsafe(24));value["confirm_new_password"]=value["new_password"];value.update(extra);return value
    page=soup(c.get("/profile"));account=record()
    check("exact title description","My Profile" in page.get_text() and "Manage your personal information, banking preferences and account settings." in page.get_text())
    check("actual account whitelist",account["full_name"] in page.get_text() and account["email"] in page.get_text() and account["password"] not in str(page))
    check("no other private account info",target_email not in str(page) and "Other fictional private address" not in page.get_text())
    check("NULL address honest state","Address not provided" in page.get_text() and record()["address"] is None)
    check("first two words initials",page.select_one("[data-profile-initials]").get_text()=="PT" and initials("Juan Dela Cruz")=="JD" and initials("Maria Santos")=="MS")
    check("single and unicode initials",initials("Alex")=="A" and initials("Àlex O'Neil")=="ÀO" and initials(None)=="?")
    check("all eight preference answers visible",all(label in page.get_text() for label in ("Client Type","Current Banks","Preferred Banking Services","Important Banking Factors","Service Quality Importance","Trust and Security Importance","Digital Banking Importance","Preferred Banking Access")))
    check("manual Other bank and service preserved","Fictional Community Bank" in page.get_text() and "Fictional Remittance Service" in page.get_text())
    check("no raw canonical IDs in visible labels","SB-001" not in page.get_text() and "SVC_SAVINGS" not in page.get_text())
    check("correct progress values and percentages",[e["aria-valuenow"] for e in page.select("[data-profile-rating]")]==["4","5","3"] and [e.select_one("span")["style"] for e in page.select("[data-profile-rating]")]==["width:80%","width:100%","width:60%"])
    check("only three importance ratings",len(page.select("[data-profile-rating]"))==3 and "Customer Loyalty" not in page.get_text())
    check("ratings disclosed as personal importance","not customer satisfaction" in page.get_text())
    check("preference date actual supported",bool(page.select_one("time[datetime]")) and isinstance(pref()["updated_at"],datetime))
    check("edit prepopulates current account",page.select_one("#profile_full_name")["value"]==account["full_name"] and page.select_one("#profile_email")["value"]==account["email"])
    check("passwords always empty",all(not e.get("value") for e in page.select("input[type=password]")))
    check("four independent visibility controls",len(page.select("[data-profile-password]"))==4)
    check("existing password policy reused",page.select_one("#new_password")["minlength"]=="15" and page.select_one("#new_password")["maxlength"]=="256")
    check("own cache protection",c.get("/profile").headers["Cache-Control"]=="no-store")
    for kind in ("anonymous","guest"):
        client=app.test_client()
        if kind=="guest":
            with client.session_transaction() as s:s["guest"]=True
        check(kind+" profile login guard",client.get("/profile").status_code==302)
    for field in ("user_id","owner_id","id","user","role"):
        values=personal();values[field]=target
        check("target injection rejected "+field,post("/profile",values).status_code==400 and c.get("/profile?"+urlencode({field:target})).status_code==400)
    check("other account remains unchanged",record(target)["email"]==target_email and record(target)["full_name"]=="Profile Test Account")
    check("CSRF profile and password",post("/profile",personal(),csrf=False).status_code==400 and post("/profile",change(),csrf=False).status_code==400)
    check("repeated input fields rejected",post("/profile",MultiDict([("profile_action","edit_profile"),("full_name","Name One"),("full_name","Name Two")])).status_code==400)
    for query in ("edit=1&password=1","edit=1&edit=1"):
        check("ambiguous dialog rejected "+query,c.get("/profile?"+query).status_code==400)
    before=record()
    values=personal();values["full_name"]="  Ana María O'Neil-Santos  "
    response=post("/profile",values)
    check("name update trims and preserves historic NULL",response.status_code==302 and record()["full_name"]=="Ana María O'Neil-Santos" and record()["address"] is None)
    page=soup(c.get("/profile"))
    check("initials regenerate","AM"==page.select_one("[data-profile-initials]").get_text())
    check("dynamic greeting uses updated name",b"Welcome back, Ana" in c.get("/dashboard").data)
    for field,value in (("full_name",""),("full_name","   "),("full_name","<script>alert(1)</script>"),("email","bad"),("address","abc"),("address","a"*256)):
        original=record();values=personal();values[field]=value
        result=post("/profile",values)
        check("validation "+field+" "+str(len(value)),result.status_code==422 and record()==original)
        check("password not repopulated after "+field,all(not e.get("value") for e in soup(result).select("input[type=password]")))
    values=personal();values.update(email=target_email,current_password=PASSWORD)
    check("duplicate email blocked exact feedback",post("/profile",values).status_code==422 and b"This email address is already associated with another account." in post("/profile",values).data)
    values=personal();values["email"]="updated-"+secrets.token_hex(4)+"@example.invalid"
    check("email change current password required",post("/profile",values).status_code==422)
    values["current_password"]="incorrect"
    check("email change wrong password rejected",post("/profile",values).status_code==422)
    stale=client_for(app,user)
    values["current_password"]=PASSWORD;values["address"]="Fictional Updated Street, Asingan"
    result=post("/profile",values);new_email=values["email"]
    check("email and address stored after verification",result.status_code==302 and record()["email"]==new_email and record()["address"]==values["address"])
    check("email change rotates session",stale.get("/profile").status_code==302 and c.get("/profile").status_code==200)
    values=personal();values["address"]=""
    check("existing nonNULL address cannot be silently cleared",post("/profile",values).status_code==422 and bool(record()["address"]))
    original=record()
    for extra in (dict(current_password="wrong"),dict(current_password=""),dict(new_password="",confirm_new_password=""),dict(new_password="short",confirm_new_password="short"),dict(new_password="a"*16,confirm_new_password="a"*16),dict(confirm_new_password="mismatch"),dict(new_password=PASSWORD,confirm_new_password=PASSWORD)):
        result=post("/profile",change(**extra))
        check("password validation "+str(len(checks)),result.status_code==422 and record()["password"]==original["password"] and all(not e.get("value") for e in soup(result).select("input[type=password]")))
    values=change();new_password=values["new_password"];stale=client_for(app,user,record()["session_version"])
    result=post("/profile",values)
    check("secure password update",result.status_code==302 and check_password_hash(record()["password"],new_password) and not check_password_hash(record()["password"],PASSWORD))
    check("password change rotates session",stale.get("/profile").status_code==302 and c.get("/profile").status_code==200)
    check("no password leaks after success",new_password not in c.get("/profile").get_data(as_text=True) and record()["password"] not in c.get("/profile").get_data(as_text=True))
    # Actual old/new credential login; no credential text is written to artifacts.
    c.get("/logout");c.get("/login")
    with c.session_transaction() as s:token=s["csrf_token"]
    bad=c.post("/login",data=dict(csrf_token=token,email=new_email,password=PASSWORD))
    with c.session_transaction() as s:check("old password no longer authenticates",not s.get("user_id"));token=s["csrf_token"]
    good=c.post("/login",data=dict(csrf_token=token,email=new_email,password=new_password))
    check("new email password authenticate",good.status_code==302 and c.get("/profile").status_code==200)
    # Existing preference GET/review/edit/cancel flows do not write.
    before_pref=pref();response=c.get("/survey?edit=1&return_to=profile")
    check("existing questionnaire prepopulates",response.status_code==200 and bool(soup(response).select('input[name=current_banks][value="SB-001"][checked]')) and bool(soup(response).select('input[name=service_quality][value="4"][checked]')))
    check("cancel return link exists",bool(soup(response).select('a[href="/profile"]')))
    c.get("/profile")
    check("abandon questionnaire does not overwrite",pref()==before_pref)
    with get_db_connection() as db:catalog=load_catalog(db)
    answers=dict(intent="review",client_type="prospective",services=["Not sure yet"],preferences=list(catalog.priorities)[:1],service_quality="1",trust_security="2",digital_banking="5",accessibility=["No specific preference"])
    review=post("/survey",answers)
    check("existing review step no write",review.status_code==200 and b"Review your preferences" in review.data and pref()==before_pref)
    answers["intent"]="save";editing=post("/survey?edit=1",answers)
    check("edit answers does not save",editing.status_code==200 and pref()==before_pref)
    result=post("/survey",answers)
    check("safe return Profile after explicit save",result.status_code==302 and result.location.endswith("/profile"))
    page=soup(c.get("/profile"))
    check("prospective exact current bank state","Prospective Bank Client" in page.get_text() and "Not Currently a Bank Client" in page.get_text())
    check("unsure and access exclusive options displayed","Not sure yet" in page.get_text() and "No specific preference" in page.get_text())
    check("updated progress values",[e["aria-valuenow"] for e in page.select("[data-profile-rating]")]==["1","2","5"])
    with get_db_connection() as db:
        latest=get_user_preferences(db,user)
        cur=data.rows(db,"SELECT COUNT(*) AS n FROM user_preferences WHERE user_id=%s",(user,))
        check("one preference record reused",cur[0]["n"]==1 and latest["importance_weights"]["digital_banking"]==5)
        inputs=data.recommendation_inputs(db,user)
        check("engine reads current preferences",inputs["preferences"]["answers"]["client_type"]=="prospective")
    for value in ("https://example.invalid","//example.invalid","/dashboard","javascript:alert(1)"):
        check("external unapproved return rejected "+value,c.get("/survey?"+urlencode(dict(return_to=value))).status_code==400)
    check("duplicate return destination rejected",c.get("/survey?return_to=profile&return_to=recommendations").status_code==400)
    check("survey owner injection rejected",post("/survey",dict(answers,user_id=target)).status_code==400)
    # Legacy read compatibility remains read-only and does not display internal IDs.
    legacy=dict(client_type="existing",current_banks=["SB-001","Historic Unresolved Bank","SB-999"],services=["Savings Accounts","Retired service"],preferences=["Historic factor"],accessibility=["Retired access"],service_quality="",trust_security="2",digital_banking="0")
    with get_db_connection() as db,db.cursor() as cur:
        cur.execute("UPDATE user_preferences SET responses=%s WHERE user_id=%s",(json.dumps(legacy),user));db.commit()
    historical=pref();page=soup(c.get("/profile"))
    check("legacy answers retained visibly","Historic Unresolved Bank" in page.get_text() and "Retired service" in page.get_text() and "Retired access" in page.get_text())
    check("unsupported canonical IDs not labels","SB-999" not in page.get_text() and "Unresolved saved bank selection" in page.get_text())
    check("legacy Profile GET does not migrate or overwrite",pref()==historical)
    check("missing ratings not zero",len(page.select("[data-profile-rating]"))==1 and "N/A" in page.get_text())
    missing,_=create(name,"missing",address=None)
    missing_page=soup(client_for(app,missing).get("/profile"))
    check("missing preference state honest","No banking preferences are available yet." in missing_page.get_text() and not missing_page.select("[data-profile-rating]"))
    with app.test_request_context("/profile"),patch("profile_data.data.rows",return_value=[dict(saved_epoch=None)]):
        dto=view(None,user,dict(full_name="Alex"),latest)
        check("missing preference timestamp unavailable",dto["saved_display"]=="Date unavailable")
    # SQL errors/commit rollback do not change account data or leak internals.
    original=record()
    with patch("mysql.connector.connection_cext.CMySQLConnection.commit",side_effect=Error("Private fictional commit error")):
        values=personal();values["full_name"]="Failed Update Name";failure=post("/profile",values)
        check("profile failure honest safe feedback",failure.status_code==503 and b"Unable to update your profile" in failure.data and b"Private fictional" not in failure.data)
    check("profile transaction rollback",record()==original)
    with patch("mysql.connector.connection_cext.CMySQLConnection.commit",side_effect=Error("Private fictional commit error")):
        value=change(current_password=new_password);failure=post("/profile",value)
        check("password failure honest feedback",failure.status_code==503 and b"Unable to change your password" in failure.data)
    check("password rollback preserves hash",record()["password"]==original["password"])
    with patch("app.mysql.connector.connect",side_effect=Error("Private fictional connect error")):
        failure=c.get("/profile")
        check("early account retrieval error state",failure.status_code==503 and b"Unable to Load Profile" in failure.data and b"No banking preferences" not in failure.data)
    for path in ("/dashboard","/bank-profile","/comparison","/recommendations","/nearby-banks","/save-banks","/analytics"):
        check("preserved module GET "+path,c.get(path).status_code==200)
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
 policy="Only unique disposable DB and temporary accounts. Boolean test outcomes only; no passwords, hashes or private user records are exported.")
(OUT/"validation/functional_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Profile functional",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
