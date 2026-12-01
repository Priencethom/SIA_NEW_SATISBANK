"""Real isolated event/API browser checks; no live notification records or private account captures."""
import sys,json,time,base64
from snapshot_notifications import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG,get_db_connection
from fixtures_notifications import migrate,register,complete,post,answers,profile_change,PASSWORD
from browser_driver import browser
from icon_fixture import cached_icons
checks={};states={};versions={}
VIEWPORTS=((1920,1080),(1366,768),(1280,720),(768,1024),(390,844),(360,800))
def check(k,v):checks[k]=bool(v)
def wait(expression,seconds=8):
    for _ in range(int(seconds*20)):
        if js(expression):return True
        time.sleep(.05)
    return False
def click(selector):js("document.querySelector("+json.dumps(selector)+").click()")
def screen(name):
    r=cmd("Page.captureScreenshot",format="png",captureBeyondViewport=False)
    (OUT/f"screenshots/after/{name}.png").write_bytes(base64.b64decode(r["data"]))
def rect(selector):
    return js("(()=>{let r=document.querySelector("+json.dumps(selector)+").getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}})()")
def key(name,code,n):
    cmd("Input.dispatchKeyEvent",type="keyDown",key=name,code=code,windowsVirtualKeyCode=n,**({"text":"\r","unmodifiedText":"\r"} if name=="Enter" else {}))
    cmd("Input.dispatchKeyEvent",type="keyUp",key=name,code=code,windowsVirtualKeyCode=n)
def count_db(uid):
    with get_db_connection() as db,db.cursor() as c:
        c.execute("SELECT COUNT(*) FROM notifications WHERE user_id=%s AND is_read=0",(uid,));return c.fetchone()[0]
def state_layout():
    return js("(()=>{let rect=s=>{let e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return {x:r.x,y:r.y,width:r.width,height:r.height,background:c.backgroundColor,font:c.fontFamily}};return {header:rect('.top-header'),bell:rect('#notificationButton'),profile:rect('.profile-chip'),main:rect('.main-content'),sidebarHTML:document.querySelector('.sidebar').outerHTML,titleHTML:document.querySelector('.header-page-info').outerHTML,profileHTML:document.querySelector('.profile-chip').outerHTML}})()")
class Delay:
    def __init__(self,original):self.original=original;self.delay=0
    def __call__(self,environ,start):
        if environ.get("PATH_INFO")=="/notifications" and self.delay:time.sleep(self.delay)
        return self.original(environ,start)
