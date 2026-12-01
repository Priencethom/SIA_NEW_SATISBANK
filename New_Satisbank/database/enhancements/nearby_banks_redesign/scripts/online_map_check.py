"""One fixed viewport online check; no pan, zoom, GPS or public-tile sweeps."""
import sys,json,time,base64
from snapshot_nearby import APP,OUT
sys.path.insert(0,str(APP))
from app import app
from browser_driver import browser
if __name__=="__main__":
    client=app.test_client();client.get("/login")
    with client.session_transaction() as s:s["guest"]=True
    with browser(app,client,online=True) as (cmd,js,nav):
        cmd("Emulation.setDeviceMetricsOverride",width=1366,height=768,deviceScaleFactor=1,mobile=False)
        nav("/nearby-banks")
        for _ in range(100):
            if js("[...document.querySelectorAll('.leaflet-tile')].every(e=>e.complete&&e.naturalWidth===256)"):break
            time.sleep(.2)
        time.sleep(1)
        result=js("""({leaflet:L.version,tiles:[...document.querySelectorAll('.leaflet-tile')].map(e=>({source:e.src,loaded:e.complete&&e.naturalWidth===256})),
            tileGeometry:[...document.querySelectorAll('.leaflet-tile')].map(e=>{let r=e.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height,visibility:getComputedStyle(e).visibility}}),
            attribution:document.querySelector('.leaflet-control-attribution').innerText,branches:document.querySelectorAll('.nb-branch-marker').length,secureContext:isSecureContext})""")
        result["scope"]="One initial fixed viewport, read-only live guest page, live OSM geographic tiles; no GPS, pan, zoom or tile sweep. Rechecked same initial view with paint wait to inspect offscreen full-page capture."
        result["passed"]=int(bool(result["tiles"]) and all(t["loaded"] for t in result["tiles"]) and "OpenStreetMap" in result["attribution"] and result["branches"]==0)
        result["failed"]=1-result["passed"]
        (OUT/"validation/online_map.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
        size=cmd("Page.getLayoutMetrics")["cssContentSize"]
        shot=cmd("Page.captureScreenshot",format="png",captureBeyondViewport=True,clip=dict(x=0,y=0,width=size["width"],height=size["height"],scale=1))
        (OUT/"screenshots/live_online_empty.png").write_bytes(base64.b64decode(shot["data"]))
        js("window.scrollTo(0,document.querySelector(\".nb-map-card\").getBoundingClientRect().top+scrollY-15)")
        time.sleep(.3)
        viewport=cmd("Page.captureScreenshot",format="png")
        (OUT/"screenshots/live_online_map_viewport.png").write_bytes(base64.b64decode(viewport["data"]))
        print("Online OSM",result["passed"],"passed;",result["failed"],"failed; loaded",sum(t["loaded"] for t in result["tiles"]),"tiles")
        if result["failed"]:raise SystemExit(1)
