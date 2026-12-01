"""Read-only route, source, privacy and eligibility checks in a disposable restore."""
import json,subprocess
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
from bs4 import BeautifulSoup
from mysql.connector import Error
from nearby_data import coordinates,eligible_branches,released_branches
from nearby_fixtures import populated,branch_rows,bank_rows
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]

def validate(app,client):
    from app import get_db_connection
    from module_data import rows
    checks={}
    def check(name,value):checks[name]=bool(value)
    def soup(r):return BeautifulSoup(r.data,"html.parser")
    def payload(r):return json.loads(soup(r).select_one("#nb-data").string)
    normal=client.get("/nearby-banks");page=soup(normal);body=payload(normal)
    check("HTTP 200",normal.status_code==200)
    check("43 banks plus default",len(page.select("#nb-bank option"))==44)
    check("48 localities plus default",len(page.select("#nb-filter-locality option"))==49)
    check("unique 48 locality IDs",len({o["value"] for o in page.select("#nb-location-locality option") if o["value"]})==48)
    check("two radios default current",len(page.select("input[type=radio][name=mode]"))==2 and page.select_one("input[value=current]").has_attr("checked"))
    check("no invented branches",body["branches"]==[] and body["total"]==0)
    check("pending not no nearby",b"Branch Information Pending" in normal.data and b"No Nearby Branches Found" not in normal.data)
    check("distance disabled",page.select_one("#nb-radius").has_attr("disabled"))
    check("distance sorts disabled",all(o.has_attr("disabled") for o in page.select("#nb-sort option") if o["value"] in ("nearest","farthest")))
    check("requested purpose",b"Find and explore bank branches near your location in Pangasinan." in normal.data)
    check("truthful tile privacy","tile requests for the displayed map area" in page.get_text())
    check("no profile or user position payload","user" not in body and "latitude" not in body["filters"])
    for query in ["bank=invalid","locality=invalid","branch=unknown","mode=address","radius=2","sort=random","q="+"a"*101,"bank=SB-001&bank=SB-002","locality=LGU-02&locality=LGU-01","bank=%27%20OR%201=1"]:
        check("invalid request "+query[:110],client.get("/nearby-banks?"+query).status_code==400)
    check("selected bank no locations explanation",b"No verified branch locations are currently available for this bank." in client.get("/nearby-banks?bank=SB-001").data)
    manual=client.get("/nearby-banks?mode=manual&locality=LGU-02")
    check("manual preselection",soup(manual).select_one("#nb-location-locality option[selected]")["value"]=="LGU-02")
    check("manual area empty state",b"No Branches Available in This Area" in manual.data)
    check("manual cannot claim distance order",payload(client.get("/nearby-banks?mode=manual&locality=LGU-02&radius=5&sort=nearest"))["filters"]["sort"]=="az")
    with get_db_connection() as conn:
        identities={r["bank_id"]:r for r in rows(conn,"SELECT bank_id,official_name FROM sb_bank_identities")}
        places={r["lgu_id"]:r for r in rows(conn,"SELECT lgu_id,locality_name FROM sb_localities WHERE province='Pangasinan'")}
    valid=branch_rows()
    clean=lambda records:eligible_branches(records,identities,places,bank_rows())
    check("six complete valid contracts",len(clean(valid))==6)
    numeric=deepcopy(valid);numeric[0]["branch_id"]=123
    check("actual numeric SQL branch key serialized canonically",any(r["branch_id"]=="123" for r in clean(numeric)))
    check("multiple branches same bank",len([b for b in clean(valid) if b["bank_id"]=="SB-001"])==2)
    check("exact duplicate once",len(clean(valid+[deepcopy(valid[0])]))==6)
    check("conflicting duplicate excluded",len(clean(valid+[dict(valid[0],latitude=16.5)]))==5)
    for key,value in [("latitude",91),("longitude",181),("latitude",None),("longitude","NaN"),("latitude",True),
        ("bank_id","invalid"),("lgu_id","outside"),("province","Other"),("map_release","PENDING"),("facility_type","ATM"),
        ("current_operating_status","UNVERIFIED"),("coordinate_status","MISSING"),("coordinate_status_proof","UNVERIFIED"),
        ("evidence_status","UNVERIFIED"),("evidence_scope","HISTORICAL_IDENTITY"),("coordinate_scope","OTHER"),
        ("valid_until","2000-01-01"),("coordinate_valid_until","2000-01-01"),("branch_valid_until","2000-01-01"),
        ("subject_bank_id","SB-002"),("coordinate_bank_id","SB-002"),("street_address",""),("branch_name","")]:
        check("reject "+key+"="+str(value),not clean([dict(valid[0],**{key:value})]))
    check("unreleased bank excluded",not eligible_branches(valid,identities,places,[]))
    check("digital only bank excluded",not eligible_branches(valid,identities,places,[dict(b,institution_presence="DIGITAL_ONLY") for b in bank_rows()]))
    check("finite coordinate endpoints",coordinates(-90,180)==(-90.,180.))
    with patch("nearby_data.data.rows",side_effect=[[dict(branch_id="BR-001"),dict(branch_id="BR-002")],[dict(branch_id="BR-003")],[]]) as query:
        result=released_branches(None,batch_size=2)
        check("complete keyset beyond first batch",len(result)==3 and query.call_count==3)
        check("parameterized keyset",query.call_args_list[1].args[2]==("Pangasinan","BR-002",2))
    with populated(ratings=True):
        response=client.get("/nearby-banks");p=soup(response);data=payload(response)
        check("all six serialized and rendered",len(data["branches"])==len(p.select("[data-nb-branch]"))==6)
        check("internal evidence metadata withheld",all("coordinate_evidence_id" not in b and "evidence_id" not in b for b in data["branches"]))
        selected=client.get("/nearby-banks?bank=SB-001")
        check("filters do not truncate complete browser source",len(payload(selected)["branches"])==6 and len(soup(selected).select("[data-nb-branch]"))==2)
        check("manual locality selects three",len(soup(client.get("/nearby-banks?mode=manual&locality=LGU-02")).select("[data-nb-branch]"))==3)
        check("partial case address query",len(soup(client.get("/nearby-banks?q=tEsT%20aVeNue%201")).select("[data-nb-branch]"))==1)
        check("verified actual overall scale and N",data["branches"][0]["rating"]==dict(value=4.5,low=1.,high=5.,n=25))
        check("directions destination only no origin",all("destination=" in b["directions_url"] and "origin=" not in b["directions_url"] and b["directions_url"].startswith("https://www.google.com/maps/dir/?api=1") for b in data["branches"]))
        check("canonical profile links",all(b["profile_url"]=="/bank-profile?bank="+b["bank_id"] for b in data["branches"]))
        selected=client.get("/nearby-banks?bank=SB-001&branch=NB-TEST-2")
        check("exact branch deep link",selected.status_code==200 and payload(selected)["selected"]=="NB-TEST-2")
        check("branch bank mismatch rejected",client.get("/nearby-banks?bank=SB-002&branch=NB-TEST-1").status_code==400)
        check("branch locality mismatch rejected",client.get("/nearby-banks?locality=LGU-01&branch=NB-TEST-1").status_code==400)
        profile_fixture=[dict(b,locality_name="Dagupan City") for b in branch_rows() if b["bank_id"]=="SB-001"]
        with patch("module_data.confirmed_locations",return_value=profile_fixture):
            links=soup(client.get("/bank-profile?bank=SB-001")).select(".bp-branch .bp-text-link")
            check("existing per branch map links canonical branch IDs",len(links)==2 and "branch=NB-TEST-1" in links[0]["href"] and "branch=NB-TEST-2" in links[1]["href"])
        malicious=branch_rows();malicious[0]["branch_name"]='<img src=x onerror="alert(1)"></script><script>alert(1)</script>'
        with patch("nearby_data.released_branches",return_value=malicious):
            x=soup(client.get("/nearby-banks"))
            check("escaped names and safe JSON boundary",not x.select("[data-nearby-banks] img[onerror]") and len(x.select("#nb-data"))==1 and "\\u003c" in x.select_one("#nb-data").string)
    with populated():check("missing research not zero",payload(client.get("/nearby-banks"))["branches"][0]["rating"]["value"] is None)
    with populated(ratings=True,demo_ratings=True):check("synthetic rating excluded",payload(client.get("/nearby-banks"))["branches"][0]["rating"]["value"] is None)
    with patch("modules.nearby_context",side_effect=Error("fictional confidential error")):
        response=client.get("/nearby-banks")
        check("database failure 503 N A not zero",response.status_code==503 and payload(response)["total"] is None and b"fictional confidential" not in response.data)
    with patch("app.mysql.connector.connect",side_effect=Error("fictional unavailable")):
        response=client.get("/nearby-banks")
        check("connection failure specific error",response.status_code==503 and b"Unable to Load Bank Branches" in response.data)
    check("anonymous access guarded",app.test_client().get("/nearby-banks").status_code==302)
    for path in ["/dashboard","/comparison","/analytics","/recommendations","/bank-profile","/how-it-works"]:
        check("preserved route "+path,client.get(path).status_code==200)
    for path in ["templates/5-bankInfo/nearbyBanks.html","static/css/5-bankInfo/nearbyBanks.css","static/js/nearby_core.js","static/js/nearby_banks.js"]:
        raw=(APP/path).read_bytes();text=raw.decode("utf-8")
        check("UTF8 no markers "+path,not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in text and "\u00ef\u00bb\u00bf" not in text)
    ids=[n["id"] for n in page.select("[id]")]
    check("single valid document unique IDs",len(ids)==len(set(ids)) and len(page.select("head"))==len(page.select("body"))==1 and not page.select("body meta,body link[rel=stylesheet]"))
    js=(APP/"static/js/nearby_banks.js").read_text(encoding="utf-8")
    check("no persistent coordinates or tracking",all(word not in js for word in ("localStorage","sessionStorage","watchPosition","history.pushState","console.log")))
    check("no registered profile reader","get_user_preferences" not in (APP/"nearby_data.py").read_text(encoding="utf-8"))
    node=subprocess.run(["node",str(OUT/"scripts/distance_tests.js")],cwd=APP,capture_output=True,text=True)
    if node.returncode and not node.stdout:raise RuntimeError(node.stderr)
    distances=json.loads(node.stdout);(OUT/"validation/distance_results.json").write_text(json.dumps(distances,indent=2),encoding="utf-8")
    check("independent geographic and filtering checks",distances["failed"]==0)
    result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
        policy="GET-only isolated restore; branch/research fixtures only in memory, not inserted.")
    (OUT/"validation/functional_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print("Nearby functional",result["passed"],"passed;",result["failed"],"failed; distance",distances["passed"],"passed",flush=True)
    if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
