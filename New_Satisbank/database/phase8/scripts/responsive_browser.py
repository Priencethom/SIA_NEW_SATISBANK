"""Headless Edge checks at desktop and phone sizes using the isolated app session."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
import time
from urllib.request import urlopen
import websocket
from werkzeug.serving import make_server,WSGIRequestHandler

class QuietHandler(WSGIRequestHandler):
    def log_request(self,*args,**kwargs): pass


def check_pages(app,client,scored=False,browser_path=None,dialog_only=False):
    server=make_server("127.0.0.1",0,app,request_handler=QuietHandler)
    thread=Thread(target=server.serve_forever,daemon=True)
    thread.start()
    origin="http://127.0.0.1:"+str(server.server_port)
    browser=Path(browser_path) if browser_path else Path(os.environ["ProgramFiles(x86)"])/"Microsoft/Edge/Application/msedge.exe"
    result={}
    try:
        with TemporaryDirectory(ignore_cleanup_errors=True) as temp:
            proc=subprocess.Popen([str(browser),"--headless","--no-sandbox","--disable-features=RendererCodeIntegrity",
                "--disable-gpu","--disable-extensions","--no-first-run","--disable-background-networking",
                "--remote-debugging-port=0","--user-data-dir="+temp,"about:blank"],
                stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            socket=None
            try:
                portfile=Path(temp)/"DevToolsActivePort"
                for _ in range(100):
                    if portfile.exists() and portfile.stat().st_size:
                        break
                    time.sleep(.1)
                port=portfile.read_text().splitlines()[0]
                with urlopen("http://127.0.0.1:"+port+"/json/list") as stream:
                    tab=next(t for t in json.load(stream) if t["type"]=="page")
                socket=websocket.create_connection(tab["webSocketDebuggerUrl"],suppress_origin=True,timeout=15)
                serial=0
                def command(method,**params):
                    nonlocal serial
                    serial+=1
                    socket.send(json.dumps(dict(id=serial,method=method,params=params)))
                    while True:
                        r=json.loads(socket.recv())
                        if r.get("id")==serial:
                            if "error" in r:
                                raise RuntimeError(r["error"])
                            return r["result"]
                def js(script):
                    r=command("Runtime.evaluate",expression=script,returnByValue=True)
                    if "exceptionDetails" in r:
                        raise RuntimeError(r["exceptionDetails"])
                    return r["result"].get("value")
                command("Network.enable")
                command("Network.setBlockedURLs",urls=["https://*"])
                command("Network.setCookie",url=origin,name="session",value=client.get_cookie("session").value)
                def navigate(path):
                    command("Page.navigate",url=origin+path)
                    for _ in range(100):
                        if js("document.readyState==='complete' && !!document.querySelector('.module-content')"):
                            break
                        time.sleep(.1)
                for width,height in [(1920,1080),(1366,768),(768,1024),(390,844),(360,800)]:
                    command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
                    for path in (["/dashboard"] if dialog_only else ["/dashboard","/recommendations"] if scored else ["/dashboard","/comparison","/analytics","/bank-profile?bank=SB-001","/nearby-banks","/save-banks","/profile","/how-it-works","/recommendations"]):
                        navigate(path)
                        result[str(width)+" "+path]=js("""document.documentElement.scrollWidth<=innerWidth+1 &&
                            document.querySelector('.module-content').getBoundingClientRect().width<=innerWidth+1 &&
                            [...document.querySelectorAll('.module-card')].every(e=>e.getBoundingClientRect().width>100)""")
                    navigate("/dashboard")
                    result[str(width)+" keyboard focus"]=js("document.querySelector('.module-button').focus();document.activeElement.classList.contains('module-button')")
                    result[str(width)+" navigation"]=js("!!document.querySelector('.sidebar a') && document.querySelector('.sidebar').getBoundingClientRect().width<=innerWidth")
                    if dialog_only:
                        result[str(width)+" notification dialog"]=js("document.getElementById('notificationButton').click();document.getElementById('notificationButton').getAttribute('aria-expanded')==='true'")
                        result[str(width)+" Escape closes dialog"]=js("document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}));document.getElementById('notificationButton').getAttribute('aria-expanded')==='false' && document.activeElement.id==='notificationButton'")
                        continue
                    if scored:
                        result[str(width)+" scored cards"]=js("!!document.querySelector('.recommendation-card') && document.querySelector('.recommendation-card').textContent.includes('100.00%')")
                        continue
                    navigate("/comparison")
                    js("const search=document.querySelector('[data-filter-banks]');search.value='ASENSO';search.dispatchEvent(new Event('input'))")
                    result[str(width)+" bank search"]=js("document.querySelector('[data-bank-name]').hidden===false && [...document.querySelectorAll('[data-bank-name]')].some(e=>e.hidden)")
                    navigate("/analytics?classification=synthetic")
                    result[str(width)+" synthetic labels"]=js("document.querySelector('.demo').textContent.includes('SYNTHETIC DATA — DEMONSTRATION ONLY')")
                    navigate("/recommendations")
                    result[str(width)+" evidence empty state"]=js("document.querySelector('[data-readiness]').dataset.readiness==='no_eligible_banks'")
                    result[str(width)+" no fabricated scores"]=js("!document.querySelector('.recommendation-card')")
                if not all(result.values()):
                    raise AssertionError(result)
            finally:
                if socket:
                    try:
                        socket.send(json.dumps(dict(id=9999,method="Browser.close")))
                    except (OSError,websocket.WebSocketException):
                        pass
                    socket.close()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.terminate()
                    proc.wait(timeout=5)
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    return result

