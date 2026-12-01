"""Private account validation and transactions. Ownership always comes from the session."""
import re
import unicodedata
from werkzeug.security import generate_password_hash,check_password_hash
from mysql.connector import IntegrityError
from notification_service import queue_event
from profile_images import prepare_photo,delete_photo,PhotoValidationError

MIN_PASSWORD=15
MAX_PASSWORD=256
COMMON_PASSWORDS={"passwordpassword","123456789012345","qwertyuiopasdfgh","letmeinletmeinletmein","12345678901234567890"}

def personal_values(form):
    return dict(full_name=" ".join(form.get("full_name","").strip().split()),
                address=form.get("address","").strip(),email=form.get("email","").strip().lower())

def personal_errors(values):
    errors={}
    name=values["full_name"];address=values["address"];email=values["email"]
    if not 2<=len(name)<=100 or sum(c.isalpha() for c in name)<2 or any(not(c.isalpha() or unicodedata.category(c).startswith("M") or c in " .'-\u2019") for c in name):
        errors["full_name"]="Enter your full name using 2 to 100 characters."
    if not 5<=len(address)<=255 or sum(c.isalpha() for c in address)<3 or any(unicodedata.category(c).startswith("C") or c in "<>" for c in address):
        errors["address"]="Enter an address of 5 to 255 characters, such as your barangay, municipality and province."
    parts=email.split("@")
    label=r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    if len(parts)!=2 or len(email)>254 or not 1<=len(parts[0])<=64 or not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_{|}~-]+",parts[0]) or parts[0].startswith(".") or parts[0].endswith(".") or ".." in parts[0] or not re.fullmatch(label+r"(?:\."+label+r")+",parts[1]):
        errors["email"]="Enter a valid email address."
    return errors

def password_error(value):
    if not MIN_PASSWORD<=len(value)<=MAX_PASSWORD:
        return "Use a password or passphrase of 15 to 256 characters."
    if value.casefold() in COMMON_PASSWORDS or len(set(value))==1:
        return "Choose a less predictable password or a unique passphrase."
    return None

def password_matches(stored,candidate):
    if not candidate or len(candidate)>MAX_PASSWORD or not stored or not stored.startswith(("scrypt:","pbkdf2:")):return False
    try:return check_password_hash(stored,candidate)
    except (ValueError,TypeError):return False

def public_account(conn,user):
    with conn.cursor(dictionary=True) as cur:
        cur.execute("SELECT id,full_name,address,email,created_at,profile_photo FROM users WHERE id=%s",(user,))
        account=cur.fetchone()
    if not account:raise LookupError("Account unavailable")
    return account

def locked_account(conn,user,version):
    with conn.cursor(dictionary=True) as cur:
        cur.execute("SELECT id,username,full_name,email,address,password,role,session_version,profile_photo FROM users WHERE id=%s FOR UPDATE",(user,))
        account=cur.fetchone()
    if not account or account["session_version"]!=version:
        conn.rollback();raise LookupError("Session expired")
    return account

def save_personal(conn,user,version,form,photo=None,photo_directory=None):
    values=personal_values(form);errors=personal_errors(values)
    account=locked_account(conn,user,version)
    if account.get("address") is None and values["address"]=="":
        errors.pop("address",None);values["address"]=None
    if errors:
        conn.rollback();return values,errors,None
    changed=values["email"]!=(account["email"] or "").lower()
    if changed and not password_matches(account["password"],form.get("current_password","")):
        conn.rollback()
        return values,{"current_password":"Enter your current password to change your email address."},None
    if changed:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE email=%s AND id<>%s",(values["email"],user))
            if cur.fetchone():errors["email"]="An account with this email already exists."
    if errors:
        conn.rollback();return values,errors,None
    photo_key=None
    if photo is not None and photo.filename:
        try:photo_key=prepare_photo(photo,photo_directory,user)
        except PhotoValidationError as error:
            conn.rollback();return values,{"profile_photo":str(error)},None
        except OSError:
            conn.rollback();return values,{"profile_photo":"Your picture could not be stored. Please retry."},None
    actual_change=bool(photo_key) or any(values[k]!=(account.get(k) or None) for k in ("full_name","address","email"))
    try:
        with conn.cursor() as cur:
            cur.execute("UPDATE users SET full_name=%s,address=%s,email=%s,profile_photo=%s,session_version=session_version+%s WHERE id=%s",
                        (values["full_name"],values["address"],values["email"],photo_key or account.get("profile_photo"),int(changed),user))
        if actual_change:queue_event(conn,user,"profile_updated")
        conn.commit()
    except IntegrityError:
        conn.rollback()
        if photo_key:delete_photo(photo_directory,user,photo_key)
        return values,{"email":"An account with this email already exists."},None
    except Exception:
        conn.rollback()
        if photo_key:delete_photo(photo_directory,user,photo_key)
        raise
    if photo_key:delete_photo(photo_directory,user,account.get("profile_photo"))
    account.update(full_name=values["full_name"],session_version=version+int(changed))
    account.pop("password",None)
    return values,{},account if changed else None

def change_password(conn,user,version,form):
    account=locked_account(conn,user,version);errors={}
    current=form.get("current_password","");new=form.get("new_password","")
    if not password_matches(account["password"],current):errors["current_password"]="Your current password is incorrect."
    strength=password_error(new)
    if strength:errors["new_password"]=strength
    if new!=form.get("confirm_new_password",""):errors["confirm_new_password"]="New passwords must match."
    if not errors and password_matches(account["password"],new):errors["new_password"]="Choose a new password different from your current password."
    if errors:
        conn.rollback();return errors,None
    with conn.cursor() as cur:
        cur.execute("UPDATE users SET password=%s,session_version=session_version+1 WHERE id=%s",(generate_password_hash(new),user))
    queue_event(conn,user,"password_changed")
    conn.commit()
    account["session_version"]=version+1;account.pop("password",None)
    return {},account

def renew_session(session,account):
    remember=session.permanent
    session.clear()
    session.update(user_id=account["id"],user=account["full_name"] or account["username"],
                   role=account["role"],session_version=account["session_version"])
    session.permanent=remember
