from snapshot_nearby import snapshot
from module_data import rows
with snapshot.connection() as c:
    for table in ("sb_operational_branches","sb_operational_banks","sb_source_evidence"):
        print(table,rows(c,"SHOW CREATE TABLE "+table)[0]["Create Table"])
