"""Native Edge interaction checks. All requests target the isolated Flask test server."""
import time
def interactions(command,js,nav,out):
    checks={}
    def wait(expression):
        for _ in range(160):
            if js(expression):return True
            time.sleep(.05)
        return False
    def apply():
        js("document.querySelector('[data-analytics-filters]').requestSubmit()")
        return wait("!document.querySelector('[data-analytics-filters] button[type=submit]').disabled && document.querySelector('[data-analytics-results]').getAttribute('aria-busy')==='false'")
    def change(selector,value):
        import json
        js(f"var e=document.querySelector({json.dumps(selector)});e.value={json.dumps(value)};e.dispatchEvent(new Event('change',{{bubbles:true}}))")
    command("Emulation.setDeviceMetricsOverride",width=1366,height=768,deviceScaleFactor=1,mobile=False)
    nav("/analytics");time.sleep(.3)
    js("window.analyticsDocumentMarker='preserved';window.analyticsErrors=[];window.addEventListener('error',e=>analyticsErrors.push(e.message))")
    js("var s=document.querySelector('#analytics-bank-search');s.value='BDO';s.dispatchEvent(new Event('input',{bubbles:true}))")
    checks["bank name and alias search narrows canonical choices"]=js("document.querySelector('#analytics-bank').options.length>1&&document.querySelector('#analytics-bank').options.length<44")
    js("var s=document.querySelector('#analytics-bank-search');s.value='';s.dispatchEvent(new Event('input',{bubbles:true}))")
    checks["clearing search restores original inventory"]=js("document.querySelector('#analytics-bank').options.length===44")
    change("#analytics-bank","SB-001")
    checks["changed filters hide stale results"]=js("document.querySelector('[data-analytics-results]').hidden")
    checks["dynamic bank Apply completes"]=apply() and wait("new URLSearchParams(location.search).get('bank')==='SB-001'")
    checks["selected bank retained"]=js("document.querySelector('#analytics-bank').value==='SB-001'")
    checks["dynamic update preserves document and shared shell"]=js("window.analyticsDocumentMarker==='preserved'")
    change("#analytics-source","reviews");change("#analytics-respondent","Prospective");change("#analytics-service","SVC_SAVINGS")
    checks["combined unsupported filters Apply completes"]=apply() and wait("new URLSearchParams(location.search).get('source')==='reviews'")
    checks["review respondent and service scope explained"]=js("document.querySelector('[data-analytics-results]').innerText.includes('Respondent Type does not apply')&&document.querySelector('[data-analytics-results]').innerText.includes('Banking Service does not apply')")
    js("document.querySelector('[data-reset-analytics]').click()")
    checks["Reset restores default URL"]=wait("location.search===''&&!document.querySelector('[data-analytics-filters] button[type=submit]').disabled")
    checks["Reset restores four default controls"]=js("['#analytics-bank','#analytics-service','#analytics-respondent'].every(s=>document.querySelector(s).value==='')&&document.querySelector('#analytics-source').value==='all'")
    js("document.querySelector('.ana-demo-control').open=true;document.querySelector('[data-analytics-link]').click()")
    checks["synthetic activation is explicit and labelled"]=wait("!!document.querySelector('[data-demo-banner]')&&!document.querySelector('[data-analytics-filters] button[type=submit]').disabled")
    checks["synthetic survey count 150"]=js("document.querySelector('.ana-kpi-value').innerText.trim()==='150'")
    change("#analytics-respondent","Prospective")
    checks["prospective demonstration Apply completes"]=apply() and wait("new URLSearchParams(location.search).get('respondent')==='Prospective'")
    checks["prospective has no actual satisfaction scores"]=js("[...document.querySelectorAll('.ana-rating-value')].slice(0,5).every(e=>e.innerText.includes('N/A'))")
    checks["prospective filter preserves unrelated app review count"]=js("[...document.querySelectorAll('.ana-kpi-value')][2].innerText.trim()==='130'")
    change("[data-bank-metric-select]","trust_security")
    checks["metric selector changes only one chart panel"]=js("[...document.querySelectorAll('[data-bank-metric]')].filter(e=>!e.hidden).length===1&&!document.querySelector('[data-bank-metric=trust_security]').hidden")
    js("history.back()")
    checks["browser Back restores previous applied filters"]=wait("!new URLSearchParams(location.search).get('respondent')&&!document.querySelector('[data-analytics-filters] button[type=submit]').disabled")
    js("document.querySelector('[data-reset-analytics]').click()")
    checks["Reset leaves synthetic mode"]=wait("location.search===''&&!document.querySelector('[data-demo-banner]')")
    # Simulated fetch failure never resurrects stale charts.
    js("window.originalAnalyticsFetch=window.fetch;window.fetch=()=>Promise.resolve({ok:false})")
    change("#analytics-bank","SB-001");apply()
    checks["fetch error visible with recovery control"]=wait("document.querySelector('[data-analytics-status]').hasAttribute('data-error')") and js("!document.querySelector('[data-analytics-filters] button[type=submit]').disabled&&document.querySelector('[data-analytics-results]').hidden")
    js("window.fetch=window.originalAnalyticsFetch")
    checks["retry recovers after fetch error"]=apply() and wait("!document.querySelector('[data-analytics-results]').hidden")
    checks["no duplicate IDs after repeated chart updates"]=js("var ids=[...document.querySelectorAll('[id]')].map(e=>e.id);new Set(ids).size===ids.length")
    checks["no JavaScript runtime errors"]=js("analyticsErrors.length===0")
    return checks
