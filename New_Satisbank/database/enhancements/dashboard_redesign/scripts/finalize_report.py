"""Validate deliverables, calculate palette contrast and inventory review artifacts."""
import csv,hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]

def luminance(value):
    channels=[int(value[i:i+2],16)/255 for i in (1,3,5)]
    linear=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in channels]
    return sum(a*b for a,b in zip(linear,(.2126,.7152,.0722)))
pairs=[("primary button","#ffffff","#075cff",4.5),("heading on card","#102442","#f0f4fa",4.5),
       ("muted on card","#556984","#f0f4fa",4.5),("muted on background","#556984","#e9eef6",4.5),
       ("secondary link on card","#073283","#f0f4fa",4.5),("focus against card","#075cff","#f0f4fa",3)]
contrast=[]
for label,fg,bg,minimum in pairs:
    a,b=sorted([luminance(fg),luminance(bg)])
    ratio=(b+.05)/(a+.05)
    contrast.append(dict(pair=label,foreground=fg,background=bg,ratio=round(ratio,3),minimum=minimum,passed=ratio>=minimum))
(OUT/"validation/color_contrast.json").write_text(json.dumps(contrast,indent=2),encoding="utf-8")
assert all(r["passed"] for r in contrast)
required=["DASHBOARD_REDESIGN_REPORT.md","DASHBOARD_LAYOUT.md","DESIGN_SYSTEM.md","ROLLBACK.md",
    "modified_file_inventory.csv","integrity_baseline.json","validation/functional_results.json",
    "validation/after_browser.json","validation/populated_browser.json","validation/regression_cases.json",
    "validation/header_sidebar_preservation.json","validation/integrity_after.json","validation/local_smoke.json"]
for phase in ("before","after","populated_fictional"):
    for width in (1920,1366,768,390,360):required.append(f"screenshots/{phase}/dashboard_{width}.png")
assert all((OUT/path).is_file() for path in required)
for path in ("functional_results","after_browser","populated_browser","regression_cases","integrity_after"):
    assert json.loads((OUT/f"validation/{path}.json").read_text())["failed"]==0
assert json.loads((OUT/"validation/local_smoke.json").read_text())["guest_dashboard_current"]
inventory=[]
for path in sorted(OUT.rglob("*")):
    if path.is_file() and "__pycache__" not in path.parts and path.name!="deliverable_inventory.csv" and path.suffix!=".log":
        inventory.append(dict(path=path.relative_to(OUT).as_posix(),bytes=path.stat().st_size,
                              sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
with (OUT/"deliverable_inventory.csv").open("w",encoding="utf-8",newline="") as stream:
    writer=csv.DictWriter(stream,fieldnames=["path","bytes","sha256"]);writer.writeheader();writer.writerows(inventory)
print("All required deliverables present;",len(inventory),"artifacts inventoried; color contrast pairs",len(contrast),"pass.")
