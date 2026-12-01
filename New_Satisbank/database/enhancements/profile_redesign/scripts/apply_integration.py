"""Narrow guarded integrations; no schema mutation."""
from snapshot_profile import APP
def edit(path,old,new,count=1):
    p=APP/path;body=p.read_text(encoding="utf-8");assert body.count(old)==count,(path,old[:50],body.count(old))
    p.write_text(body.replace(old,new),encoding="utf-8")
# Preserve registration validation unchanged while allowing an existing NULL address to stay NULL.
edit("account_profile.py","SELECT id,username,full_name,email,password,role,session_version FROM users","SELECT id,username,full_name,email,address,password,role,session_version FROM users")
edit("account_profile.py",'''    values=personal_values(form);errors=personal_errors(values)
    if errors:return values,errors,None
    account=locked_account(conn,user,version)''','''    values=personal_values(form);errors=personal_errors(values)
    account=locked_account(conn,user,version)
    if account.get("address") is None and values["address"]=="":
        errors.pop("address",None);values["address"]=None
    if errors:
        conn.rollback();return values,errors,None''')
edit("modules.py","from bookmarks_data import context as bookmarks_context, failure_response as bookmarks_failure, DESCRIPTION as BOOKMARKS_DESCRIPTION",
"from bookmarks_data import context as bookmarks_context, failure_response as bookmarks_failure, DESCRIPTION as BOOKMARKS_DESCRIPTION\nfrom profile_data import view as profile_context, failure_response as profile_failure, DESCRIPTION as PROFILE_DESCRIPTION")
edit("modules.py",'                if request.endpoint=="saveBanks":return bookmarks_failure(session.get("user",""))','                if request.endpoint=="saveBanks":return bookmarks_failure(session.get("user",""))\n                if request.endpoint=="profile":return profile_failure(session.get("user",""))',count=2)
edit("modules.py",'''        user=session["user_id"];errors={};values=None
        editing=request.args.get("edit")=="1"''','''        if any(k in request.values for k in ("user_id","owner_id","id","user","role")):
            abort(400,"Use the signed-in account's profile.")
        if any(len(request.args.getlist(k))>1 for k in ("edit","password")) or (request.args.get("edit")=="1" and request.args.get("password")=="1"):
            abort(400,"Choose one profile dialog.")
        user=session["user_id"];errors={};values=None
        editing=request.args.get("edit")=="1"''')
edit("modules.py",'            action=request.form.get("profile_action")','            if any(len(request.form.getlist(k))>1 for k in ("profile_action","full_name","email","address","current_password","new_password","confirm_new_password")):abort(400,"Submit one value per field.")\n            action=request.form.get("profile_action")')
edit("modules.py",'flash("Your personal information has been updated.","success")','flash("Your profile has been updated successfully.","success")')
edit("modules.py",'flash("Your password has been changed. Other signed-in sessions have been signed out.","success")','flash("Your password has been changed successfully.","success")')
edit("modules.py",'''        return page("6-general/profile.html","Profile",account=account,preferences=data.user_preferences(conn,user),
                    editing=editing,changing_password=changing,profile_values=values or account,profile_errors=errors),422 if errors else 200''','''        try:preferences=data.user_preferences(conn,user)
        except (KeyError,TypeError,ValueError) as error:raise CatalogUnavailable("Saved preference data unavailable") from error
        if errors.get("email")=="An account with this email already exists.":
            errors["email"]="This email address is already associated with another account."
        return page("6-general/profile.html","My Profile",account=account,preferences=preferences,
                    profile_view=profile_context(conn,user,account,preferences),page_description=PROFILE_DESCRIPTION,
                    editing=editing,changing_password=changing,profile_values=values or account,profile_errors=errors),422 if errors else 200''')
# Existing early auth-guard failures must use Profile's honest error state.
edit("auth.py","                if request.endpoint=='saveBanks':\n                    from bookmarks_data import failure_response\n                    return failure_response(session.get('user',''))",
"                if request.endpoint=='saveBanks':\n                    from bookmarks_data import failure_response\n                    return failure_response(session.get('user',''))\n                if request.endpoint=='profile':\n                    from profile_data import failure_response\n                    return failure_response(session.get('user',''))",count=2)
edit("auth.py",'''    def survey():
        if request.method=="GET":''','''    def survey():
        if any(k in request.values for k in ("user_id","owner_id","id","user","role")):
            abort(400,"Use the signed-in account's questionnaire.")
        if len(request.args.getlist("return_to"))>1:abort(400,"Choose one questionnaire return page.")
        if request.method=="GET":''')
edit("auth.py",'if destination not in ("","recommendations"):','if destination not in ("","recommendations","profile"):')
edit("auth.py",'''                        flash("Your banking preferences have been saved.","success")
                        destination=session.pop("survey_return_to","dashboard")
                        return redirect(url_for("recommendations" if destination=="recommendations" else "dashboard"))''','''                        destination=session.pop("survey_return_to","dashboard")
                        flash("Your banking preferences have been updated successfully." if destination=="profile" else "Your banking preferences have been saved.","success")
                        return redirect(url_for({"recommendations":"recommendations","profile":"profile"}.get(destination,"dashboard")))''')
edit("templates/auth/survey.html","{% block content %}\n","{% block content %}\n{% if session.get('survey_return_to')=='profile' %}<p class=\"helper\"><a class=\"button secondary\" href=\"{{ url_for('profile') }}\">Cancel and Return to Profile</a></p>{% endif %}\n")
