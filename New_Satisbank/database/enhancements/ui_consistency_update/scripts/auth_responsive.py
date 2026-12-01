"""Responsive checks for legal screens and the standalone reused questionnaire."""
import json
from test_support import isolated,account,client_for,browser_module,OUT
checks=[]
def check(t,a,e=True):checks.append(dict(test=t,expected=e,actual=a,passed=a==e))
with isolated() as (app,name):
 user,_,_,_=account(name)
 with browser_module().browser(app,client_for(app,user)) as (cmd,js,nav):
  cmd("Page.enable");cmd("Page.addScriptToEvaluateOnNewDocument",source="window.__uiErrors=[];addEventListener('error',e=>window.__uiErrors.push(e.message));addEventListener('unhandledrejection',e=>window.__uiErrors.push(String(e.reason)));")
  for width,height in [(1366,900),(768,1024),(390,844)]:
   cmd("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=False)
   for path in ["/privacy-policy","/terms-and-conditions","/survey?edit=1&return_to=profile"]:
    nav(path)
    check(str(width)+" "+path+" no page overflow",js("document.documentElement.scrollWidth<=innerWidth+1"))
    check(str(width)+" "+path+" no JS errors",js("window.__uiErrors"),[])
   check(str(width)+" standalone wizard initializes",js("document.getElementById('survey-form').dataset.wizardReady"),"true")
   js("document.getElementById('next').click()")
   check(str(width)+" standalone wizard advances",js("document.getElementById('step-label').textContent.startsWith('Step 2 of 4')"))
result=dict(checks=checks,passed=sum(x["passed"] for x in checks),failed=sum(not x["passed"] for x in checks))
(OUT/"auth_responsive_results.json").write_text(json.dumps(result,indent=2),encoding="utf8")
print(json.dumps({k:v for k,v in result.items() if k!="checks"},indent=2));print(json.dumps([x for x in checks if not x["passed"]],indent=2))
