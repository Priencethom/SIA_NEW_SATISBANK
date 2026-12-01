"""Read-only current baseline and targeted source backup; refuses overwrite."""
import hashlib,json,sys
from pathlib import Path
APP=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(APP/"database/phase4/scripts"))
from environment import connection,fingerprint,schema_hashes

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def files():
    return {p.relative_to(APP).as_posix():sha(p) for p in APP.rglob("*")
        if p.is_file() and OUT not in p.parents and not set(p.parts)&{"__pycache__",".git",".local-backups"}}

def capture():
    destination=OUT/"baseline.json"
    if destination.exists():raise RuntimeError("Do not overwrite encoding baseline")
    paths=[];archival=[]
    for path in sorted((APP/"templates").rglob("*.html")):
        raw=path.read_bytes();text=raw.decode("utf-8");markers=[]
        for token,name in [("\ufeff","U+FEFF"),("\u00ef\u00bb\u00bf","literal mojibake")]:
            start=0
            while (pos:=text.find(token,start))>=0:
                markers.append(dict(kind=name,line=text.count("\n",0,pos)+1,column=pos-text.rfind("\n",0,pos),
                    byte_offset=len(text[:pos].encode("utf-8")),bytes_hex=token.encode("utf-8").hex(" ").upper()))
                start=pos+len(token)
        if markers:
            relative=path.relative_to(APP)
            backup=APP/".local-backups/template_encoding_fix"/relative
            if backup.exists():raise RuntimeError("Refuse backup overwrite")
            backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(raw)
            paths.append(dict(path=relative.as_posix(),before_sha256=sha(path),before_bytes=len(raw),markers=markers))
    for directory in APP.rglob("templates"):
        if directory.is_dir() and directory!=APP/"templates":
            html=list(directory.rglob("*.html"))
            archival.append(dict(path=directory.relative_to(APP).as_posix(),html_count=len(html),
                affected=sum(any(t in p.read_text(encoding="utf-8") for t in ("\ufeff","\u00ef\u00bb\u00bf")) for p in html)))
    with connection() as conn:
        conn.start_transaction(consistent_snapshot=True)
        db=fingerprint(conn);schema=schema_hashes(conn)
    result=dict(affected=paths,archival_templates=archival,files=files(),database=db,schema=schema,
        live_template_count=len(list((APP/"templates").rglob("*.html"))))
    destination.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print("Encoding baseline captured;",len(paths),"affected live templates; originals backed up without modification.")
if __name__=="__main__":capture()
