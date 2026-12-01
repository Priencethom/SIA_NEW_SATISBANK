"""Actual isolated form requests and existing wizard; no credentials in output/screenshots."""
import sys,json,time,secrets
from snapshot_profile import snapshot,APP,OUT
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from fixtures import create,client_for,PASSWORD
from browser_driver import browser,VIEWPORTS
checks={}
with snapshot.isolated() as name:
    DB_CONFIG["database"]=name
    for engine in ("edge","chrome"):
        user,_=create(name,address=None);client=client_for(app,user)
        with browser(app,client,engine=engine) as (cmd,js,nav):
            cmd("Page.enable");cmd("Page.bringToFront");cmd("Emulation.setFocusEmulationEnabled",enabled=True)
            def check(n,expression):checks[engine+" "+n]=bool(js(expression))
            def click(s):js("(()=>{let e=document.querySelector("+json.dumps(s)+");e.focus();e.click()})()");time.sleep(.1)
            def fill(s,v):js("(()=>{let e=document.querySelector("+json.dumps(s)+");e.value="+json.dumps(v)+";e.dispatchEvent(new Event('input',{bubbles:true}))})()")
            def wait(expression):
                for _ in range(100):
                    if js(expression):return True
                    time.sleep(.1)
                return False
            nav("/profile");time.sleep(.2)
            click("[data-edit-profile]")
            check("Edit opens and prepopulates","document.querySelector('[data-profile-edit]').open&&document.querySelector('#profile_full_name').value==='Profile Test Account'")
            fill("#profile_full_name","Discarded Local Name");click("[data-profile-edit] [data-profile-cancel]")
            check("Cancel closes restores focus no update","!document.querySelector('[data-profile-edit]').open&&document.activeElement.matches('[data-edit-profile]')&&document.querySelector('[data-profile-name]').textContent==='Profile Test Account'")
            click("[data-edit-profile]")
            check("reopen current real values","document.querySelector('#profile_full_name').value==='Profile Test Account'")
            fill("#profile_email","new-"+secrets.token_hex(5)+"@example.invalid")
            check("email confirmation conditional","!document.querySelector('[data-profile-email-verification]').hidden&&document.querySelector('#email_current_password').required")
            fill("#profile_email",js("JSON.parse(document.querySelector('#profile-account-data').textContent).email"))
            check("unchanged email no password requirement","document.querySelector('[data-profile-email-verification]').hidden&&!document.querySelector('#email_current_password').required")
            fill("#profile_full_name","Elena María O'Neil")
            js("window.__originalFetch=fetch;window.__requests=0;window.fetch=(...args)=>{__requests++;return __originalFetch(...args).then(r=>new Promise(resolve=>setTimeout(()=>resolve(r),350)))};document.querySelector('[data-profile-form=edit]').requestSubmit();document.querySelector('[data-profile-form=edit]').dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}))")
            check("pending duplicate form prevented","__requests===1&&document.querySelector('[data-profile-form=edit] button[type=submit]').disabled")
            checks[engine+" actual name save completes"]=wait("!document.querySelector('[data-profile-edit]').open&&document.querySelector('[data-profile-name]').textContent===\"Elena María O'Neil\"")
            check("avatar and existing header data refreshed","document.querySelector('[data-profile-initials]').textContent==='EM'&&document.querySelector('.top-header .profile-chip span').textContent===\"Elena María O'Neil\"")
            check("actual success feedback","document.querySelector('[data-profile-status]').textContent==='Your profile has been updated successfully.'")
            click("[data-edit-profile]");fill("#profile_full_name","Different NonSensitive Value")
            js("window.fetch=()=>Promise.resolve(new Response('fictional failure',{status:503}));document.querySelector('[data-profile-form=edit]').requestSubmit()");time.sleep(.2)
            check("failed update remains retryable and retains values","document.querySelector('[data-profile-edit]').open&&!document.querySelector('[data-profile-form=edit] button[type=submit]').disabled&&document.querySelector('#profile_full_name').value==='Different NonSensitive Value'&&document.querySelector('[data-profile-edit] [data-profile-form-errors]').textContent.includes('Unable to update')")
            js("window.fetch=__originalFetch");click("[data-profile-edit] [data-profile-cancel]")
            click('[data-profile-open="password"]')
            check("three password fields initially empty","['current_password','new_password','confirm_new_password'].every(id=>{let e=document.getElementById(id);return e.type==='password'&&!e.value})")
            fill("#current_password",PASSWORD)
            click('[data-profile-password="current_password"]')
            check("visibility independent preserves input","document.querySelector('#current_password').type==='text'&&document.querySelector('#current_password').value.length>15&&document.querySelector('#new_password').type==='password'&&document.querySelector('[data-profile-password=current_password]').getAttribute('aria-pressed')==='true'")
            click('[data-profile-password="current_password"]')
            check("visibility hides same field","document.querySelector('#current_password').type==='password'")
            for field in ("new_password","confirm_new_password"):
                fill("#"+field,"draft-"+secrets.token_urlsafe(20));click('[data-profile-password="'+field+'"]')
                check(field+" independent control","document.querySelector('#"+field+"').type==='text'")
            click("[data-profile-password-dialog] [data-profile-cancel]")
            check("closing clears secrets resets visibility","['current_password','new_password','confirm_new_password'].every(id=>{let e=document.getElementById(id);return !e.value&&e.type==='password'})")
            click('[data-profile-open="password"]')
            cmd("Input.dispatchKeyEvent",type="keyDown",key="Escape",code="Escape",windowsVirtualKeyCode=27)
            check("Escape closes and returns focus","!document.querySelector('[data-profile-password-dialog]').open&&document.activeElement.matches('[data-profile-open=password]')")
            click('[data-profile-open="password"]')
            fill("#current_password",PASSWORD)
            new_password="replacement-"+secrets.token_urlsafe(22)
            fill("#new_password",new_password);fill("#confirm_new_password","mismatch")
            check("client confirmation validation","!document.querySelector('#confirm_new_password').checkValidity()")
            fill("#confirm_new_password",new_password)
            js("document.querySelector('[data-profile-form=password]').requestSubmit()")
            checks[engine+" password update response confirmed"]=wait("!document.querySelector('[data-profile-password-dialog]').open&&document.querySelector('[data-profile-status]').textContent==='Your password has been changed successfully.'")
            check("no secret storage or repopulation","document.querySelectorAll('input[type=password]').length===4&&[...document.querySelectorAll('input[type=password]')].every(e=>!e.value)&&localStorage.length===0&&sessionStorage.length===0")
            # Existing wizard runs its own original JS; no new questionnaire.
            nav("/survey?edit=1&return_to=profile");time.sleep(.3)
            check("wizard prepopulates all saved selections","document.querySelector('[name=client_type][value=existing]').checked&&document.querySelector('[name=current_banks][value=\"SB-001\"]').checked&&document.querySelector('[name=service_quality][value=\"4\"]').checked")
            js("document.querySelector('[name=client_type][value=prospective]').click()")
            check("existing conditional current bank behavior","document.querySelector('#current-banks').disabled")
            click("#next")
            js("document.querySelector('[name=services][value=\"Not sure yet\"]').click()")
            check("existing service exclusive behavior","[...document.querySelectorAll('[name=services]:checked')].length===1")
            click("#next")
            js("document.querySelector('[name=service_quality][value=\"5\"]').click()")
            click("#next")
            js("document.querySelector('[name=accessibility][value=\"No specific preference\"]').click()")
            check("existing review step and exclusivity","document.querySelector('#review').textContent.includes('Prospective')&&document.querySelectorAll('[name=accessibility]:checked').length===1")
            click("#submit-preferences")
            checks[engine+" wizard returns Profile"]=wait("location.pathname==='/profile'&&!!document.querySelector('[data-profile]')")
            check("saved answers progress refresh","document.querySelector('[data-profile-rating=service_quality]').getAttribute('aria-valuenow')==='5'&&document.querySelector('[data-profile-section=preferences]').textContent.includes('Not Currently a Bank Client')")
            check("preference success uses one existing flash message","document.querySelector('[data-profile-status]').textContent==='Your banking preferences have been updated successfully.'&&getComputedStyle(document.querySelector('[data-profile-status]')).color==='rgb(22, 163, 74)'&&[...document.querySelectorAll('p[role=status]')].filter(e=>e.textContent.includes('Your banking preferences have been updated successfully.')).length===1")
            # Current dynamic Dashboard user greeting reads the updated account.
            nav("/dashboard");time.sleep(.2)
            check("dynamic dashboard name after edit","document.querySelector('.dash-eyebrow').textContent.includes('Elena')")
    # Long real account fields and historical missing preferences at all required sizes.
    long_name="Alexandra "+"Longname "*9
    long_user,long_email=create(name,"missing",full_name=long_name.strip(),email="long."+("a"*48)+"@example.invalid",address="Fictional "+("Long Street "*15))
    long_client=client_for(app,long_user)
    with long_client.session_transaction() as state:state["user"]=long_name.strip()
    with browser(app,long_client) as (cmd,js,nav):
        for width,height in VIEWPORTS:
            cmd("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
            nav("/profile");time.sleep(.2)
            checks["long names email address "+str(width)]=js("document.documentElement.scrollWidth<=innerWidth+1&&document.querySelector('[data-profile-email]').textContent.length>60")
result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
 policy="Actual isolated account/password requests and original onboarding wizard in Edge/Chrome. Credential values exist only in memory, not output or screenshots.")
(OUT/"validation/browser_interactions.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
print("Profile browser",result["passed"],"passed;",result["failed"],"failed")
if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
