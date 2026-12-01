"""Profile presentation only; account/preference writes remain in existing services."""
import re,unicodedata
from datetime import datetime,timezone,timedelta
from flask import render_template,request
import module_data as data
from account_profile import MIN_PASSWORD,MAX_PASSWORD
DESCRIPTION="Manage your personal information, banking preferences and account settings."
LABELS=(("service_quality","Service Quality Importance"),("trust_security","Trust and Security Importance"),("digital_banking","Digital Banking Importance"))
def initials(name):
    parts=unicodedata.normalize("NFC",name or "").split()[:2]
    return "".join(next((c.upper()[:1] for c in part if c.isalpha()),"") for part in parts) or "?"
def readable_selection(group,value):
    value=str(value)
    if re.fullmatch(r"(?:SB-\d+|SVC_[A-Z0-9_]+|PREF_\d+)",value):
        return {"current_banks":"Unresolved saved bank selection","services":"Unresolved saved service selection","preferences":"Unresolved saved banking factor"}.get(group,"Unresolved saved preference")
    return value
def view(conn,user,account,preferences):
    display=preferences.get("display",{});answers=preferences.get("answers",{});legacy=preferences.get("legacy",{})
    groups={key:[readable_selection(key,v) for v in display.get(key,[])] for key in ("current_banks","services","preferences","accessibility")}
    history={key:[readable_selection(key,v) for v in values] for key,values in legacy.items() if values}
    ratings=[]
    for key,label in LABELS:
        value=preferences.get("importance_weights",{}).get(key)
        if type(value) is not int or not 1<=value<=5:value=None
        ratings.append(dict(key=key,label=label,value=value,percent=value*20 if value is not None else None))
    epoch_rows=data.rows(conn,"SELECT UNIX_TIMESTAMP(updated_at) AS saved_epoch FROM user_preferences WHERE user_id=%s",(user,))
    epoch=epoch_rows[0]["saved_epoch"] if epoch_rows else None
    stamp=None
    if epoch is not None:
        try:stamp=datetime.fromtimestamp(float(epoch),timezone.utc).astimezone(timezone(timedelta(hours=8)))
        except (ValueError,TypeError,OverflowError,OSError):pass
    return dict(ready=True,initials=initials(account.get("full_name")),client_type={"existing":"Existing Bank Client","prospective":"Prospective Bank Client"}.get(answers.get("client_type"),"Client type not provided"),
        prospective=answers.get("client_type")=="prospective",groups=groups,history=history,ratings=ratings,
        has_preferences=bool(epoch_rows),completed=preferences.get("completed",False),
        saved_display=stamp.strftime("%B %d, %Y, %H:%M UTC+08:00") if stamp else "Date unavailable",
        saved_iso=stamp.isoformat() if stamp else "",min_password=MIN_PASSWORD,max_password=MAX_PASSWORD)
def failure_response(username=""):
    return render_template("6-general/profile.html",username=username,page_title="My Profile",page_description=DESCRIPTION,
        profile_view=dict(ready=False,error_message=("Unable to change your password. Please try again." if request.form.get("profile_action")=="change_password" else "Unable to update your profile. Please try again.") if request.method=="POST" else "We could not retrieve your profile information. Please try again."),account=None,editing=False,changing_password=False,profile_errors={},profile_values={}),503
