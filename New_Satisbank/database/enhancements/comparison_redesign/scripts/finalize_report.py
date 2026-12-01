"""Review artifact verification, actual suite summary, contrast and source inventory."""
import csv,json,shutil
from snapshot_comparison import snapshot,OUT,APP
suites=["functional_results","regression_cases","after_browser","populated_browser","catalog_validation","storage_proposal_results","deployment_results","local_smoke","integrity_after"]
summary={}
for name in suites:
    result=json.loads((OUT/f"validation/{name}.json").read_text())
    assert result["failed"]==0,name
    summary[name]={key:result.get(key) for key in ("passed","failed")}
(OUT/"validation/test_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
def luminance(color):
    values=[int(color[i:i+2],16)/255 for i in (1,3,5)]
    linear=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values]
    return sum(a*b for a,b in zip(linear,(.2126,.7152,.0722)))
pairs=[("button","#ffffff","#0052cc"),("heading","#0052cc","#ffffff"),
    ("body","#102442","#ffffff"),("muted","#556984","#f4f6fa"),
    ("best label","#102442","#e8f5e9"),("alternative label","#102442","#fff7e6"),
    ("less label","#102442","#fee2e2"),("neutral label","#102442","#f1f5f9")]
contrast=[]
for name,fg,bg in pairs:
    low,high=sorted([luminance(fg),luminance(bg)]);ratio=(high+.05)/(low+.05)
    contrast.append(dict(pair=name,foreground=fg,background=bg,ratio=round(ratio,3),minimum=4.5,passed=ratio>=4.5))
assert all(r["passed"] for r in contrast)
(OUT/"validation/color_contrast.json").write_text(json.dumps(contrast,indent=2),encoding="utf-8")
required=["COMPARISON_REDESIGN_REPORT.md","SERVICE_EXPLORER_MAPPING.md","SAVED_COMPARISON_STORAGE.md",
    "RECOMMENDATION_FLAG_LOGIC.md","DESIGN_SYSTEM.md","APPROVAL_PROPOSALS.md","approval_record.json","ROLLBACK.md",
    "migrations/001_saved_comparisons.proposed.sql","migrations/001_saved_comparisons.rollback.sql",
    "modified_file_inventory.csv","integrity_baseline.json","pre_deployment_integrity.json","validation/catalog_validation.json",
    "validation/header_sidebar_preservation.json"]
for phase in ("before","after"):
    for state in ("initial","two","three"):
        for width in (1920,1366,768,390,360):required.append(f"screenshots/{phase}/{state}_{width}.png")
for width in (1920,1366,768,390,360):required.append(f"screenshots/populated_fictional/three_{width}.png")
for state in ("best","alternative","less"):required.append(f"screenshots/populated_fictional/flag_{state}_1920.png")
required.extend(["screenshots/after/tooltip_360.png","screenshots/after/service_filter_360.png"])
assert all((OUT/path).is_file() for path in required)
with (OUT/"modified_file_inventory.csv").open(encoding="utf-8",newline="") as stream:
    for row in csv.DictReader(stream):
        source=APP/row["path"];target=OUT/"source_files"/row["path"]
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
        assert snapshot.sha(target)==row["after_sha256"]
inventory=[]
for path in sorted(OUT.rglob("*")):
    if path.is_file() and "__pycache__" not in path.parts and path.name!="deliverable_inventory.csv" and path.suffix!=".log":
        inventory.append(dict(path=path.relative_to(OUT).as_posix(),bytes=path.stat().st_size,sha256=snapshot.sha(path)))
with (OUT/"deliverable_inventory.csv").open("w",encoding="utf-8",newline="") as stream:
    writer=csv.DictWriter(stream,fieldnames=["path","bytes","sha256"]);writer.writeheader();writer.writerows(inventory)
print("All required deliverables verified;",len(inventory),"files inventoried; 8 application source copies and",len(contrast),"contrast checks verified.")
