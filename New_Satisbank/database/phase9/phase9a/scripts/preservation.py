"""Compare original account/preference rows in memory; export aggregate booleans only."""
from snapshot import unpack,literal,quote
def preservation(db):
    backup=unpack();result={}
    for table in ["users","user_preferences"]:
        original=[]
        for stmt in backup["sql"]:
            if stmt.startswith("INSERT INTO "+quote(table)+" "):
                original.extend(stmt.split(" VALUES ",1)[1][1:-1].split("),("))
        with db.cursor() as cur:
            cur.execute("SELECT * FROM "+quote(table))
            current={",".join(literal(v) for v in row) for row in cur.fetchall()}
        result[table]=dict(original_records=len(original),current_records=len(current),
            all_original_records_byte_equivalent=all(r in current for r in original),
            additional_records=len(current)-len(original))
    return result
