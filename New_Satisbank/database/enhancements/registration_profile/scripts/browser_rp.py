"""Browser helper uses a fresh headless Edge profile; no personal browser session."""
import base64,json,os,subprocess,time
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.request import urlopen
import websocket
from werkzeug.serving import make_server,WSGIRequestHandler

class Quiet(WSGIRequestHandler):
    def log_request(self,*a,**k):pass

def browser_check(app,client,out,phase):
    result={};out=Path(out);out.mkdir(parents=True,exist_ok=True)
    server=make_server("127.0.0.1",0,app,request_handler=Quiet);thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    origin="http://127.0.0.1:"+str(server.server_port)
    executable=Path(os.environ["ProgramFiles(x86)"])/"Microsoft/Edge/Application/msedge.exe"
    with TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        proc=subprocess.Popen([str(executable),"--headless","--no-sandbox","--disable-features=RendererCodeIntegrity","--disable-gpu","--disable-extensions","--no-first-run","--disable-background-networking","--remote-debugging-port=0","--user-data-dir="+temp,"about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        socket=None
        try:
            portfile=Path(temp)/"DevToolsActivePort"
            for _ in range(120):
                if portfile.exists() and portfile.stat().st_size:break
                time.sleep(.1)
            port=portfile.read_text().splitlines()[0]
            with urlopen("http://127.0.0.1:"+port+"/json/list") as response:tab=next(t for t in json.load(response) if t["type"]=="page")
            socket=websocket.create_connection(tab["webSocketDebuggerUrl"],suppress_origin=True,timeout=15)
            serial=0
            def command(method,**params):
                nonlocal serial
                serial+=1;socket.send(json.dumps(dict(id=serial,method=method,params=params)))
                while True:
                    r=json.loads(socket.recv())
                    if r.get("id")==serial:
                        if "error" in r:raise RuntimeError(r["error"])
                        return r["result"]
            def js(code):
                r=command("Runtime.evaluate",expression=code,returnByValue=True)
                if "exceptionDetails" in r:raise RuntimeError(r["exceptionDetails"])
                return r["result"].get("value")
            command("Network.enable")
            command("Network.setBlockedURLs",urls=["https://*"])
            def nav(path,authenticated=False):
                command("Network.clearBrowserCookies")
                if authenticated:
                    command("Network.setCookie",url=origin,name="session",value=client.get_cookie("session").value)
                command("Page.navigate",url=origin+path)
                for _ in range(120):
                    if js("document.readyState==='complete' && !!document.querySelector('form, .module-content') && location.pathname==="+json.dumps(path.split("?")[0])):break
                    time.sleep(.1)
                js("window.scrollTo(0,0)")
            def fullshot():
                size=command("Page.getLayoutMetrics")["cssContentSize"]
                return command("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
            for width,height in [(1366,768),(768,1024),(390,844),(360,800)]:
                command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
                nav("/register")
                result[f"{width} registration no overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
                result[f"{width} registration card scrolls"]=js("(()=>{let e=document.querySelector('form.soft-card');return ['auto','scroll'].includes(getComputedStyle(e).overflowY)&&e.clientHeight>100})()")
                result[f"{width} password toggle"]=js("document.querySelector('[data-password]').click();document.getElementById('password').type==='text'")
                command("Page.captureScreenshot",format="png",captureBeyondViewport=False)
                shot=command("Page.captureScreenshot",format="png",captureBeyondViewport=False)
                (out/f"register_{width}.png").write_bytes(base64.b64decode(shot["data"]))
                if phase=="after":
                    result[f"{width} registration field order"]=js("JSON.stringify([...document.querySelectorAll('form .field input')].map(x=>x.name))===JSON.stringify(['full_name','address','email','password','confirm_password'])")
                    result[f"{width} registration strength indicator"]=js("!!document.querySelector('[data-strength-for=\"password\"]')")
                nav("/profile",True)
                result[f"{width} profile no overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
                if phase=="after":
                    result[f"{width} three profile sections"]=js("document.querySelectorAll('[data-profile-section]').length===3")
                    result[f"{width} edit link keyboard focus"]=js("let a=document.querySelector('[data-edit-profile]');a.focus();document.activeElement===a")
                shot=fullshot()
                (out/f"profile_{width}.png").write_bytes(base64.b64decode(shot["data"]))
                if phase=="after":
                    nav("/profile?edit=1",True)
                    result[f"{width} edit fields and cancel"]=js("!!document.getElementById('profile_full_name')&&!!document.getElementById('profile_address')&&!!document.getElementById('profile_email')&&!!document.querySelector('[data-cancel-profile]')")
                    result[f"{width} email change password required"]=js("let e=document.getElementById('profile_email');e.value='changed@example.invalid';e.dispatchEvent(new Event('input'));document.getElementById('email_current_password').required")
                    result[f"{width} edit no overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
                    shot=fullshot()
                    (out/f"profile_edit_{width}.png").write_bytes(base64.b64decode(shot["data"]))
                    nav("/profile?password=1",True)
                    result[f"{width} password controls"]=js("document.querySelectorAll('[data-password]').length===3&&!!document.querySelector('[data-strength-for=\"new_password\"]')")
                    result[f"{width} password matching feedback"]=js("let p=document.getElementById('new_password'),c=document.getElementById('confirm_new_password');p.value='a longer unique passphrase';c.value='different';c.dispatchEvent(new Event('input'));!c.checkValidity()")
                    result[f"{width} password no overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
                    shot=fullshot()
                    (out/f"profile_password_{width}.png").write_bytes(base64.b64decode(shot["data"]))
            if phase=="after":
                nav("/profile?edit=1",True)
                js("document.getElementById('profile_full_name').value='Edited Browser Account';document.querySelector('[data-email-verification]').requestSubmit()")
                for _ in range(100):
                    if js("location.pathname==='/profile' && !document.querySelector('[data-email-verification]') && document.body.textContent.includes('Edited Browser Account')"):break
                    time.sleep(.1)
                result["browser submits edit profile"]=js("!document.querySelector('[data-email-verification]') && document.querySelector('.profile-identity').textContent.includes('Edited Browser Account')")
                js("document.querySelector('[data-edit-profile]').click()")
                for _ in range(100):
                    if js("!!document.querySelector('[data-cancel-profile]')"):break
                    time.sleep(.1)
                result["browser edit value persisted"]=js("document.getElementById('profile_full_name').value==='Edited Browser Account'")
                js("document.querySelector('[data-cancel-profile]').click()")
                for _ in range(100):
                    if js("!document.querySelector('[data-cancel-profile]')"):break
                    time.sleep(.1)
                result["browser cancel returns to profile"]=js("location.pathname==='/profile'&&!document.querySelector('[data-cancel-profile]')")
            result["external_assets"]="Blocked HTTPS fonts/icons during browser checks; local layout and functionality tested."
        finally:
            if socket:
                try:socket.send(json.dumps(dict(id=99999,method="Browser.close")))
                except (OSError,websocket.WebSocketException):pass
                socket.close()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
            server.shutdown();thread.join(timeout=5)
    return result
