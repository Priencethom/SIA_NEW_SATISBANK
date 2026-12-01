"""Transient probe of actual native key events; no data changes."""
import sys,json
from snapshot_help import APP
sys.path.insert(0,str(APP))
from app import app
from browser_driver import browser
from icon_fixture import cached_icons
c=app.test_client();c.get("/login")
with c.session_transaction() as s:s["guest"]=True
with cached_icons(app),browser(app,c) as (cmd,js,nav):
    cmd("Page.enable");cmd("Page.bringToFront");cmd("Emulation.setFocusEmulationEnabled",enabled=True)
    nav("/help-support")
    js("window.probe=[];['keydown','keyup','click'].forEach(t=>document.addEventListener(t,e=>window.probe.push([t,e.key,e.target.id,document.activeElement.id])));document.querySelector('#hc-question-threshold').focus()")
    print("before",js("[document.activeElement.id,document.querySelector('#hc-question-threshold').getAttribute('aria-expanded')]"))
    for name,code,num in (("Enter","Enter",13),(" ","Space",32)):
        for t in ("keyDown","keyUp"):cmd("Input.dispatchKeyEvent",type=t,key=name,code=code,windowsVirtualKeyCode=num,**({"text":"\r","unmodifiedText":"\r"} if name=="Enter" and t=="keyDown" else {}))
        print(name,js("[document.querySelector('#hc-question-threshold').getAttribute('aria-expanded'),window.probe]"))
