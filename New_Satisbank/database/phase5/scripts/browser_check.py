"""Exercise the real wizard in Chromium over its local DevTools connection."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
import time
from urllib.request import urlopen
import websocket
from werkzeug.serving import make_server


def run_browser(app,client,width,height):
    browser=os.environ.get("SATISBANK_TEST_BROWSER") or shutil.which("chromium") or str(
        Path(os.environ.get("ProgramFiles(x86)",""))/"Microsoft/Edge/Application/msedge.exe")
    server=make_server("127.0.0.1",0,app)
    thread=Thread(target=server.serve_forever,daemon=True)
    thread.start()
    origin="http://127.0.0.1:"+str(server.server_port)
    try:
        with TemporaryDirectory(ignore_cleanup_errors=True) as temp:
            proc=subprocess.Popen([browser,"--headless","--no-sandbox","--disable-features=RendererCodeIntegrity","--disable-gpu","--disable-extensions","--no-first-run",
                "--no-default-browser-check","--disable-background-networking","--remote-debugging-port=0",
                "--user-data-dir="+temp,"about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            sock=None
            try:
                portfile=Path(temp)/"DevToolsActivePort"
                for _ in range(150):
                    if portfile.exists() and portfile.stat().st_size:
                        break
                    if proc.poll() is not None:
                        raise RuntimeError("Headless browser exited before startup")
                    time.sleep(.1)
                port=portfile.read_text().splitlines()[0]
                with urlopen("http://127.0.0.1:"+port+"/json/list",timeout=10) as stream:
                    tab=next(x for x in json.load(stream) if x["type"]=="page")
                sock=websocket.create_connection(tab["webSocketDebuggerUrl"],suppress_origin=True,timeout=10)
                serial=0
                def command(method,**params):
                    nonlocal serial
                    serial+=1
                    sock.send(json.dumps(dict(id=serial,method=method,params=params)))
                    while True:
                        reply=json.loads(sock.recv())
                        if reply.get("id")==serial:
                            if "error" in reply:
                                raise RuntimeError(reply["error"]["message"])
                            return reply["result"]
                def js(script):
                    result=command("Runtime.evaluate",expression=script,returnByValue=True)
                    if "exceptionDetails" in result:
                        raise RuntimeError(result["exceptionDetails"]["exception"].get("description","Browser script failed"))
                    return result["result"].get("value")
                command("Network.enable")
                command("Network.setBlockedURLs",urls=["https://*"])
                command("Network.setCookie",url=origin,name="session",value=client.get_cookie("session").value)
                command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
                command("Page.navigate",url=origin+"/survey")
                for _ in range(100):
                    if js("document.querySelector('[name=intent]')?.value === 'save'"):
                        break
                    time.sleep(.1)
                result=js("""(() => {
                    const f=document.querySelector('#survey-form'), one=s=>f.querySelector(s);
                    const box=(name,value)=>[...f.querySelectorAll('[name="'+name+'"]')].find(i=>i.value===value);
                    const next=()=>one('#next').click(), prev=()=>one('#previous').click();
                    const stages=[...f.querySelectorAll('[data-step]')], checks={};
                    checks.layout=document.documentElement.scrollWidth<=innerWidth+1 && one('#next').getBoundingClientRect().width>0;
                    next(); checks.required=!one('#wizard-error').hidden && !stages[0].hidden;
                    box('client_type','existing').click();
                    const bank=one('[name=current_banks]'); bank.click();
                    const search=one('#bank-search'); search.value=bank.labels[0].innerText.trim();
                    search.dispatchEvent(new Event('input',{bubbles:true}));
                    checks.search=[...f.querySelectorAll('[data-bank]')].some(e=>e.hidden) && !bank.labels[0].hidden;
                    search.value=''; search.dispatchEvent(new Event('input',{bubbles:true}));
                    box('current_banks','Other').click(); next(); checks.manual=!one('#wizard-error').hidden;
                    one('#other_bank').value='Community credit office';
                    box('client_type','prospective').click();
                    checks.prospective=one('#current-banks').disabled && !bank.checked && one('#other_bank').value==='';
                    box('client_type','existing').click(); bank.click(); box('current_banks','Other').click();
                    one('#other_bank').value='Community credit office'; next();
                    const service=one('[name=services]'); service.click(); box('services','Not sure yet').click();
                    checks.exclusive=!service.checked; service.click(); checks.exclusive &&= !box('services','Not sure yet').checked;
                    box('services','Other').click(); one('#other_service').value='<manual service>';
                    one('[name=preferences]').click(); next();
                    ['service_quality','trust_security','digital_banking'].forEach(n=>box(n,'4').click());next();
                    one('[name=accessibility]').click(); box('accessibility','No specific preference').click();
                    checks.access=f.querySelectorAll('[name=accessibility]:checked').length===1;
                    const review=one('#review').innerText;
                    checks.review=review.includes(bank.labels[0].innerText.trim()) && review.includes('Community credit office') &&
                        review.includes('<manual service>') && review.includes('Very important') && !review.includes('SVC_') &&
                        !stages[3].hidden && one('#review').querySelector('manual')===null;
                    prev(); prev(); checks.back=service.checked && one('#other_service').value==='<manual service>';
                    return checks;
                })()""")
                if not all(result.values()):
                    raise AssertionError(result)
                js("document.querySelector('#next').click();document.querySelector('#next').click();document.querySelector('#submit-preferences').click()")
                for _ in range(100):
                    if js("location.pathname") == "/dashboard":
                        break
                    time.sleep(.1)
                result["browser_save_redirect"] = js("location.pathname") == "/dashboard"
                if not result["browser_save_redirect"]:
                    raise AssertionError("Browser submission did not reach Dashboard")
                return result
            finally:
                if sock:
                    try:
                        sock.send(json.dumps({"id":99999,"method":"Browser.close"}))
                    except (OSError,websocket.WebSocketException):
                        pass
                    finally:
                        sock.close()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.terminate()
                    proc.wait(timeout=5)
    finally:
        server.shutdown()
        server.server_close()
        thread.join()

