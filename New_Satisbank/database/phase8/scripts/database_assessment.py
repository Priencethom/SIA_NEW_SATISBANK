"""Read-only structural and relationship checks; report counts without personal records."""
from collections import defaultdict
import json
from snapshot import connection,quote,PHASE,write_json

def assess():
    with connection() as c,c.cursor() as q:
        q.execute("SET TRANSACTION READ ONLY")
        q.execute("START TRANSACTION WITH CONSISTENT SNAPSHOT")
        q.execute("SELECT VERSION()")
        version=q.fetchone()[0]
        q.execute("SELECT TABLE_TYPE,COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE() GROUP BY TABLE_TYPE")
        inventory=dict(q.fetchall())
        q.execute("""SELECT table_name,constraint_name,referenced_table_name,column_name,referenced_column_name
            FROM information_schema.key_column_usage WHERE table_schema=DATABASE() AND referenced_table_name IS NOT NULL
            ORDER BY table_name,constraint_name,ordinal_position""")
        groups=defaultdict(list)
        for child,name,parent,col,ref in q.fetchall():
            groups[child,name,parent].append((col,ref))
        relationships=[]
        for (child,name,parent),columns in groups.items():
            joins=" AND ".join("c."+quote(col)+"=p."+quote(ref) for col,ref in columns)
            present=" AND ".join("c."+quote(col)+" IS NOT NULL" for col,_ in columns)
            q.execute("SELECT COUNT(*) FROM "+quote(child)+" c LEFT JOIN "+quote(parent)+" p ON "+joins+
                      " WHERE "+present+" AND p."+quote(columns[0][1])+" IS NULL")
            relationships.append(dict(table=child,constraint=name,parent=parent,orphan_rows=q.fetchone()[0]))
        q.execute("SELECT constraint_type,COUNT(*) FROM information_schema.table_constraints WHERE table_schema=DATABASE() GROUP BY constraint_type")
        constraints=dict(q.fetchall())
        c.rollback()
    report=dict(version=version,inventory=inventory,constraints=constraints,relationships=relationships,
                checks=dict(table_inventory=inventory.get("BASE TABLE")==36,view_inventory=inventory.get("VIEW")==6,
                            all_foreign_keys_have_zero_orphans=all(r["orphan_rows"]==0 for r in relationships)))
    write_json(PHASE/"validation/database_integrity.json",report)
    if not all(report["checks"].values()):
        raise RuntimeError("Read-only database relationship check failed")

if __name__=="__main__":
    assess()

