"""Capture a DPAPI-encrypted snapshot and restore it only to a unique test database."""
import base64
from contextlib import contextmanager
from graphlib import TopologicalSorter
import json
from pathlib import Path
import re
import sys
from uuid import uuid4
import zlib

PHASE = Path(__file__).resolve().parents[1]
APP = PHASE.parents[1]
sys.path.insert(0, str(APP / "database/phase4/scripts"))
from environment import connection, crypt, ddl, dependencies, fingerprint, literal, objects, quote, scalar, schema_hashes, sha, write_json

BACKUP = APP / ".local-backups/phase6/pre_integration.dpapi"
BASE = PHASE / "validation/integrity_baseline.json"
EDITED = [p.relative_to(APP).as_posix() for p in APP.rglob("*")
          if p.is_file() and p.suffix in (".py",".html",".css",".js") and
          not ({"datasets","database",".local-backups","__pycache__"} & set(p.parts))]


def files():
    return {p.relative_to(APP).as_posix():sha(p) for p in APP.rglob("*")
            if p.is_file() and not ({"__pycache__",".git","phase6"} & set(p.parts))}


def capture():
    if BASE.exists() or BACKUP.exists():
        raise RuntimeError("Phase 6 baseline already exists")
    with connection() as db:
        if scalar(db,"SELECT DATABASE()") != "satisbank_new":
            raise RuntimeError("Unexpected database")
        db.rollback()
        db.start_transaction(consistent_snapshot=True)
        tables=dependencies(db)
        sql=[]
        for n in TopologicalSorter(tables).static_order():
            sql.append(ddl(db,n))
            with db.cursor() as c:
                c.execute("SELECT * FROM "+quote(n))
                cols=",".join(quote(k[0]) for k in c.description)
                while rows:=c.fetchmany(30):
                    values=",".join("("+",".join(literal(v) for v in row)+")" for row in rows)
                    sql.append("INSERT INTO "+quote(n)+" ("+cols+") VALUES "+values)
        views={n:ddl(db,n) for n,k in objects(db).items() if k=="VIEW"}
        graph={n:{v for v in views if v!=n and quote(v) in definition} for n,definition in views.items()}
        sql.extend(views[n] for n in TopologicalSorter(graph).static_order())
        base=dict(database="satisbank_new",objects=fingerprint(db),schema=schema_hashes(db),files=files(),
                  previous_workflow="Dashboard, Comparison, Analytics, Nearby Banks and Saved Banks are placeholders. Bank Profile uses bank_data.py. Profile uses the Phase 5 reader. Recommendations uses static service-string matching. Authentication and four-step onboarding use MariaDB.")
    archive=dict(sql=sql,application={p:base64.b64encode((APP/p).read_bytes()).decode() for p in EDITED})
    payload=crypt(zlib.compress(json.dumps(archive).encode()))
    BACKUP.parent.mkdir(parents=True,exist_ok=True)
    with BACKUP.open("xb") as f:
        f.write(payload)
    base["backup_sha256"]=sha(BACKUP)
    write_json(BASE,base)


def unpack():
    if sha(BACKUP)!=json.loads(BASE.read_text())["backup_sha256"]:
        raise RuntimeError("Backup checksum mismatch")
    return json.loads(zlib.decompress(crypt(BACKUP.read_bytes(),True)))


@contextmanager
def isolated():
    snapshot=unpack()
    base=json.loads(BASE.read_text())
    name="satisbank_p6_test_"+uuid4().hex
    with connection(False) as server, server.cursor() as admin:
        admin.execute("CREATE DATABASE "+quote(name)+" CHARACTER SET utf8mb4")
        try:
            with connection(name) as db, db.cursor() as cur:
                for statement in snapshot["sql"]:
                    cur.execute(statement)
                db.commit()
                actual=fingerprint(db)
                if schema_hashes(db)!=base["schema"] or any(actual[k]["records_sha256"]!=v["records_sha256"] for k,v in base["objects"].items()):
                    raise RuntimeError("Restored database differs from baseline")
            yield name
        finally:
            admin.execute("DROP DATABASE "+quote(name))


if __name__=="__main__":
    capture()

