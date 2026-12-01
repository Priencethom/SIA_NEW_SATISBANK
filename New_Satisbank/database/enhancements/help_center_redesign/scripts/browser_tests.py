"""Actual Edge/Chrome FAQ interaction, responsive captures and shell evidence."""
import sys,json,time,base64
from snapshot_help import APP,OUT
sys.path.insert(0,str(APP))
from app import app
from browser_driver import browser,VIEWPORTS
from icon_fixture import cached_icons
from help_center_data import CATEGORIES,FAQS
checks={};shell={};versions={};groups={k:[] for k in ("search","category","accordion","navigation","responsive")}
def check(group,key,value):
    checks[key]=bool(value);groups[group].append(key)
def screenshot(cmd,name,selector=None):
    if selector:
        rect=js("(()=>{const r=document.querySelector("+json.dumps(selector)+").getBoundingClientRect();return {x:r.x+scrollX,y:r.y+scrollY,width:r.width,height:r.height,scale:1}})()")
    else:
        r=cmd("Page.getLayoutMetrics")["cssContentSize"];rect=dict(x=0,y=0,width=r["width"],height=r["height"],scale=1)
    r=cmd("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=rect)
    (OUT/"screenshots/after"/(name+".png")).write_bytes(base64.b64decode(r["data"]))
def query(value):
    js("(()=>{const e=document.querySelector('[data-help-search]');e.value="+json.dumps(value)+";e.dispatchEvent(new Event('input',{bubbles:true}));})()")
def ids():return js("[...document.querySelectorAll('[data-help-faq]')].filter(e=>!e.hidden).map(e=>e.dataset.helpId)")
def click(selector):js("document.querySelector("+json.dumps(selector)+").click()")
def key(name,code,num):
    cmd("Input.dispatchKeyEvent",type="keyDown",key=name,code=code,windowsVirtualKeyCode=num,**({"text":"\r","unmodifiedText":"\r"} if name=="Enter" else {}))
    cmd("Input.dispatchKeyEvent",type="keyUp",key=name,code=code,windowsVirtualKeyCode=num)
client=app.test_client();client.get("/login")
with client.session_transaction() as s:s["guest"]=True
for engine in ("edge","chrome"):
    with cached_icons(app),browser(app,client,engine=engine) as (cmd,js,nav):
        versions[engine]=cmd("Browser.getVersion")["product"]
        cmd("Page.enable");cmd("Emulation.setFocusEmulationEnabled",enabled=True)
        for width,height in VIEWPORTS:
            cmd("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
            nav("/help-support")
            for _ in range(40):
                if js("Boolean(document.querySelector('[data-help-root]')?.dataset.helpReady)&&document.fonts.check('16px remixicon')"):break
                time.sleep(.1)
            state=f"{engine}-{width}"
            check("responsive",state+" no overflow",js("document.documentElement.scrollWidth<=innerWidth+1"))
            check("responsive",state+" valid structure",js("document.compatMode==='CSS1Compat'&&document.querySelectorAll('head').length===1&&document.querySelectorAll('body').length===1&&!document.querySelector('body meta,body link[rel=stylesheet]')"))
            check("responsive",state+" white cards",js("[...document.querySelectorAll('[data-help-card]')].every(e=>getComputedStyle(e).backgroundColor==='rgb(255, 255, 255)')"))
            check("responsive",state+" nineteen requirements",js("new Set([...document.querySelectorAll('[data-help-requirement]')].flatMap(e=>e.dataset.helpRequirement.split(' '))).size===19"))
            check("responsive",state+" supported existing font and glyphs",js("document.fonts.check('16px remixicon')&&[...document.querySelectorAll('.help-center-content i[class*=ri-]')].every(e=>!['none','normal','\"\"'].includes(getComputedStyle(e,'::before').content))"))
            check("responsive",state+" accurate initial count",len(ids())==len(FAQS) and js("document.querySelector('[data-help-count]').textContent")==f"Showing {len(FAQS)} help topics")
            check("accordion",state+" answers collapsed",js("[...document.querySelectorAll('[data-help-toggle]')].every(e=>e.getAttribute('aria-expanded')==='false'&&document.getElementById(e.getAttribute('aria-controls')).hidden)"))
            check("responsive",state+" category columns",js("getComputedStyle(document.querySelector('.hc-category-grid')).gridTemplateColumns.split(' ').length")==(1 if width<600 else 2 if width<=1050 else 3))
            check("responsive",state+" unique associated IDs",js("(()=>{const a=[...document.querySelectorAll('[id]')].map(e=>e.id);return a.length===new Set(a).size&&[...document.querySelectorAll('[data-help-toggle]')].every(e=>document.getElementById(e.getAttribute('aria-controls'))?.getAttribute('aria-labelledby')===e.id)})()"))
            shell[state]=js("['.top-header','.sidebar'].map(s=>{let e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return {selector:s,html:e.outerHTML,x:r.x,y:r.y,width:r.width,height:r.height,font:c.fontFamily,background:c.backgroundColor}})")
            screenshot(cmd,f"{engine}_{width}")
            if engine=="edge" and width==1366:
                for part in ("introduction","categories","faqs","guides","troubleshooting","support","about","legal"):
                    screenshot(cmd,part+"_1366","[data-help-section="+part+"]")
            # Search questions/answers/category/keywords; preserve exact natural input.
            for label,value,expected in (
                ("question","Does SatisBank open bank accounts",["transactions"]),
                ("answer","arithmetic mean",["calculation"]),
                ("category","Getting Started",[f[0] for f in FAQS if f[1]=="getting-started"]),
                ("keyword","seventy",["threshold"]),
                ("case trim","  MaTcH ScOrE  ",[f[0] for f in FAQS if "match score" in (" ".join((f[2],f[3],f[4]))).lower()]),
                ("partial","Havers",["distance"]),
                ("whitespace","   ",[f[0] for f in FAQS]),
            ):
                query(value)
                check("search",state+" "+label,ids()==expected)
                check("search",state+" "+label+" count",str(len(expected)) in js("document.querySelector('[data-help-count]').textContent"))
            query("zzzz-no-help-topic")
            check("search",state+" no results",not ids() and js("!document.querySelector('[data-help-empty]').hidden&&document.querySelector('[data-help-count]').textContent==='0 help topics found'"))
            if engine=="edge" and width==1366:screenshot(cmd,"no_results_1366","[data-help-section=faqs]")
            click("[data-help-empty] [data-help-clear-filters]")
            check("search",state+" Clear Filters restores all",len(ids())==len(FAQS) and js("document.querySelector('[data-help-search]').value===''&&document.querySelector('[data-help-filter=all]').getAttribute('aria-pressed')==='true'"))
            for category,name,_,_ in CATEGORIES:
                click("[data-help-filter="+category+"]")
                check("category",state+" filter "+category,ids()==[f[0] for f in FAQS if f[1]==category])
                check("category",state+" pressed "+category,js("document.querySelector('[data-help-category="+category+"]').getAttribute('aria-pressed')==='true'&&document.querySelector('[data-help-filter="+category+"]').getAttribute('aria-pressed')==='true'"))
            click("[data-help-category=recommendations]")
            check("category",state+" browse card selects and focuses",js("document.activeElement.dataset.helpFilter==='recommendations'") and ids()==[f[0] for f in FAQS if f[1]=="recommendations"])
            if engine=="edge" and width==1366:screenshot(cmd,"category_filter_1366","[data-help-section=faqs]")
            query("minimum")
            check("search",state+" combined search/category",ids()==["threshold"])
            if engine=="edge" and width==1366:screenshot(cmd,"search_results_1366","[data-help-section=faqs]")
            click("[data-help-clear-search]")
            check("search",state+" clear search preserves category",ids()==[f[0] for f in FAQS if f[1]=="recommendations"] and js("document.activeElement.matches('[data-help-search]')"))
            query("minimum");click("#hc-question-threshold")
            check("accordion",state+" expanded after filtering",js("document.querySelector('#hc-question-threshold').getAttribute('aria-expanded')==='true'&&!document.querySelector('#hc-answer-threshold').hidden&&document.querySelector('#hc-question-threshold i').classList.contains('ri-arrow-up-s-line')"))
            if engine=="edge" and width==1366:screenshot(cmd,"expanded_faq_1366","[data-help-section=faqs]")
            click("#hc-question-threshold")
            check("accordion",state+" collapse and icon",js("document.querySelector('#hc-answer-threshold').hidden&&document.querySelector('#hc-question-threshold i').classList.contains('ri-arrow-down-s-line')"))
            js("document.querySelector('#hc-question-threshold').focus()");key("Enter","Enter",13)
            check("accordion",state+" Enter expands",js("!document.querySelector('#hc-answer-threshold').hidden"))
            key(" ","Space",32)
            check("accordion",state+" Space collapses",js("document.querySelector('#hc-answer-threshold').hidden"))
            key("Tab","Tab",9)
            check("navigation",state+" keyboard focus visible",js("getComputedStyle(document.activeElement).outlineStyle==='solid'&&parseFloat(getComputedStyle(document.activeElement).outlineWidth)>=2"))
            query("<img src=x onerror=alert(1)>")
            check("search",state+" input stays text",not ids() and js("!document.querySelector('.help-center-content img')"))
            click("[data-help-empty] [data-help-clear-filters]")
            query("password");before_url=js("location.href")
            query("ratings")
            check("search",state+" local state no navigation",js("location.href")==before_url)
            click("[data-help-clear-search]")
            # Native guide expansion/arrow and legal routes.
            click("[data-help-guide=matches] summary")
            check("navigation",state+" guide expands",js("document.querySelector('[data-help-guide=matches]').open&&document.querySelectorAll('.hc-process li').length===6"))
            if engine=="edge" and width==1366:screenshot(cmd,"recommendation_guide_1366","[data-help-guide=matches]")
            click("[data-help-guide=matches] summary")
            check("navigation",state+" guide collapses",not js("document.querySelector('[data-help-guide=matches]').open"))
            check("responsive",state+" no overflow after interactions",js("document.documentElement.scrollWidth<=innerWidth+1"))
            check("responsive",state+" live result announcements",js("document.querySelector('[data-help-count]').getAttribute('aria-live')==='polite'"))
        for path in ("/how-it-works","/privacy-policy","/terms-and-conditions"):
            nav("/help-support");click("[data-help-section=legal] a[href='"+path+"']")
            for _ in range(80):
                if js("document.readyState==='complete'&&location.pathname==="+json.dumps(path)):break
                time.sleep(.1)
            check("navigation",engine+" native legal "+path,js("location.pathname")==path)
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,shell=shell,versions=versions,
scope="Read-only existing guest session, local search/filter/accordion actions; temporary profiles and exact existing pinned icon test cache. No private account, test insert, GPS or external navigation.")
(OUT/"validation/after_browser.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
for group,keys in groups.items():
    (OUT/f"validation/{group}_results.json").write_text(json.dumps(dict(passed=sum(checks[k] for k in keys),failed=sum(not checks[k] for k in keys),checks={k:checks[k] for k in keys}),indent=2),encoding="utf-8")
print("Help browser",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:print([k for k,v in checks.items() if not v]);raise SystemExit(1)
