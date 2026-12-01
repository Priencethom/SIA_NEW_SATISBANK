"""Real existing sidebar navigation/CSS checks with fresh temporary browsers; read-only guest."""
import sys,json,time,base64
from sidebar_audit import APP,OUT
sys.path.insert(0,str(APP))
from app import app
from browser_driver import browser
from icon_fixture import cached_icons
VIEWPORTS=((1920,1080),(1366,768),(1280,720),(768,1024),(390,844),(360,800))
phase=sys.argv[1];checks={};states={};versions={}
def check(k,v):checks[k]=bool(v)
def click(selector):js("document.querySelector("+json.dumps(selector)+").click()")
def screen(name):
    r=cmd("Page.captureScreenshot",format="png",captureBeyondViewport=False)
    (OUT/"screenshots"/phase/(name+".png")).write_bytes(base64.b64decode(r["data"]))
def key(name,code,n):
    cmd("Input.dispatchKeyEvent",type="keyDown",key=name,code=code,windowsVirtualKeyCode=n,**({"text":"\r","unmodifiedText":"\r"} if name=="Enter" else {}))
    cmd("Input.dispatchKeyEvent",type="keyUp",key=name,code=code,windowsVirtualKeyCode=n)
def layout():
    return js("(()=>{let rect=s=>{let e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return {x:r.x,y:r.y,width:r.width,height:r.height,font:c.fontFamily,background:c.backgroundColor,display:c.display,position:c.position,flexDirection:c.flexDirection}};return {sidebar:rect('.sidebar'),main:rect('.main-content'),header:rect('.top-header'),headerHTML:document.querySelector('.top-header').outerHTML,sidebarHTML:document.querySelector('.sidebar').outerHTML,bodyDirection:getComputedStyle(document.body).flexDirection,nav:[...document.querySelectorAll('.sidebar a')].map(e=>({text:e.textContent.trim(),href:e.getAttribute('href'),icons:[...e.querySelectorAll('i')].map(e=>e.className)})),logo:{src:document.querySelector('.logo-image').getAttribute('src'),naturalWidth:document.querySelector('.logo-image').naturalWidth,naturalHeight:document.querySelector('.logo-image').naturalHeight}}})()")
