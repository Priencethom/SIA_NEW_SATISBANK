"""Authenticated permanent saved comparisons; no score snapshots or browser storage."""
from datetime import timezone,timedelta
import module_data as data

class ComparisonInputError(ValueError):pass
class ComparisonNotFound(LookupError):pass

def ready(conn):
    return bool(data.rows(conn,"SELECT COUNT(*) AS count FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name=%s",("sb_saved_comparisons",))[0]["count"])

def validate(conn,banks,service):
    if len(banks) not in (2,3) or len(set(banks))!=len(banks):
        raise ComparisonInputError("Choose two or three different banks.")
    allowed={r["bank_id"] for r in data.bank_identities(conn)}
    if any(bank not in allowed for bank in banks):
        raise ComparisonInputError("Choose listed canonical bank identities.")
    if service and service not in {r["service_id"] for r in data.service_categories(conn)}:
        raise ComparisonInputError("Choose a listed service category.")

def list_saved(conn,user):
    if not user or not ready(conn):return []
    records=data.rows(conn,"SELECT comparison_id,bank_1,bank_2,bank_3,service_id,comparison_name,created_at,updated_at FROM sb_saved_comparisons WHERE user_id=%s ORDER BY updated_at DESC,comparison_id DESC",(user,))
    for row in records:
        row["banks"]=[row[key] for key in ("bank_1","bank_2","bank_3") if row[key]]
        row["saved_display"]=row["updated_at"].replace(tzinfo=timezone.utc).astimezone(timezone(timedelta(hours=8))).strftime("%d %b %Y, %H:%M UTC+08:00")
    return records

def get_saved(conn,user,comparison_id):
    if not user or not ready(conn):raise ComparisonNotFound()
    records=data.rows(conn,"SELECT bank_1,bank_2,bank_3,service_id FROM sb_saved_comparisons WHERE comparison_id=%s AND user_id=%s",(comparison_id,user))
    if not records:raise ComparisonNotFound()
    row=records[0]
    return [row[key] for key in ("bank_1","bank_2","bank_3") if row[key]],row["service_id"]

def save(conn,user,banks,service,name):
    if not user:raise PermissionError()
    validate(conn,banks,service)
    name=" ".join(name.strip().split())
    if len(name)>100:raise ComparisonInputError("Use a comparison name of at most 100 characters.")
    if not ready(conn):raise RuntimeError("Saved Comparison storage is not available.")
    with conn.cursor() as cur:
        cur.execute("""INSERT INTO sb_saved_comparisons
            (user_id,bank_1,bank_2,bank_3,service_id,comparison_name,created_at,updated_at)
            VALUES (%s,%s,%s,%s,%s,%s,UTC_TIMESTAMP(),UTC_TIMESTAMP())
            ON DUPLICATE KEY UPDATE comparison_id=LAST_INSERT_ID(comparison_id),
            bank_1=VALUES(bank_1),bank_2=VALUES(bank_2),bank_3=VALUES(bank_3),
            comparison_name=VALUES(comparison_name),updated_at=UTC_TIMESTAMP()""",
            (user,banks[0],banks[1],banks[2] if len(banks)==3 else None,service or None,name or None))
        result=cur.lastrowid
    conn.commit()
    return result

def delete(conn,user,comparison_id):
    if not user:raise PermissionError()
    if not ready(conn):raise RuntimeError("Saved Comparison storage is not available.")
    with conn.cursor() as cur:
        cur.execute("DELETE FROM sb_saved_comparisons WHERE comparison_id=%s AND user_id=%s",(comparison_id,user))
        if not cur.rowcount:raise ComparisonNotFound()
    conn.commit()
