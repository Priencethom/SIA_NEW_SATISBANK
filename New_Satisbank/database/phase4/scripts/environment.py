"""Snapshot and restore the local database without exposing account data."""
import csv
import hashlib
import json
import re
import subprocess
import sys
from contextlib import contextmanager
from graphlib import TopologicalSorter
from pathlib import Path
from uuid import uuid4

PHASE = Path(__file__).resolve().parents[1]
APP = PHASE.parents[1]
sys.path.insert(0, str(APP / "database/phase3/scripts"))
from common import connection, fingerprint, literal, quote, sha, write_csv, write_json
from migrate import check_baseline

DATA = APP / "datasets"
OUT = PHASE / "validation"
MANIFEST = DATA / "validation/data_quality_reports/cleaned_dataset_manifest.csv"
EVIDENCE = DATA / "validation/verification_logs/official_evidence.json"
BASE = OUT / "phase4_integrity_baseline.json"
BACKUP = APP / ".local-backups/phase4/pre_import.dpapi"
LIVE = "satisbank_new"
PROTECTED = ["users", "user_preferences", "sb_schema_migrations"]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, strict=True))


def query(conn, sql, args=()):
    with conn.cursor() as cur:
        cur.execute(sql, args)
        return cur.fetchall()


def scalar(conn, sql, args=()):
    return query(conn, sql, args)[0][0]


def objects(conn):
    return dict(query(conn, "SHOW FULL TABLES"))


def counts(conn):
    return {name: scalar(conn, "SELECT COUNT(*) FROM " + quote(name)) for name in objects(conn)}


def dependencies(conn):
    rows = query(conn, """SELECT DISTINCT table_name, referenced_table_name
        FROM information_schema.key_column_usage WHERE table_schema=DATABASE()
        AND referenced_table_name IS NOT NULL ORDER BY table_name, referenced_table_name""")
    graph = {n: set() for n, kind in objects(conn).items() if kind == "BASE TABLE"}
    for child, parent in rows:
        graph[child].add(parent)
    return graph


def ddl(conn, name):
    schema = scalar(conn, "SELECT DATABASE()")
    return query(conn, "SHOW CREATE TABLE " + quote(name))[0][1].replace(quote(schema) + ".", "")


def schema_hashes(conn):
    return {n: hashlib.sha256(re.sub(r" AUTO_INCREMENT=\d+", "", ddl(conn,n)).encode()).hexdigest()
            for n in objects(conn)}


def crypt(data, decrypt=False):
    # DPAPI CurrentUser binds the backup to the Windows profile. No key in the repo.
    method = "Unprotect" if decrypt else "Protect"
    script = ("Add-Type -AssemblyName System.Security; $ErrorActionPreference='Stop'; "
              "$buf=New-Object IO.MemoryStream; [Console]::OpenStandardInput().CopyTo($buf); "
              "$bytes=[Security.Cryptography.ProtectedData]::" + method +
              "($buf.ToArray(),$null,[Security.Cryptography.DataProtectionScope]::CurrentUser); "
              "[Console]::OpenStandardOutput().Write($bytes,0,$bytes.Length)")
    return subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                          input=data, stdout=subprocess.PIPE, check=True).stdout


def prepare(conn):
    check_baseline(conn)
    if BASE.exists():
        base = json.loads(BASE.read_text())
        require(sha(BACKUP) == base["backup_sha256"], "Backup checksum mismatch")
        require(schema_hashes(conn) == base["schema"], "Database structure changed")
        return base
    require(not BACKUP.exists(), "Existing backup without baseline; inspect before retry")
    conn.rollback()
    conn.start_transaction(consistent_snapshot=True)
    sizes = counts(conn)
    kinds = objects(conn)
    require(list(kinds.values()).count("VIEW")==6 and len(kinds)==42, "Unexpected database inventory")
    require(all(v == {"users":5,"user_preferences":1,"sb_schema_migrations":1}.get(k,0)
                for k,v in sizes.items()), "Unexpected initial records")
    graph = dependencies(conn)
    statements = []
    for name in TopologicalSorter(graph).static_order():
        statements.append(ddl(conn,name))
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM " + quote(name))
            rows = cur.fetchall()
            cols = ",".join(quote(c[0]) for c in cur.description)
            for row in rows:
                statements.append("INSERT INTO "+quote(name)+" ("+cols+") VALUES ("+
                                  ",".join(literal(v) for v in row)+")")
    for name, kind in kinds.items():
        if kind == "VIEW":
            statements.append(ddl(conn,name))
    base = dict(database=LIVE, version=scalar(conn,"SELECT VERSION()"), counts=sizes,
                objects=kinds, schema=schema_hashes(conn), protected=fingerprint(conn,PROTECTED),
                constraints=query(conn,"SELECT table_name,constraint_name,constraint_type FROM information_schema.table_constraints WHERE table_schema=DATABASE() ORDER BY 1,2"),
                dependencies={k:sorted(v) for k,v in graph.items()},
                manifest_sha256=sha(MANIFEST), phase3_baseline_sha256=sha(APP/"database/phase3/validation/phase3_integrity_baseline.json"),
                file_checksums={p.relative_to(APP).as_posix():sha(p) for root in [DATA,APP/"static",APP/"templates",APP/"database/phase3"]
                        for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts})
    conn.rollback()
    encrypted = crypt(json.dumps(statements).encode())
    require(json.loads(crypt(encrypted,True))==statements, "Backup encryption round trip failed")
    BACKUP.parent.mkdir(parents=True,exist_ok=True)
    with BACKUP.open("xb") as f:
        f.write(encrypted)
    base.update(backup=str(BACKUP.relative_to(APP)),backup_sha256=sha(BACKUP))
    write_json(BASE,base)
    return base


@contextmanager
def restored(base):
    name = "satisbank_p4_test_" + uuid4().hex
    server = connection(False)
    db = None
    with server.cursor() as cur:
        cur.execute("CREATE DATABASE "+quote(name)+" CHARACTER SET utf8mb4")
        try:
            db = connection(name)
            require(scalar(db,"SELECT DATABASE()")==name,"Isolated connection mismatch")
            with db.cursor() as c:
                statements = json.loads(crypt(BACKUP.read_bytes(),True))
                views = {}
                for sql in statements:
                    match = re.search(r" VIEW `([^`]+)` AS ", sql, re.I)
                    if match:
                        views[match[1]] = sql
                    else:
                        c.execute(sql)
                graph = {n:{v for v in views if v != n and quote(v) in sql}
                         for n,sql in views.items()}
                for name_in_order in TopologicalSorter(graph).static_order():
                    sql = views[name_in_order]
                    c.execute(sql)
            db.commit()
            require(schema_hashes(db)==base["schema"] and counts(db)==base["counts"]
                    and fingerprint(db,PROTECTED)==base["protected"],"Restore validation failed")
            yield db
        finally:
            if db:
                db.close()
            cur.execute("DROP DATABASE "+quote(name))
            server.close()

