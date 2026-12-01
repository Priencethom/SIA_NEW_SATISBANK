"""Read-only rendered-document and fresh-browser checks before/after encoding fix."""
import base64,json,re,sys,time
from datetime import datetime
from pathlib import Path
from flask import render_template,session
from bs4 import BeautifulSoup
APP=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(APP))
from app import app,get_db_connection
sys.path.insert(0,str(APP/"database/enhancements/dashboard_redesign/scripts"))
from browser_dashboard import browser
from onboarding import load_catalog,normalize,ACCESS,LABELS,RATINGS,SCALE

ROUTES=["/dashboard","/comparison","/analytics","/recommendations","/bank-profile","/nearby-banks","/how-it-works","/help-support",
    "/login","/register","/forgot-password","/privacy-policy","/terms-and-conditions"]

def contexts():
    with get_db_connection() as conn:catalog=load_catalog(conn)
    account=dict(id=0,full_name="Fictional Encoding Reviewer",address=None,email="encoding@example.invalid",created_at=datetime(2026,1,1))
    return [
        ("saved-banks","6-general/saveBanks.html",dict(saved=[],banks=[],categories=[])),
        ("profile","6-general/profile.html",dict(account=account,preferences=dict(updated_at=None,display=dict(client_type="Prospective",current_banks=[]),answers=dict(client_type="prospective"),legacy=dict(current_banks=[])),editing=False,changing_password=False,profile_errors={},profile_values=account)),
        ("survey","auth/survey.html",dict(catalog=catalog,answers=normalize({},catalog),errors=[],status=200,confirm=False,labels=LABELS,ratings=RATINGS,scale=SCALE,accessibility=ACCESS,summary={})),
        ("system-error","system_error.html",{}),
    ]

def inspect(html):
    soup=BeautifulSoup(html,"html.parser")
    index=html.lower().find("<!doctype html>")
    outside=[tag.name for tag in soup.find_all(["meta","title","link"]) if not tag.find_parent("head")
        and not (tag.name=="title" and tag.find_parent("svg"))]
    return dict(no_bom_or_mojibake="\ufeff" not in html and "\u00ef\u00bb\u00bf" not in html,
        doctype_first=index>=0 and not html[:index].strip(),
        single_structure=all(len(soup.find_all(tag))==1 for tag in ("html","head","body")),
        head_before_body=0<=html.lower().find("<head")<html.lower().find("</head>")<html.lower().find("<body"),
        metadata_title_styles_in_head=not outside,
        utf8_metadata=bool(soup.select("head meta[charset]")) and soup.select_one("head meta[charset]")["charset"].lower()=="utf-8")

def run(phase):
    app.testing=True;client=app.test_client()
    with client.session_transaction() as state:state["guest"]=True
    documents={}
    for path in ROUTES:
        response=client.get(path)
        documents[path]=dict(status=response.status_code,checks=inspect(response.get_data(as_text=True)),prefix_hex=response.data[:24].hex(" "))
        assert response.status_code==200,path
    for name,template,context in contexts():
        with app.test_request_context("/"+name):
            session["guest"]=True
            html=render_template(template,page_title="Encoding Review",page_description="Fictional rendering fixture",
                username="Fictional Encoding Reviewer",**context)
        documents["render:"+name]=dict(template=template,checks=inspect(html),prefix_hex=html.encode()[:24].hex(" "),
            policy="Fictional context in memory only; no live account, preference or bookmark write.")
    checks={};browser_results={}
    with browser(app,client) as (command,js,nav):
        for width,height in [(1366,768),(390,844)]:
            command("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=1,mobile=width<600)
            for path in ROUTES[:8]:
                nav(path);time.sleep(.15)
                state=js("""(()=>{let bodyText=[...document.body.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('');
                    return {standards:document.compatMode==='CSS1Compat',
                        doctype:document.doctype?.name==='html',
                        structure:document.documentElement.children.length===2&&document.documentElement.children[0]===document.head&&document.documentElement.children[1]===document.body,
                        noMarker:!document.documentElement.textContent.includes('\\uFEFF')&&!document.documentElement.textContent.includes('\\u00ef\\u00bb\\u00bf'),
                        noStrayBodyText:!bodyText.trim(),header:!!document.querySelector('.top-header'),sidebar:!!document.querySelector('.sidebar'),
                        shell:['.top-header','.sidebar'].map(s=>{let e=document.querySelector(s),c=getComputedStyle(e);return {selector:s,html:e.outerHTML,font:c.fontFamily,background:c.backgroundColor,color:c.color}})};})()""")
                key=f"{width} {path}";browser_results[key]=state
                for name in ("standards","doctype","structure","noMarker","noStrayBodyText","header","sidebar"):
                    checks[key+" "+name]=state[name]
                if path=="/dashboard":
                    image=command("Page.captureScreenshot",format="png")
                    destination=OUT/"screenshots"/phase;destination.mkdir(parents=True,exist_ok=True)
                    (destination/f"dashboard_{width}.png").write_bytes(base64.b64decode(image["data"]))
    for path,row in documents.items():
        for name,value in row["checks"].items():checks[path+" "+name]=value
    if phase=="after":
        old=json.loads((OUT/"before.json").read_text())["browser"]
        for key,value in browser_results.items():
            checks[key+" shared shell DOM and styles unchanged"]=value["shell"]==old[key]["shell"]
    result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,
        documents=documents,browser=browser_results,policy="GET-only requests and in-memory fictional template contexts. No database or dataset writes.")
    (OUT/f"{phase}.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(phase,"render/browser checks",result["passed"],"passed;",result["failed"],"failed",flush=True)
    if phase=="after" and result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
if __name__=="__main__":run(sys.argv[1])
