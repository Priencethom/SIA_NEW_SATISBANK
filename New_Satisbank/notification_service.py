"""Owner-scoped persistent notifications. No migrations, bank evidence inference or GET writes."""
import json,re
from datetime import timezone
from uuid import uuid4
from flask import current_app,has_app_context,url_for

TYPES={
"welcome":("Welcome to SatisBank 2.0!","Explore banking information, compare banks and discover suitable banking options.","dashboard","ri-hand-heart-line"),
"onboarding_completed":("Banking Preferences Saved","Your banking preferences have been saved successfully. You can now explore personalized banking options.","recommendations","ri-checkbox-circle-line"),
"preferences_updated":("Banking Preferences Updated","Your banking preferences have been updated successfully.","profile","ri-equalizer-line"),
"profile_updated":("Profile Updated","Your personal information has been updated successfully.","profile","ri-user-line"),
"password_changed":("Password Changed","Your account password has been changed successfully.","profile","ri-lock-2-line"),
"new_recommendations":("New Bank Recommendations","New personalized bank matches are available based on your banking preferences.","recommendations","ri-focus-3-line"),
"banking_information_updated":("Banking Information Updated","New verified banking information relevant to your banking interests is available.","bankProfile","ri-bank-line"),
}
ACTIVE_EVENTS=frozenset(("welcome","onboarding_completed","preferences_updated","profile_updated","password_changed"))
DESTINATIONS=frozenset(("dashboard","recommendations","profile","bankProfile"))

def enabled():
    return has_app_context() and current_app.config.get("NOTIFICATIONS_ENABLED") is True

def queue_event(conn,user,kind):
    """Insert in the caller's actual event transaction; never commit independently."""
    if not enabled():return False
    if kind not in ACTIVE_EVENTS:
        raise ValueError("This event has no approved reliable source adapter.")
    title,message,target,_=TYPES[kind]
    event_key=kind+":v1" if kind in ("welcome","onboarding_completed") else kind+":"+uuid4().hex
    with conn.cursor() as cur:
        cur.execute("""INSERT INTO notifications(user_id,notification_type,title,message,target_route,event_key,created_at)
                       VALUES(%s,%s,%s,%s,%s,%s,UTC_TIMESTAMP(6))
                       ON DUPLICATE KEY UPDATE notification_id=notification_id""",
                    (user,kind,title,message,target,event_key))
        return cur.rowcount==1

def semantic(value):
    """Checkbox order is not a changed preference. No private values leave this comparison."""
    if isinstance(value,dict):return {k:semantic(v) for k,v in value.items()}
    if isinstance(value,list):return sorted((semantic(v) for v in value),key=lambda v:json.dumps(v,sort_keys=True,ensure_ascii=False))
    return value

def positive_id(value):
    if not isinstance(value,str) or not re.fullmatch(r"[1-9][0-9]{0,19}",value):raise ValueError("Invalid notification identifier.")
    number=int(value)
    if number>18446744073709551615:raise ValueError("Invalid notification identifier.")
    return number

def stamp(value):
    return value.replace(tzinfo=timezone.utc).isoformat().replace("+00:00","Z") if value is not None else None

def destination(value):
    return url_for(value) if value in DESTINATIONS else None

def unread_count(conn,user):
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM notifications WHERE user_id=%s AND is_read=0",(user,))
        return int(cur.fetchone()[0])

def page(conn,user,mode="all",before=None):
    condition=" AND is_read=0" if mode=="unread" else ""
    args=[user]
    if before is not None:condition+=" AND notification_id<%s";args.append(before)
    with conn.cursor(dictionary=True) as cur:
        cur.execute("""SELECT notification_id,notification_type,title,message,target_route,is_read,created_at,read_at
                       FROM notifications WHERE user_id=%s"""+condition+" ORDER BY notification_id DESC LIMIT 21",tuple(args))
        rows=cur.fetchall()
    more=len(rows)>20;rows=rows[:20]
    items=[dict(id=str(r["notification_id"]),type=r["notification_type"],title=r["title"],message=r["message"],
        url=destination(r["target_route"]),icon=TYPES.get(r["notification_type"],("","","","ri-notification-3-line"))[3],
        is_read=bool(r["is_read"]),created_at=stamp(r["created_at"]),read_at=stamp(r["read_at"])) for r in rows]
    return dict(items=items,unread_count=unread_count(conn,user),next_cursor=str(rows[-1]["notification_id"]) if more else None)

def mark_read(conn,user,ident):
    with conn.cursor() as cur:
        cur.execute("SELECT notification_id FROM notifications WHERE notification_id=%s AND user_id=%s FOR UPDATE",(ident,user))
        if not cur.fetchone():return False
        cur.execute("""UPDATE notifications SET is_read=1,read_at=UTC_TIMESTAMP(6)
                       WHERE notification_id=%s AND user_id=%s AND is_read=0""",(ident,user))
    return True

def mark_all_read(conn,user):
    with conn.cursor() as cur:
        cur.execute("UPDATE notifications SET is_read=1,read_at=UTC_TIMESTAMP(6) WHERE user_id=%s AND is_read=0",(user,))
        return cur.rowcount
