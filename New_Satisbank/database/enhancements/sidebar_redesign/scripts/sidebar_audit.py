"""CSS-only task baseline and final read-only database/file verification."""
import sys,json,hashlib,shutil,csv
from pathlib import Path
OUT=Path(__file__).resolve().parents[1];APP=OUT.parents[2]
sys.path.insert(0,str(APP/"database/enhancements/registration_profile/scripts"))
import snapshot_rp as snapshot
snapshot.PHASE=OUT
CSS="static/css/components/_sidebar.css"
BASE=OUT/"integrity_baseline.json";BACKUP=OUT/"backup/_sidebar.css.original"
def capture():
    if BASE.exists() or BACKUP.exists():raise RuntimeError("Preserve existing baseline")
    BACKUP.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(APP/CSS,BACKUP)
    with snapshot.connection() as db:
        db.rollback();db.start_transaction(consistent_snapshot=True)
        baseline=dict(files=snapshot.files(),objects=snapshot.fingerprint(db),schema=snapshot.schema_hashes(db),css_sha256=snapshot.sha(APP/CSS))
    BASE.write_text(json.dumps(baseline,indent=2),encoding="utf-8")
    assert snapshot.sha(BACKUP)==baseline["css_sha256"]
    print("Original CSS backup and checksum verified; read-only database/file baseline captured.")
def verify():
    b=json.loads(BASE.read_text(encoding="utf-8"));now=snapshot.files();checks={}
    with snapshot.connection() as db:
        db.rollback();db.start_transaction(consistent_snapshot=True)
        objects=snapshot.fingerprint(db);schema=snapshot.schema_hashes(db)
    checks["all database record fingerprints unchanged"]=objects==b["objects"]
    checks["all database schemas unchanged"]=schema==b["schema"]
    checks["original CSS backup checksum"]=snapshot.sha(BACKUP)==b["css_sha256"]
    changed=sorted(k for k,v in b["files"].items() if now.get(k)!=v)
    checks["only existing sidebar CSS changed"]=changed==[CSS]
    new=sorted(k for k in now if k not in b["files"])
    checks["no files added outside authorized documentation directory"]=not new
    for k,v in b["files"].items():
        if k!=CSS:checks["preserved "+k]=now.get(k)==v
    raw=(APP/CSS).read_bytes();text=raw.decode("utf-8")
    checks["UTF8 without BOM"]=not raw.startswith(b"\xef\xbb\xbf") and "\ufeff" not in text and "\u00ef\u00bb\u00bf" not in text
    result=dict(passed=sum(checks.values()),failed=sum(not v for v in checks.values()),checks=checks,changed=changed,new_outside_documentation=new,objects=objects,schema=schema,counts={k:v["records"] for k,v in objects.items()},before_sha256=b["css_sha256"],after_sha256=snapshot.sha(APP/CSS))
    (OUT/"validation/integrity_after.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    with (OUT/"modified_file_inventory.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["path","before_sha256","after_sha256"]);w.writeheader();w.writerow(dict(path=CSS,before_sha256=b["css_sha256"],after_sha256=result["after_sha256"]))
    print("Sidebar integrity",result["passed"],"passed;",result["failed"],"failed")
    if result["failed"]:raise AssertionError([k for k,v in checks.items() if not v])
if __name__=="__main__":capture() if sys.argv[1]=="before" else verify()