with snapshot.isolated() as name:
    DB_CONFIG["database"]=name;app.testing=True;app.config["NOTIFICATIONS_ENABLED"]=True;migrate(name)
    a,uid,email=register();complete(a)
    post(a,"/survey",answers(service_quality="2"))
    post(a,"/profile",dict(profile_action="edit_profile",full_name="Notification Test",email=email,address="Changed Isolated Fixture Address"))
    changed="changed-"+__import__("secrets").token_urlsafe(24)
    post(a,"/profile",dict(profile_action="change_password",current_password=PASSWORD,new_password=changed,confirm_new_password=changed))
    b,bid,_=register();complete(b)
    for i in range(105):profile_change(bid,i)
    guest=app.test_client();guest.get("/login")
    with guest.session_transaction() as s:s["guest"]=True
    original=app.wsgi_app;delay=Delay(original);app.wsgi_app=delay
    try:
        for engine in ("edge","chrome"):
            with cached_icons(app),browser(app,a,engine) as (cmd,js,nav):
                versions[engine]=cmd("Browser.getVersion")["product"];cmd("Page.enable");cmd("Page.bringToFront");cmd("Emulation.setFocusEmulationEnabled",enabled=True)
                for w,h in VIEWPORTS:
                    profile_change(uid,1000+w)
                    cmd("Emulation.setDeviceMetricsOverride",width=w,height=h,deviceScaleFactor=1,mobile=w<600)
                    nav("/dashboard")
                    checkname=f"{engine}-{w}"
                    check(checkname+" actual page-load unread count",wait("document.querySelector('[data-notification-badge]').textContent==="+json.dumps(str(count_db(uid)))))
                    check(checkname+" default closed not focusable visible",js("document.querySelector('#notificationMenu').hidden&&getComputedStyle(document.querySelector('#notificationMenu')).display==='none'&&document.querySelector('#notificationButton').getAttribute('aria-expanded')==='false'"))
                    closed=state_layout();screen(f"{engine}_{w}_closed")
                    before=count_db(uid)
                    click("#notificationButton")
                    check(checkname+" opens and fetches",wait("!document.querySelector('#notificationMenu').hidden&&!document.querySelector('[data-notification-list]').hasAttribute('aria-busy')"))
                    check(checkname+" opening doesn't read",count_db(uid)==before)
                    check(checkname+" white Soft UI",js("getComputedStyle(document.querySelector('#notificationMenu')).backgroundColor==='rgb(255, 255, 255)'&&getComputedStyle(document.querySelector('#notificationMenu')).boxShadow!=='none'"))
                    opened=state_layout()
                    check(checkname+" header bell profile main don't move",all(closed[k][part]==opened[k][part] for k in ("header","bell","profile","main") for part in ("x","y","width","height")))
                    check(checkname+" panel within viewport",js("(()=>{let r=document.querySelector('#notificationMenu').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1&&r.top>=0&&r.bottom<=innerHeight+1})()"))
                    check(checkname+" no horizontal overflow",js("document.documentElement.scrollWidth<=innerWidth+1&&document.querySelector('.notification-scroll').scrollWidth<=document.querySelector('.notification-scroll').clientWidth+1"))
                    check(checkname+" actual titles descriptions timestamps",js("[...document.querySelectorAll('.notification-item')].every(e=>e.querySelector('strong').textContent&&e.querySelector('.notification-description').textContent&&e.querySelector('time').dateTime.endsWith('Z')&&e.querySelector('time').title)"))
                    check(checkname+" read state words and indicators",js("[...document.querySelectorAll('.notification-item')].every(e=>['Read','Unread'].includes(e.querySelector('.notification-read-status').textContent)&&e.querySelector('.notification-unread-dot').hidden===e.classList.contains('is-read'))"))
                    check(checkname+" existing glyphs",js("document.fonts.check('16px remixicon')&&[...document.querySelectorAll('.notification-wrapper i')].every(e=>!['none','normal','\"\"'].includes(getComputedStyle(e,'::before').content))"))
                    screen(f"{engine}_{w}_open")
                    click("[data-notification-filter=unread]")
                    check(checkname+" Unread filter owner data",wait("!document.querySelector('[data-notification-list]').hasAttribute('aria-busy')&&document.querySelectorAll('.notification-item.is-read').length===0"))
                    check(checkname+" filtering doesn't read",count_db(uid)==before)
                    if engine=="edge" and w==1366:screen("unread_filter_1366")
                    click("[data-notification-filter=all]");wait("!document.querySelector('[data-notification-list]').hasAttribute('aria-busy')")
                    # Mark an actual event by selection and verify real navigation after POST.
                    first=js("document.querySelector('.notification-item').dataset.notificationId")
                    click(".notification-item-action")
                    check(checkname+" select marks and navigates",wait("location.pathname==='/profile'"))
                    with get_db_connection() as db,db.cursor() as c:
                        c.execute("SELECT is_read,read_at FROM notifications WHERE notification_id=%s AND user_id=%s",(first,uid));read=c.fetchone()
                    check(checkname+" individual persistent read timestamp",read[0]==1 and read[1] is not None)
                    nav("/dashboard");click("#notificationButton");wait("!document.querySelector('[data-notification-list]').hasAttribute('aria-busy')")
                    # There may be only one new unread after a prior viewport. Already-read entries still remain.
                    if count_db(uid)==0:
                        profile_change(uid,2000+w);click("[data-notification-filter=all]");wait("!document.querySelector('[data-notification-list]').hasAttribute('aria-busy')")
                    check(checkname+" mixed read unread colors",js("document.querySelector('.is-read')&&document.querySelector('.is-unread')&&getComputedStyle(document.querySelector('.is-read')).backgroundColor==='rgb(255, 255, 255)'&&getComputedStyle(document.querySelector('.is-unread')).backgroundColor==='rgb(244, 248, 255)'"))
                    if engine=="edge" and w==1366:screen("read_unread_1366")
                    click("[data-notification-mark-all]")
                    check(checkname+" Mark all persistent global zero",wait("document.querySelector('[data-notification-badge]').hidden&&!document.querySelector('[data-notification-list]').hasAttribute('aria-busy')") and count_db(uid)==0)
                    check(checkname+" zero counter and disabled action",js("document.querySelector('[data-notification-badge]').hidden&&document.querySelector('[data-notification-mark-all]').disabled"))
                    click("[data-notification-filter=unread]")
                    check(checkname+" caught-up state",wait("document.querySelector('[data-notification-state]').textContent.includes(\"You're all caught up!\")"))
                    if engine=="edge" and w==1366:screen("empty_unread_1366")
                    key("Escape","Escape",27)
                    check(checkname+" Escape closes restores bell focus",js("document.querySelector('#notificationMenu').hidden&&document.activeElement.id==='notificationButton'"))
                    key("Enter","Enter",13)
                    check(checkname+" native keyboard opens",js("!document.querySelector('#notificationMenu').hidden"))
                    key("Tab","Tab",9)
                    check(checkname+" focus visible",js("getComputedStyle(document.activeElement).outlineStyle==='solid'&&parseFloat(getComputedStyle(document.activeElement).outlineWidth)>=2"))
                    js("document.querySelector('.profile-chip').focus()")
                    key("Escape","Escape",27)
                    check(checkname+" Escape outside component focus",js("document.querySelector('#notificationMenu').hidden&&document.activeElement.id==='notificationButton'"))
                    click("#notificationButton")
                    js("document.querySelector('.header-page-info').click()")
                    check(checkname+" outside closes",js("document.querySelector('#notificationMenu').hidden"))
                    nav("/dashboard")
                    check(checkname+" refresh read count persists",wait("document.querySelector('[data-notification-count]').textContent==='No unread notifications'"))
                # Large real-event history: 99+ global count and paginated unread access.
                cmd("Emulation.setDeviceMetricsOverride",width=1366,height=768,deviceScaleFactor=1,mobile=False)
                cmd("Network.setCookie",url=js("location.origin"),name="session",value=b.get_cookie("session").value)
                nav("/dashboard")
                check(engine+" 99+ real count",wait("document.querySelector('[data-notification-badge]').textContent==='99+'"))
                click("#notificationButton");wait("document.querySelectorAll('.notification-item').length===20")
                if engine=="edge":screen("counter_99_plus_1366")
                click("[data-notification-more]")
                check(engine+" Load more appends unique older records",wait("document.querySelectorAll('.notification-item').length===40") and js("new Set([...document.querySelectorAll('.notification-item')].map(e=>e.dataset.notificationId)).size===40"))
                check(engine+" unread count not limited to page",js("document.querySelector('[data-notification-count]').textContent==="+json.dumps(str(count_db(bid))+" unread notifications")))
                check(engine+" list scrolls independently",js("(()=>{let e=document.querySelector('.notification-scroll');e.scrollTop=e.scrollHeight;return e.scrollHeight>e.clientHeight&&e.scrollTop>0})()"))
                # Retry after a blocked request is a real new GET.
                cmd("Network.setBlockedURLs",urls=["https://*","*/notifications?*"])
                click("[data-notification-filter=unread]")
                check(engine+" error state real request failure",wait("document.querySelector('[data-notification-state]').textContent.includes('Unable to load notifications. Please try again.')"))
                if engine=="edge":screen("error_retry_1366")
                cmd("Network.setBlockedURLs",urls=["https://*"])
                click(".notification-retry")
                check(engine+" Retry reloads actual data",wait("document.querySelectorAll('.notification-item').length===20&&!document.querySelector('[data-notification-list]').hasAttribute('aria-busy')"))
                # Delayed actual API request proves loading state, without modifying live endpoints.
                delay.delay=.8;click("[data-notification-filter=all]")
                check(engine+" visible loading actual request",js("document.querySelector('[data-notification-state]').textContent.includes('Loading notifications')"))
                if engine=="edge":screen("loading_1366")
                wait("!document.querySelector('[data-notification-list]').hasAttribute('aria-busy')");delay.delay=0
                # XSS fault injection in isolated persisted record; never live or a published notification.
                with get_db_connection() as db,db.cursor() as c:
                    c.execute("UPDATE notifications SET title=%s,target_route=%s WHERE user_id=%s ORDER BY notification_id DESC LIMIT 1",("<img src=x onerror=alert(1)>","https://example.invalid",bid));db.commit()
                click("[data-notification-filter=all]");wait("!document.querySelector('[data-notification-list]').hasAttribute('aria-busy')")
                check(engine+" persisted text safely rendered",js("document.querySelector('.notification-title').textContent.includes('<img')&&!document.querySelector('.notification-wrapper img')"))
                click(".notification-item-action")
                check(engine+" unsafe stored route read-only no redirect",wait("!document.querySelector('[data-notification-list]').hasAttribute('aria-busy')&&document.querySelector('.notification-item').classList.contains('is-read')") and js("location.pathname==='/dashboard'"))
                # Empty real account history after registration feature was disabled; no historical welcome inserted.
                app.config["NOTIFICATIONS_ENABLED"]=False
                empty,euid,_=register();complete(empty)
                app.config["NOTIFICATIONS_ENABLED"]=True
                cmd("Network.setCookie",url=js("location.origin"),name="session",value=empty.get_cookie("session").value);nav("/dashboard");click("#notificationButton")
                check(engine+" actual empty no historical backfill",wait("document.querySelector('[data-notification-state]').textContent.includes('No notifications yet')") and count_db(euid)==0)
                if engine=="edge":screen("empty_notifications_1366")
                app.config["NOTIFICATIONS_ENABLED"]=False;click("[data-notification-filter=all]")
                check(engine+" disabled live-state is honest error",wait("document.querySelector('[data-notification-state]').textContent.includes('Unable to load notifications')"))
                if engine=="edge":screen("pending_schema_1366")
                app.config["NOTIFICATIONS_ENABLED"]=True
                # Exact guest preservation compared to original guest header.
                cmd("Network.setCookie",url=js("location.origin"),name="session",value=guest.get_cookie("session").value)
                for w,h in VIEWPORTS:
                    cmd("Emulation.setDeviceMetricsOverride",width=w,height=h,deviceScaleFactor=1,mobile=w<600);nav("/dashboard")
                    states[f"{engine}-{w}"]=state_layout()
                    click("#notificationButton")
                    check(f"{engine}-{w} guest sign-in no fake data",js("document.querySelector('[data-notification-state]').textContent.includes('Sign in to view notifications')&&!document.querySelector('.notification-item')"))
    finally:app.wsgi_app=original
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,states=states,versions=versions,
    scope="All notification fixtures from successful actual isolated account events. 99+ uses 105 real isolated profile updates plus registration/onboarding. XSS fault injection and artificial API latency are explicitly test-only. No live records/private account screenshots.")
(OUT/"validation/browser_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Notification browser",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:print([k for k,v in checks.items() if not v]);raise SystemExit(1)
