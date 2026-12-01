"""Fresh-profile Edge capture and interaction checks for the isolated Dashboard."""
import base64, json, os, subprocess, time
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.request import urlopen
import websocket
from werkzeug.serving import make_server, WSGIRequestHandler

class Quiet(WSGIRequestHandler):
    def log_request(self, *args, **kwargs): pass

@contextmanager
def browser(app, client):
    server = make_server("127.0.0.1", 0, app, request_handler=Quiet)
    thread = Thread(target=server.serve_forever, daemon=True); thread.start()
    origin = "http://127.0.0.1:" + str(server.server_port)
    with TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        exe = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft/Edge/Application/msedge.exe"
        proc = subprocess.Popen([str(exe), "--headless", "--no-sandbox", "--disable-features=RendererCodeIntegrity",
            "--disable-gpu", "--disable-extensions", "--no-first-run", "--disable-background-networking",
            "--remote-debugging-port=0", "--user-data-dir=" + temp, "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        sock = None
        try:
            portfile = Path(temp) / "DevToolsActivePort"
            for _ in range(120):
                if portfile.exists() and portfile.stat().st_size: break
                time.sleep(.1)
            port = portfile.read_text().splitlines()[0]
            with urlopen("http://127.0.0.1:" + port + "/json/list") as r:
                tab = next(t for t in json.load(r) if t["type"] == "page")
            sock = websocket.create_connection(tab["webSocketDebuggerUrl"], suppress_origin=True, timeout=15)
            serial = 0
            def command(method, **params):
                nonlocal serial
                serial += 1; sock.send(json.dumps(dict(id=serial, method=method, params=params)))
                while True:
                    response = json.loads(sock.recv())
                    if response.get("id") == serial:
                        if "error" in response: raise RuntimeError(response["error"])
                        return response["result"]
            def js(code):
                r = command("Runtime.evaluate", expression=code, returnByValue=True)
                if "exceptionDetails" in r: raise RuntimeError(r["exceptionDetails"])
                return r["result"].get("value")
            command("Network.enable")
            command("Network.setBlockedURLs", urls=["https://*"])
            command("Network.setCookie", url=origin, name="session", value=client.get_cookie("session").value)
            def nav(path):
                command("Page.navigate", url=origin+path)
                for _ in range(150):
                    if js("document.readyState==='complete' && location.pathname===" + json.dumps(path.split("?")[0])): break
                    time.sleep(.1)
                js("window.scrollTo(0,0)")
            yield command, js, nav
        finally:
            if sock:
                try: sock.send(json.dumps(dict(id=999999,method="Browser.close")))
                except (OSError,websocket.WebSocketException): pass
                sock.close()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill(); proc.wait()
            server.shutdown(); thread.join(timeout=5)

VIEWPORTS = [(1920,1080),(1366,768),(768,1024),(390,844),(360,800)]

def capture(app, client, out, phase):
    out = Path(out); out.mkdir(parents=True,exist_ok=True)
    result = {}; chrome = {}
    with browser(app, client) as (command, js, nav):
        for width,height in VIEWPORTS:
            key = str(width)
            command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
            nav("/dashboard")
            chrome[key] = js("""(()=>{let selectors=['.top-header','.sidebar'];return selectors.map(s=>{
                let e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);
                return {selector:s,html:e.outerHTML,width:r.width,height:r.height,x:r.x,y:r.y,
                background:c.backgroundColor,font:c.fontFamily,color:c.color};})})()""")
            size=command("Page.getLayoutMetrics")["cssContentSize"]
            shot=command("Page.captureScreenshot",format="png",captureBeyondViewport=True,
                clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
            (out/f"dashboard_{width}.png").write_bytes(base64.b64decode(shot["data"]))
            result[key+" no horizontal overflow"]=js("document.documentElement.scrollWidth<=innerWidth+1")
            if not result[key+" no horizontal overflow"]:
                result[key+" overflow diagnostics"]=js("[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1 && !e.closest('.dash-table-scroll')).slice(0,15).map(e=>({tag:e.tagName,cls:e.className,right:e.getBoundingClientRect().right,scroll:e.scrollWidth,width:e.clientWidth}))")
            result[key+" notification opens"]=js("document.getElementById('notificationButton').click();document.getElementById('notificationButton').getAttribute('aria-expanded')==='true'")
            command("Input.dispatchKeyEvent",type="keyDown",key="Escape",code="Escape",windowsVirtualKeyCode=27)
            result[key+" notification keyboard closes"]=js("document.getElementById('notificationButton').getAttribute('aria-expanded')==='false'")
            result[key+" sidebar toggle"]=js("(()=>{let b=document.querySelector('.dropdown-toggle'),v=b.getAttribute('aria-expanded');b.click();let ok=b.getAttribute('aria-expanded')!==v;b.click();return ok})()")
            if phase != "before":
                result[key+" five rating cards"]=js("document.querySelectorAll('[data-rating]').length===5")
                result[key+" keyboard focus"]=js("document.querySelector('#bank-1').focus();document.activeElement.id==='bank-1'")
                result[key+" five columns where space permits"]=js("innerWidth<1300 || new Set([...document.querySelectorAll('[data-rating]')].map(e=>e.getBoundingClientRect().top)).size===1")
                result[key+" comparison initially disabled"]=js("document.querySelector('[data-compare-button]').disabled")
                result[key+" two distinct banks enabled"]=js("(()=>{let a=document.querySelector('#bank-1'),b=document.querySelector('#bank-2');a.value=a.options[1].value;a.dispatchEvent(new Event('change'));b.value=b.options[2].value;b.dispatchEvent(new Event('change'));return !document.querySelector('[data-compare-button]').disabled})()")
                result[key+" duplicate option disabled"]=js("document.querySelector('#bank-2').options[1].disabled")
                result[key+" three distinct banks enabled"]=js("(()=>{let c=document.querySelector('#bank-3');c.value=c.options[3].value;c.dispatchEvent(new Event('change'));return !document.querySelector('[data-compare-button]').disabled})()")
        if phase != "before":
            js("document.querySelector('[data-quick-comparison]').requestSubmit()")
            for _ in range(100):
                if js("location.pathname==='/comparison'"):break
                time.sleep(.1)
            result["three bank comparison redirect"]=js("location.pathname==='/comparison'&&new URLSearchParams(location.search).getAll('bank').length===3")
            nav("/dashboard")
            js("let a=document.querySelector('#bank-1'),b=document.querySelector('#bank-2');a.value=a.options[1].value;a.dispatchEvent(new Event('change'));b.value=b.options[2].value;b.dispatchEvent(new Event('change'));document.querySelector('[data-quick-comparison]').requestSubmit()")
            for _ in range(100):
                if js("location.pathname==='/comparison'"):break
                time.sleep(.1)
            result["two bank comparison redirect"]=js("location.pathname==='/comparison'&&new URLSearchParams(location.search).getAll('bank').length===2")
    return dict(checks=result,passed=sum(v is True for v in result.values()),failed=sum(v is False for v in result.values()),
        chrome=chrome, external_assets="External HTTPS fonts/icons blocked for reproducible offline checks; no personal browser data.")
