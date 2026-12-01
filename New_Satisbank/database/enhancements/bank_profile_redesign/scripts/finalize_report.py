"""Finalize audit, palette checks, source copies and deliverable inventory."""
from collections import Counter
import csv,hashlib,json,shutil
from snapshot_bank_profile import snapshot,OUT,APP
from bank_profile_data import directory
from dashboard_data import logo_catalog
def luminance(color):
    values=[int(color[i:i+2],16)/255 for i in (1,3,5)]
    linear=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values]
    return sum(a*b for a,b in zip(linear,(.2126,.7152,.0722)))
contrast=[]
for name,fg,bg,minimum in [
    ("primary button","#ffffff","#0052cc",4.5),("heading on white","#0052cc","#ffffff",4.5),
    ("primary text","#102442","#ffffff",4.5),("muted on white","#556984","#ffffff",4.5),
    ("muted on canvas","#556984","#f4f6fa",4.5),("focus outline","#0052cc","#ffffff",3)]:
    low,high=sorted([luminance(fg),luminance(bg)]);ratio=(high+.05)/(low+.05)
    contrast.append(dict(pair=name,foreground=fg,background=bg,ratio=round(ratio,3),minimum=minimum,passed=ratio>=minimum))
assert all(r["passed"] for r in contrast)
(OUT/"validation/color_contrast.json").write_text(json.dumps(contrast,indent=2),encoding="utf-8")
with snapshot.connection() as db:entries=directory(db)
logos=logo_catalog()
coverage=json.loads((OUT/"directory_coverage.json").read_text())
coverage.update(available_logos=sum(r["bank_id"] in logos for r in entries),
    neutral_logo_fallbacks=sum(r["bank_id"] not in logos for r in entries),
    classifications=dict(Counter(r["classification"] for r in entries)))
(OUT/"directory_coverage.json").write_text(json.dumps(coverage,indent=2),encoding="utf-8")
mapping=dict(original_entries=43,displayed=len(entries),resolved=sum(r["resolved"] for r in entries),
    unresolved=sum(not r["resolved"] for r in entries),unique_canonical_ids=len({r["bank_id"] for r in entries}),
    source="Existing bank-master stage_id plus exact bank_id; only RESOLVED aliases; no inferred cross-bank association.",
    checks=dict(all_original_entries_accounted=coverage["resolved"]==43,
        no_duplicate_identities=len({r["bank_id"] for r in entries})==43,
        cleaned_dataset_match=coverage["all_cleaned_match"],phase9a_identity_match=coverage["all_phase9a_present"]))
assert all(mapping["checks"].values())
(OUT/"validation/canonical_identity_mapping.json").write_text(json.dumps(mapping,indent=2),encoding="utf-8")
required=["BANK_PROFILE_REDESIGN_REPORT.md","DESIGN_SYSTEM.md","INTEGRATION_AND_LAYOUT.md","ROLLBACK.md",
    "modified_file_inventory.csv","directory_coverage.json","original_inventory_reconciliation.csv",
    "validation/canonical_identity_mapping.json","validation/functional_results.json","validation/after_browser.json",
    "validation/populated_browser.json","validation/regression_cases.json","validation/header_sidebar_preservation.json",
    "validation/integrity_after.json","validation/local_smoke.json","BOOTSTRAP_LICENSE.txt","bootstrap_source.json"]
for phase in ("before","after"):
    for state in ("initial","selected"):
        for width in (1920,1366,768,390,360):required.append(f"screenshots/{phase}/{state}_{width}.png")
for width in (1920,1366,768,390,360):required.append(f"screenshots/populated_fictional/selected_{width}.png")
assert all((OUT/path).is_file() for path in required)
for name in ("functional_results","after_browser","populated_browser","regression_cases","integrity_after","local_smoke"):
    assert json.loads((OUT/f"validation/{name}.json").read_text())["failed"]==0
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
print("All required artifacts present;",len(inventory),"files inventoried;",len(contrast),"contrast checks passed; seven source copies verified.")
