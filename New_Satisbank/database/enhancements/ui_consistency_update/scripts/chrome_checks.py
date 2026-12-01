"""Focused Chrome checks for long-name comparison cards and small-screen dialogs."""
import base64,json
from urllib.parse import urlencode
from test_support import isolated,account,client_for,browser_module,OUT
from browser_tests_helpers import wait
checks=[]
def check(label,actual,expected=True):checks.append(dict(test=label,expected=expected,actual=actual,passed=actual==expected))
with isolated() as (app,name):
 user,_,_,_=account(name);client=client_for(app,user)
 with browser_module().browser(app,client,engine="chrome") as (cmd,js,nav):
  cmd("Page.enable")
  cmd("Page.addScriptToEvaluateOnNewDocument",source="window.__uiErrors=[];addEventListener('error',e=>window.__uiErrors.push(e.message));addEventListener('unhandledrejection',e=>window.__uiErrors.push(String(e.reason)));")
  nav("/comparison")
  banks=js("[...document.querySelector('[data-bank-select]').options].filter(o=>o.value&&!o.disabled).sort((a,b)=>b.textContent.length-a.textContent.length).slice(0,3).map(o=>o.value)")
  for width,height in [(390,844),(768,1024)]:
   cmd("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=False)
   nav("/comparison?"+urlencode([("bank",bank) for bank in banks]))
   check(str(width)+" three selected cards render",js("document.querySelectorAll('[data-comp-bank-card]').length"),3)
   check(str(width)+" selected combobox labels preserved",js("[...document.querySelectorAll('[data-bank-select]')].every(s=>s._satisCombo.input.value===s.selectedOptions[0].textContent.trim())"))
   check(str(width)+" long bank names and badges do not overlap",js("[...document.querySelectorAll('.comp-bank-card-header')].every(h=>{let a=h.querySelector('.comp-bank-heading').getBoundingClientRect(),b=h.querySelector('.comp-flag').getBoundingClientRect();return b.left>=a.right-1 || b.top>=a.bottom-1;})"))
   check(str(width)+" result page no horizontal overflow",js("document.documentElement.scrollWidth<=innerWidth+1"))
   if width==390:
    js("document.querySelector('[data-comp-bank-card]').scrollIntoView({block:'start'})")
    (OUT/"screenshots/390_comparison_results.png").write_bytes(base64.b64decode(cmd("Page.captureScreenshot",format="png")["data"]))
   nav("/recommendations")
   js("document.querySelector('[data-preferences-open]').click()")
   check(str(width)+" modal opens in Chrome",wait(js,"!!document.querySelector('[data-preferences-dialog] #survey-form')"))
   check(str(width)+" modal stays inside viewport",js("(()=>{let r=document.querySelector('[data-preferences-dialog]').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1&&r.top>=0&&r.bottom<=innerHeight+1;})()"))
   check(str(width)+" saved answers prepopulated",js("document.querySelector('[data-preferences-dialog] [name=service_quality]:checked').value"),"4")
   if width==390:
    (OUT/"screenshots/390_preferences_modal.png").write_bytes(base64.b64decode(cmd("Page.captureScreenshot",format="png")["data"]))
   cmd("Input.dispatchKeyEvent",type="keyDown",key="Escape",windowsVirtualKeyCode=27)
   cmd("Input.dispatchKeyEvent",type="keyUp",key="Escape",windowsVirtualKeyCode=27)
   check(str(width)+" Escape closes preference dialog",wait(js,"!document.querySelector('[data-preferences-dialog]').open",2))
   check(str(width)+" Chrome no JavaScript errors",js("window.__uiErrors"),[])
  cmd("Emulation.setDeviceMetricsOverride",width=390,height=420,deviceScaleFactor=1,mobile=False)
  js("document.querySelector('[data-preferences-open]').click()")
  wait(js,"!!document.querySelector('[data-preferences-dialog] #survey-form')")
  check("Short viewport modal scrolls internally",js("(()=>{let e=document.querySelector('[data-preferences-dialog]');return e.scrollHeight>e.clientHeight && getComputedStyle(e).overflowY==='auto' && e.getBoundingClientRect().height<=innerHeight;})()"))
  js("document.querySelector('[data-preferences-close]').click()")
  nav("/comparison")
  js("document.querySelector('[data-bank-select]')._satisCombo.input.click()")
  for key in ["ArrowDown","ArrowDown","ArrowUp","Enter"]:
   cmd("Input.dispatchKeyEvent",type="keyDown",key=key);cmd("Input.dispatchKeyEvent",type="keyUp",key=key)
  check("Arrow Up navigates back to default option",js("document.querySelector('[data-bank-select]').value"),"")
  check("Enter closes keyboard list",js("!document.querySelector('.ui-combobox-list:not([hidden])')"))
  cmd("Network.clearBrowserCookies");nav("/login")
  js("document.getElementById('email').value='nobody@example.invalid';document.getElementById('password').value='invalid-isolated-password';document.querySelector('form button[type=submit]').click()")
  check("Login failure becomes upper-right toast",wait(js,"!!document.querySelector('.ui-toast-error')"))
  wait(js,"document.readyState==='complete' && !!window.SatisBankUI")
  check("Login toast is outside form and auth card",js("(()=>{let t=document.querySelector('[data-toast]');return !t.closest('form,.soft-card') && getComputedStyle(t.parentElement).position==='fixed' && t.parentElement.getBoundingClientRect().right<=innerWidth;})()"))
  js("document.querySelector('[data-tour-open]').click()")
  check("Public Quick Tour works in Chrome",js("document.querySelector('[data-quick-tour]').open && location.pathname==='/login'"))
  check("Chrome final no JavaScript errors",js("window.__uiErrors"),[])
result=dict(environment="Headless Google Chrome; disposable database; temporary browser profile",checks=checks,passed=sum(r["passed"] for r in checks),failed=sum(not r["passed"] for r in checks))
(OUT/"chrome_results.json").write_text(json.dumps(result,indent=2),encoding="utf8")
print(json.dumps({k:v for k,v in result.items() if k!="checks"},indent=2))
print(json.dumps([r for r in checks if not r["passed"]],indent=2))
