import sys,json,time
from snapshot_nearby import snapshot,APP
sys.path.insert(0,str(APP))
from app import app,DB_CONFIG
from browser_driver import browser
from nearby_fixtures import tiles
with snapshot.isolated() as name:
    DB_CONFIG["database"]=name;client=app.test_client();client.get("/login")
    with client.session_transaction() as s:s["guest"]=True
    with tiles(app),browser(app,client) as (cmd,js,nav):
        cmd("Emulation.setDeviceMetricsOverride",width=1366,height=768,deviceScaleFactor=1,mobile=False)
        nav("/nearby-banks");time.sleep(.5)
        print(json.dumps(js("['#nb-map','.leaflet-map-pane','.leaflet-tile-pane','.leaflet-tile-container',...Array.from({length:4},(_,i)=>'.leaflet-tile:nth-child('+(i+1)+')')].map(s=>{let e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return {s,x:r.x,y:r.y,w:r.width,h:r.height,transform:c.transform,style:e.getAttribute('style')}})"),indent=2))
