import json
from snapshot_bookmarks import snapshot,OUT
from module_data import rows
with snapshot.connection() as c:
    info={name:rows(c,"SHOW CREATE TABLE "+name)[0]["Create Table"] for name in ("sb_saved_banks","sb_saved_comparisons")}
(OUT/"schema_inspection.json").write_text(json.dumps(info,indent=2),encoding="utf-8")
print(json.dumps(info,indent=2))
