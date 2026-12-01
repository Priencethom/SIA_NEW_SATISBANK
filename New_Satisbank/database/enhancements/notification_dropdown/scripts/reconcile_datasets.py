"""Read-only reconciliation of the user's explicitly confirmed concurrent dataset reorganization."""
import json
from snapshot_notifications import snapshot,APP,OUT
base=json.loads(snapshot.BASE.read_text(encoding="utf-8"))
original={k:v for k,v in base["files"].items() if k.startswith("datasets/")}
roots=[APP/"datasets",APP/"datasets/datasets",APP/"1-datasets/datasets",APP/"datasets_Updated"]
records=[]
for key,digest in original.items():
    suffix=key[len("datasets/"):]
    matches=[(root/suffix).relative_to(APP).as_posix() for root in roots if (root/suffix).is_file() and snapshot.sha(root/suffix)==digest]
    records.append(dict(original=key,sha256=digest,matches=matches))
r=dict(confirmed_by_user=True,confirmation="Yes, I reorganized the datasets",original_dataset_files=len(records),matched_files=sum(bool(x["matches"]) for x in records),unmatched=[x["original"] for x in records if not x["matches"]],
archive_exception="Original datasets.zip removed during user-confirmed reorganization; archive bytes cannot be checked at old path. Original dataset contents verified individually.",records=records)
(OUT/"validation/dataset_reorganization.json").write_text(json.dumps(r,indent=2),encoding="utf-8")
print("Confirmed reorganized dataset contents",r["matched_files"],"of",r["original_dataset_files"],"match")
if r["unmatched"]:raise RuntimeError("Dataset contents require reconciliation")