client=app.test_client();client.get("/login")
with client.session_transaction() as s:s["guest"]=True
for engine in (("edge",) if phase=="before" else ("edge","chrome")):
    with cached_icons(app),browser(app,client,engine) as (cmd,js,nav):
        versions[engine]=cmd("Browser.getVersion")["product"];cmd("Page.enable");cmd("Page.bringToFront");cmd("Emulation.setFocusEmulationEnabled",enabled=True)
        for width,height in VIEWPORTS:
            cmd("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600);nav("/dashboard")
            for _ in range(30):
                if js("document.fonts.check('16px remixicon')"):break
                time.sleep(.1)
            time.sleep(.2);name=f"{engine}-{width}";states[name]=layout();screen(f"{engine}_{width}")
            if phase=="before":continue
            check(name+" viewport no overflow",js("document.documentElement.scrollWidth<=innerWidth+1"))
            check(name+" sidebar no horizontal overflow",js("(()=>{let e=document.querySelector('.sidebar');return e.scrollWidth<=e.clientWidth+1})()"))
            check(name+" expected existing layout",states[name]["bodyDirection"]==("column" if width<=800 else "row") and states[name]["sidebar"]["width"]==(js("document.documentElement.clientWidth") if width<=800 else 240))
            check(name+" main follows existing layout",abs(states[name]["main"]["x"]-(0 if width<=800 else 240))<1 and (width>800 or abs(states[name]["main"]["y"]-states[name]["sidebar"]["height"])<1))
            check(name+" logo aspect preserved",js("(()=>{let e=document.querySelector('.logo-image'),r=e.getBoundingClientRect();return e.naturalWidth>0&&Math.abs(r.width/r.height-e.naturalWidth/e.naturalHeight)<.01})()"))
            check(name+" logo no crop",js("(()=>{let l=document.querySelector('.logo-image').getBoundingClientRect(),s=document.querySelector('.sidebar').getBoundingClientRect();return l.width>100&&l.left>=s.left&&l.right<=s.right&&getComputedStyle(document.querySelector('.logo-image')).objectFit==='contain'})()"))
            check(name+" active blue and white",js("(()=>{let e=document.querySelector('.nav-item.active'),c=getComputedStyle(e);return e.textContent.trim()==='Dashboard'&&c.backgroundColor==='rgb(0, 82, 204)'&&c.color==='rgb(255, 255, 255)'&&getComputedStyle(e.querySelector('i')).color===c.color})()"))
            check(name+" neutral inactive",js("getComputedStyle(document.querySelector('.nav-item:not(.active)')).color==='rgb(30, 41, 59)'"))
            check(name+" white Help card",js("getComputedStyle(document.querySelector('.help-card')).backgroundColor==='rgb(255, 255, 255)'"))
            check(name+" Help button blue",js("getComputedStyle(document.querySelector('.help-btn')).backgroundColor==='rgb(0, 82, 204)'&&getComputedStyle(document.querySelector('.help-btn')).color==='rgb(255, 255, 255)'"))
            check(name+" Logout red",js("getComputedStyle(document.querySelector('.logout-btn')).color==='rgb(220, 38, 38)'"))
            check(name+" dimensions touch friendly",js("[...document.querySelectorAll('.sidebar .nav-item,.sidebar .sub-item,.sidebar .logout-btn')].filter(e=>e.getBoundingClientRect().height).every(e=>e.getBoundingClientRect().height>=40)"))
            for ident in ("bank-info-submenu","general-submenu"):
                selector=".sidebar button[data-target="+ident+"]";click(selector)
                check(name+" expands "+ident,js("!document.getElementById('"+ident+"').classList.contains('collapsed')&&document.querySelector('"+selector+"').getAttribute('aria-expanded')==='true'&&document.querySelector('"+selector+"').classList.contains('open')"))
            check(name+" expanded navigation no Help overlap",js("document.querySelector('.help-card').getBoundingClientRect().top>=document.querySelector('.nav-menu').getBoundingClientRect().bottom"))
            check(name+" all submenu labels visible",js("[...document.querySelectorAll('.sub-item')].every(e=>e.getBoundingClientRect().height>=40&&getComputedStyle(e).visibility==='visible')"))
            check(name+" expanded sidebar scrolls when needed",js("(()=>{let e=document.querySelector('.sidebar');e.scrollTop=e.scrollHeight;return e.scrollHeight<=e.clientHeight+1||e.scrollTop>0})()"))
            check(name+" Logout reachable",js("(()=>{let e=document.querySelector('.sidebar'),l=document.querySelector('.logout-btn');l.scrollIntoView({block:'nearest'});let r=l.getBoundingClientRect(),s=e.getBoundingClientRect();return r.top>=s.top&&r.bottom<=s.bottom+1})()"))
            if engine=="edge" and width==1280:screen("expanded_scrolled_1280")
            js("document.querySelector('.sidebar').scrollTop=0;window.scrollTo(0,0)")
            for ident in ("bank-info-submenu","general-submenu"):
                click(".sidebar button[data-target="+ident+"]")
                check(name+" collapses "+ident,js("document.getElementById('"+ident+"').classList.contains('collapsed')&&document.querySelector('.sidebar button[data-target="+ident+"]').getAttribute('aria-expanded')==='false'"))
            js("document.querySelector('.sidebar .nav-item').focus()");key("Tab","Tab",9)
            check(name+" visible keyboard focus",js("getComputedStyle(document.activeElement).outlineStyle==='solid'&&parseFloat(getComputedStyle(document.activeElement).outlineWidth)>=2&&Boolean(document.activeElement.closest('.sidebar'))"))
            js("document.querySelector('.sidebar button[data-target=bank-info-submenu]').focus()");key("Enter","Enter",13)
            check(name+" native keyboard expansion",js("!document.querySelector('#bank-info-submenu').classList.contains('collapsed')"))
            key(" ","Space",32)
            check(name+" native keyboard collapse",js("document.querySelector('#bank-info-submenu').classList.contains('collapsed')"))
        # Existing active states from real public routes and submenu destinations.
        cmd("Emulation.setDeviceMetricsOverride",width=1366,height=768,deviceScaleFactor=1,mobile=False)
        for path,selector in (("/comparison",".nav-item.active"),("/analytics",".nav-item.active"),("/recommendations",".nav-item.active"),("/bank-profile",".active-submenu"),("/nearby-banks",".active-submenu"),("/how-it-works",".active-submenu")):
            nav(path)
            if phase=="after":
                check(engine+" actual active "+path,js("(()=>{let e=document.querySelector('"+selector+"');return Boolean(e)&&e.getAttribute('href')==='"+path+"'&&getComputedStyle(e).backgroundColor==='rgb(0, 82, 204)'&&getComputedStyle(e).color==='rgb(255, 255, 255)'})()"))
        nav("/dashboard")
        if phase=="after":
            # Real pointer hover and unchanged dimensions.
            rect=js("(()=>{let r=document.querySelector('.sidebar a[href=\"/comparison\"]').getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}})()")
            cmd("Input.dispatchMouseEvent",type="mouseMoved",x=rect["x"]+20,y=rect["y"]+20);time.sleep(.25)
            check(engine+" hover white blue stationary",js("(()=>{let e=document.querySelector('.sidebar a[href=\"/comparison\"]'),r=e.getBoundingClientRect(),c=getComputedStyle(e);return c.backgroundColor==='rgb(255, 255, 255)'&&c.color==='rgb(0, 82, 204)'&&c.transform==='none'&&r.width==="+str(rect["width"])+"&&r.height==="+str(rect["height"])+"})()"))
            if engine=="edge":screen("hover_focus_1366")
            cmd("Emulation.setEmulatedMedia",features=[dict(name="prefers-reduced-motion",value="reduce")])
            check(engine+" reduced motion",js("parseFloat(getComputedStyle(document.querySelector('.arrow')).transitionDuration)===0"))
            cmd("Emulation.setEmulatedMedia",features=[])
            click(".sidebar .help-btn")
            for _ in range(80):
                if js("document.readyState==='complete'&&location.pathname==='/help-support'"):break
                time.sleep(.1)
            check(engine+" Help destination",js("location.pathname==='/help-support'&&document.querySelector('[data-help-root]')!==null"))
            click(".sidebar .logout-btn")
            for _ in range(80):
                if js("document.readyState==='complete'&&location.pathname==='/login'"):break
                time.sleep(.1)
            check(engine+" Logout destination and session clear",js("location.pathname==='/login'"))
result=dict(passed=sum(checks.values()),failed=sum(not x for x in checks.values()),checks=checks,states=states,versions=versions,scope="Real read-only guest page renders, existing submenu JS and native Help/Logout links; fresh browser profiles and exact existing pinned icon test cache. No personal account or database write.")
(OUT/f"validation/{phase}_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print(phase,result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:print([k for k,v in checks.items() if not v]);raise SystemExit(1)
