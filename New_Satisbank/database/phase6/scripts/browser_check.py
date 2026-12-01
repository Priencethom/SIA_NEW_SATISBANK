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
from werkzeug.serving import make_server


def check_modules(app,client,nearby=False):
    server=make_server("127.0.0.1",0,app)
    thread=Thread(target=server.serve_forever,daemon=True)
    thread.start()
    origin="http://127.0.0.1:"+str(server.server_port)
    browser=Path(os.environ["ProgramFiles(x86)"])/"Microsoft/Edge/Application/msedge.exe"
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
                if nearby:
                    navigate("/nearby-banks?bank=SB-003")
                    js("Object.defineProperty(navigator,'geolocation',{value:{getCurrentPosition:(yes,no)=>no({code:1})},configurable:true});document.getElementById('locate-me').click()")
                    result["Permission denial fallback"]=js("document.getElementById('location-status').textContent.includes('unavailable')")
                    result["Coordinate plot"]=js("!!document.querySelector('#branch-map svg circle')")
                else:
                    for width,height in [(1366,768),(390,844)]:
                        command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
                        for path in ["/dashboard","/comparison","/analytics","/bank-profile?bank=SB-001","/nearby-banks","/save-banks","/profile","/how-it-works","/recommendations"]:
                            navigate(path)
                            result[str(width)+" "+path]=js("""document.documentElement.scrollWidth<=innerWidth+1 &&
                                document.querySelector('.module-content').getBoundingClientRect().width<=innerWidth+1 &&
                                [...document.querySelectorAll('.module-card')].every(e=>e.getBoundingClientRect().width>100)""")
                        navigate("/comparison")
                        js("const search=document.querySelector('[data-filter-banks]');search.value='ASENSO';search.dispatchEvent(new Event('input'))")
                        result[str(width)+" bank search"]=js("document.querySelector('[data-bank-name]').hidden===false && [...document.querySelectorAll('[data-bank-name]')].some(e=>e.hidden)")
                        navigate("/analytics?classification=synthetic")
                        result[str(width)+" synthetic labels"]=js("document.querySelector('.demo').textContent.includes('SYNTHETIC DATA — DEMONSTRATION ONLY')")
                        result[str(width)+" private coordinates"]=js("!localStorage.getItem('latitude') && !sessionStorage.getItem('latitude')")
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

