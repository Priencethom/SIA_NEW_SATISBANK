"""Actual event, schema, security and persistent-read checks; no live database writes."""
import sys,json,secrets,io,unittest
from unittest.mock import patch
from mysql.connector import Error,IntegrityError
from werkzeug.datastructures import MultiDict
from snapshot_notifications import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG,get_db_connection
import notification_service as service
import notification_routes
from fixtures_notifications import migrate,register,post,csrf,answers,complete,profile_change,PASSWORD
checks={};security={};schema={}
def check(k,v,group=None):
    checks[k]=bool(v)
    if group is not None:group[k]=bool(v)
with snapshot.isolated() as name:
    DB_CONFIG["database"]=name;app.testing=True;app.config["NOTIFICATIONS_ENABLED"]=True
    migrate(name)
    with get_db_connection() as db,db.cursor(dictionary=True) as cur:
        cur.execute("SELECT COLUMN_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='notifications' AND COLUMN_NAME='user_id'")
        check("schema owner matches signed user ID",cur.fetchone()["COLUMN_TYPE"]=="int(11)",schema)
        cur.execute("SELECT COUNT(*) n FROM notifications");check("schema zero historical backfill",cur.fetchone()["n"]==0,schema)
        cur.execute("SHOW INDEX FROM notifications");indexes={r["Key_name"] for r in cur.fetchall()}
        check("schema primary unique and paging indexes",indexes=={"PRIMARY","uq_notifications_user_event","ix_notifications_user_unread","ix_notifications_user_recent"},schema)
    a,uid,email=register()
    def rows(user=uid):
        with get_db_connection() as db,db.cursor(dictionary=True) as cur:
            cur.execute("SELECT * FROM notifications WHERE user_id=%s ORDER BY notification_id",(user,));return cur.fetchall()
    def account():
        with get_db_connection() as db,db.cursor(dictionary=True) as cur:
            cur.execute("SELECT full_name,email,address,session_version,password FROM users WHERE id=%s",(uid,));return cur.fetchone()
    check("registration exactly one welcome",len(rows())==1 and rows()[0]["notification_type"]=="welcome")
    check("new welcome UTC server timestamp",rows()[0]["created_at"] is not None and rows()[0]["read_at"] is None)
    # Transaction duplicate prevention and FK/check rules.
    with app.app_context(),get_db_connection() as db:
        service.queue_event(db,uid,"welcome");db.commit()
    check("welcome unique per account",len(rows())==1,schema)
    with get_db_connection() as db,db.cursor() as cur:
        try:
            cur.execute("INSERT INTO notifications(user_id,notification_type,title,message,event_key,created_at) VALUES(2147483647,'welcome','x','x','x',UTC_TIMESTAMP(6))")
            fk=False
        except IntegrityError:db.rollback();fk=True
        check("schema foreign key protects ownership",fk,schema)
        try:
            cur.execute("UPDATE notifications SET is_read=1 WHERE user_id=%s",(uid,));invalid=False
        except IntegrityError:db.rollback();invalid=True
        check("schema read state timestamp constraint",invalid,schema)
    count=len(rows());a.get("/survey")
    review=post(a,"/survey",answers(intent="review"))
    check("review and open do not notify",review.status_code==200 and len(rows())==count)
    bad=post(a,"/survey",answers(service_quality="9"))
    check("failed onboarding no success event",bad.status_code==422 and len(rows())==count)
    complete(a)
    check("first saved onboarding exactly one",len(rows())==2 and rows()[-1]["notification_type"]=="onboarding_completed")
    post(a,"/survey",answers())
    check("unchanged preferences no duplicate",len(rows())==2)
    post(a,"/survey",answers(service_quality="2"))
    check("real preference update event",len(rows())==3 and rows()[-1]["notification_type"]=="preferences_updated")
    post(a,"/survey",answers(service_quality="2"))
    check("duplicate preference update no event",len(rows())==3)
    record=account()
    same=dict(profile_action="edit_profile",full_name=record["full_name"],address=record["address"],email=record["email"])
    check("no-op profile successful no notification",post(a,"/profile",same).status_code==302 and len(rows())==3)
    changed=dict(same,address="Changed Isolated Fixture Address")
    check("actual profile update creates generic event",post(a,"/profile",changed).status_code==302 and len(rows())==4 and rows()[-1]["notification_type"]=="profile_updated")
    check("no-op profile retry no duplicate",post(a,"/profile",changed).status_code==302 and len(rows())==4)
    check("invalid profile no event",post(a,"/profile",dict(changed,full_name="!")).status_code==422 and len(rows())==4)
    new_password="changed-"+secrets.token_urlsafe(24)
    values=dict(profile_action="change_password",current_password="invalid",new_password=new_password,confirm_new_password=new_password)
    check("wrong current password no event",post(a,"/profile",values).status_code==422 and len(rows())==4)
    values["current_password"]=PASSWORD
    check("successful password change one event",post(a,"/profile",values).status_code==302 and len(rows())==5 and rows()[-1]["notification_type"]=="password_changed")
    values["current_password"]=new_password
    check("same password rejected no event",post(a,"/profile",values).status_code==422 and len(rows())==5)
    check("five automatic types all generated",set(r["notification_type"] for r in rows())==service.ACTIVE_EVENTS)
    generic=" ".join(r["title"]+" "+r["message"] for r in rows())
    check("events exclude private values",all(x not in generic for x in (email,PASSWORD,new_password,"Changed Isolated Fixture Address",account()["password"])),security)
    before=len(rows())
    for path in ("/dashboard","/recommendations","/profile","/notifications","/notifications?filter=unread"):
        a.get(path)
    check("refresh reads no new event",len(rows())==before)
    b,other,other_email=register();complete(b)
    other_id=str(rows(other)[0]["notification_id"]);own_id=str(rows()[0]["notification_id"])
    r=a.get("/notifications");payload=r.get_json()
    check("JSON list persistent owner records",r.status_code==200 and len(payload["items"])==5 and payload["unread_count"]==5)
    check("only public notification fields",set(payload["items"][0])=={"id","type","title","message","url","icon","is_read","created_at","read_at"},security)
    check("UTC timestamp ISO",payload["items"][0]["created_at"].endswith("Z"))
    check("all destinations generated internal",all(r["url"].startswith("/") and not r["url"].startswith("//") for r in payload["items"]),security)
    check("get doesn't mark read",all(not r["is_read"] for r in rows()))
    check("cache protected",r.headers.get("Cache-Control")=="no-store",security)
    anonymous=app.test_client()
    check("unauthenticated no list",anonymous.get("/notifications").status_code==401,security)
    check("GET cannot mark one",a.get("/notifications/mark-read").status_code==405,security)
    check("GET cannot mark all",a.get("/notifications/mark-all-read").status_code==405,security)
    check("missing CSRF rejected",a.post("/notifications/mark-read",data={"notification_id":own_id}).status_code==400,security)
    check("wrong CSRF rejected",a.post("/notifications/mark-read",data={"notification_id":own_id,"csrf_token":"bad"}).status_code==400,security)
    check("cross-account mark rejected",post(a,"/notifications/mark-read",dict(notification_id=other_id)).status_code==404,security)
    check("cross-account read unchanged",all(not r["is_read"] for r in rows(other)),security)
    for i,path in enumerate(("/notifications?user_id="+str(other),"/notifications?filter=all&filter=unread","/notifications?filter=bad","/notifications?before=0","/notifications?before=1%20OR%201=1","/notifications?before=18446744073709551616")):
        check("bad/owner query rejected "+str(i),a.get(path).status_code==400,security)
    for i,value in enumerate(("0","-1","1 OR 1=1","abc","18446744073709551616")):
        check("invalid mark ID rejected "+str(i),post(a,"/notifications/mark-read",dict(notification_id=value)).status_code==400,security)
    check("owner override rejected",post(a,"/notifications/mark-read",dict(notification_id=own_id,user_id=other)).status_code==400,security)
    check("arbitrary redirect input rejected",post(a,"/notifications/mark-read",dict(notification_id=own_id,next="https://example.invalid")).status_code==400,security)
    check("individual persistent POST",post(a,"/notifications/mark-read",dict(notification_id=own_id)).get_json()["unread_count"]==4)
    first=rows()[0]["read_at"]
    post(a,"/notifications/mark-read",dict(notification_id=own_id))
    check("mark one idempotent timestamp preserved",rows()[0]["read_at"]==first and rows()[0]["is_read"]==1)
    check("Unread filter excludes read",len(a.get("/notifications?filter=unread").get_json()["items"])==4)
    # Generate actual repeated profile changes, not raw fictional event INSERTs.
    for i in range(26):profile_change(uid,i)
    payload=a.get("/notifications").get_json();seen=[x["id"] for x in payload["items"]]
    check("bounded first page and global count",len(seen)==20 and payload["unread_count"]==30 and payload["next_cursor"] is not None)
    second=a.get("/notifications?before="+payload["next_cursor"]).get_json();seen += [x["id"] for x in second["items"]]
    check("keyset pagination includes older unread once",len(seen)==len(set(seen))==31 and own_id in seen and second["next_cursor"] is None)
    check("newest first",list(map(int,seen))==sorted(map(int,seen),reverse=True))
    check("Mark all protected persistent",post(a,"/notifications/mark-all-read",{}).get_json()["unread_count"]==0 and all(r["is_read"] for r in rows()))
    check("Mark all leaves other account untouched",all(not r["is_read"] for r in rows(other)),security)
    post(a,"/notifications/mark-all-read",{})
    check("Mark all preserves earlier timestamp",rows()[0]["read_at"]==first)
    check("reload count and read persist",a.get("/notifications").get_json()["unread_count"]==0 and not a.get("/notifications?filter=unread").get_json()["items"])
    check("no read records deleted",len(rows())==31)
    with app.test_request_context():
        check("unsafe stored targets blocked",all(service.destination(v) is None for v in ("https://evil.invalid","//evil.invalid","javascript:alert(1)","logout",None)),security)
    # Event insert failure must roll back account change.
    before_account=account();before_count=len(rows())
    with patch("account_profile.queue_event",side_effect=Error("isolated failure")):
        r=post(a,"/profile",dict(changed,address="Rollback Isolated Address"))
    check("profile event failure rolls account back",r.status_code==503 and account()==before_account and len(rows())==before_count)
    with patch("auth.queue_event",side_effect=Error("isolated failure")):
        c=app.test_client();value=dict(full_name="Rollback Test",address="Isolated Fixture Address",email="rollback-"+secrets.token_hex(5)+"@example.invalid",password=PASSWORD,confirm_password=PASSWORD,terms="on")
        response=post(c,"/register",value)
    with get_db_connection() as db,db.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM users WHERE email=%s",(value["email"],))
        check("registration failure rolls account/event back",response.status_code==422 and cur.fetchone()[0]==0)
    # Failure to persist event cannot create a successful preference update.
    from onboarding import fetch_preferences
    with get_db_connection() as db:oldpref=fetch_preferences(db,uid)[0]
    with patch.object(service,"queue_event",side_effect=Error("isolated failure")):
        response=post(a,"/survey",answers(service_quality="1"))
    with get_db_connection() as db:check("preference event failure atomic",response.status_code==503 and fetch_preferences(db,uid)[0]==oldpref)
    for kind in ("new_recommendations","banking_information_updated"):
        with app.app_context(),get_db_connection() as db:
            try:service.queue_event(db,uid,kind);blocked=False
            except ValueError:blocked=True
            check("no unsupported generation "+kind,blocked)
    app.config["NOTIFICATIONS_ENABLED"]=False
    r=a.get("/notifications")
    check("live feature gate honest 503 no fake list",r.status_code==503 and r.get_json()=={"error":"Notifications are not available yet."})
    before=len(rows());profile_change(uid,999)
    check("disabled account workflow preserved no event",len(rows())==before)
    app.config["NOTIFICATIONS_ENABLED"]=True
    # Proposed rollback executed only in this disposable restore.
    with get_db_connection() as db,db.cursor() as cur:
        cur.execute((OUT/"migrations/001_notifications.rollback.proposed.sql").read_text(encoding="utf-8"));db.commit()
        cur.execute("SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='notifications'")
        check("proposed rollback drops only disposable table",cur.fetchone()[0]==0,schema)
    r=a.get("/notifications")
    check("missing storage generic safe error",r.status_code==503 and "credentials" not in str(r.data).lower(),security)
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
    scope="Actual proposed DDL/rollback and app registration/survey/profile/password/read APIs only inside unique disposable restore. No real user rows or passwords emitted. 5 event sources ready; 2 deliberately blocked without reliable adapters.")
for file,data in (("functional_results.json",result),("security_results.json",dict(passed=sum(security.values()),failed=sum(not v for v in security.values()),checks=security)),("schema_results.json",dict(passed=sum(schema.values()),failed=sum(not v for v in schema.values()),checks=schema))):
    (OUT/"validation"/file).write_text(json.dumps(data,indent=2),encoding="utf-8")
print("Notifications",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:print([k for k,v in checks.items() if not v]);raise SystemExit(1)
sys.path.insert(0,str(APP/"database/phase7/scripts"))
import engine_tests,test_template_encoding
for label,module in (("engine",engine_tests),("encoding",test_template_encoding)):
    stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(module))
    (OUT/f"validation/{label}_output.txt").write_text(stream.getvalue(),encoding="utf-8")
    (OUT/f"validation/{label}_results.json").write_text(json.dumps(dict(passed=r.testsRun-len(r.errors)-len(r.failures),failed=len(r.errors)+len(r.failures)),indent=2),encoding="utf-8")
    print(label,r.testsRun,r.wasSuccessful())
