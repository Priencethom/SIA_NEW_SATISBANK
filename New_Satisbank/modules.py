"""System routes using the established connection factory and authentication guard."""
from functools import wraps
from flask import request,session,redirect,url_for,render_template,flash,abort,send_file
from mysql.connector import Error
from onboarding import CatalogUnavailable
from account_profile import public_account, save_personal, change_password, renew_session
from profile_images import photo_path
import module_data as data
from recommendation_engine import recommend
from recommendation_config import DEFAULT as HOW_RECOMMENDATION_SETTINGS
from dashboard_data import dashboard_context
from bank_profile_data import context as bank_profile_context
from comparison_data import context as comparison_context
import comparison_store
from analytics_data import context as analytics_context
from recommendations_data import context as recommendations_context, failure_response as recommendations_failure, DESCRIPTION as RECOMMENDATIONS_DESCRIPTION
from nearby_data import context as nearby_context, failure_response as nearby_failure, DESCRIPTION as NEARBY_DESCRIPTION
from bookmarks_data import context as bookmarks_context, failure_response as bookmarks_failure, DESCRIPTION as BOOKMARKS_DESCRIPTION
from profile_data import view as profile_context, failure_response as profile_failure, DESCRIPTION as PROFILE_DESCRIPTION


def install_modules(app,connect):
    app.jinja_env.filters["safe_http"]=data.safe_url
    def page(template,title,**context):
        return render_template(template,username=session.get("user","Guest"),page_title=title,
                               page_description=context.pop("page_description","Find the Right Bank for Your Needs"),**context)

    def database(view):
        @wraps(view)
        def wrapped(*args,**kwargs):
            if not session.get("user_id") and not session.get("guest"):
                return redirect(url_for("login"))
            if request.endpoint in {"profile","saveBanks"} and not session.get("user_id"):
                return redirect(url_for("login"))
            if request.endpoint in {"saveBanks","bankProfile","comparison","recommendations"} and request.method=="POST" and any(k in request.form for k in ("user_id","owner_id","user")):
                abort(400,"The signed-in account owns this action.")
            conn=connect()
            if conn is None:
                if request.endpoint=="recommendations":return recommendations_failure(session.get("user","Guest"))
                if request.endpoint=="nearbyBanks":return nearby_failure(session.get("user","Guest"))
                if request.endpoint=="saveBanks":return bookmarks_failure(session.get("user",""))
                if request.endpoint=="profile":return profile_failure(session.get("user",""))
                return page("system_error.html","Temporarily unavailable"),503
            try:
                if request.method=="GET" and request.endpoint in {"dashboard","recommendations","analytics","nearbyBanks","saveBanks","bankProfile","comparison"}:
                    conn.start_transaction(isolation_level="REPEATABLE READ",consistent_snapshot=True)
                return view(conn,*args,**kwargs)
            except (Error,CatalogUnavailable,RuntimeError):
                conn.rollback()
                if request.endpoint=="recommendations":return recommendations_failure(session.get("user","Guest"))
                if request.endpoint=="nearbyBanks":return nearby_failure(session.get("user","Guest"))
                if request.endpoint=="saveBanks":return bookmarks_failure(session.get("user",""))
                if request.endpoint=="profile":return profile_failure(session.get("user",""))
                return page("system_error.html","Temporarily unavailable"),503
            finally:
                conn.close()
        return wrapped

    def catalogs(conn):
        return dict(banks=data.bank_identities(conn),categories=data.service_categories(conn))

    def bank_filter(conn):
        value=request.args.get("bank","")
        if value and not any(r["bank_id"]==value for r in data.bank_identities(conn)):
            abort(400,"Choose a listed bank identity.")
        return value or None

    def service_filter(conn):
        value=request.args.get("service","")
        if value and not any(r["service_id"]==value for r in data.service_categories(conn)):
            abort(400,"Choose a listed service category.")
        return value or None

    @app.get("/dashboard")
    @database
    def dashboard(conn):
        preferences=data.user_preferences(conn,session["user_id"]) if session.get("user_id") else None
        result=recommend(conn,session.get("user_id"),preferences)
        return page("1-dashboard/dashboard.html","Dashboard",preferences=preferences,recommendations=result,
                    dashboard=dashboard_context(conn,session.get("user_id")),**catalogs(conn)),503 if result["state"]=="database_unavailable" else 200

    @app.route("/comparison",methods=["GET","POST"])
    @database
    def comparison(conn):
        user=session.get("user_id")
        if request.method=="POST":
            if not user:return redirect(url_for("login"))
            if any(len(request.form.getlist(k))>1 for k in ("comparison_action","service","comparison_id","delete_confirm")):abort(400,"Choose one comparison action and category.")
            action=request.form.get("comparison_action")
            try:
                if action=="save":
                    chosen=[v for v in request.form.getlist("bank") if v]
                    category=request.form.get("service") or None
                    if len(request.form.getlist("service"))>1 or len(request.form.getlist("comparison_action"))!=1:abort(400,"Choose one comparison action and category.")
                    _,duplicate=comparison_store.save(conn,user,chosen,category,request.form.get("comparison_name",""),with_status=True)
                    flash("This comparison is already saved." if duplicate else "Comparison added to your bookmarks.","info" if duplicate else "success")
                    return redirect(url_for("comparison",bank=chosen,service=category))
                if action=="delete" and request.form.get("delete_confirm")=="yes":
                    value=request.form.get("comparison_id","")
                    if not value.isdigit() or len(value)>19:abort(400,"Choose a valid saved comparison.")
                    comparison_store.delete(conn,user,int(value))
                    flash("Comparison removed from your bookmarks.","success")
                    return redirect(url_for("comparison"))
                abort(400,"Choose a valid comparison action and confirm deletion.")
            except comparison_store.ComparisonInputError as error:abort(400,str(error))
            except comparison_store.ComparisonNotFound:abort(404,"Saved comparison unavailable.")
        selected=[v for v in request.args.getlist("bank") if v]
        service=service_filter(conn)
        opening=request.args.get("open","")
        if opening:
            if not user:return redirect(url_for("login"))
            if not opening.isdigit() or len(opening)>19 or selected or request.args.get("candidate"):
                abort(400,"Choose one valid saved comparison.")
            try:selected,service=comparison_store.get_saved(conn,user,int(opening))
            except comparison_store.ComparisonNotFound:abort(404,"Saved comparison unavailable.")
            try:comparison_store.validate(conn,selected,service)
            except comparison_store.ComparisonInputError as error:
                return page("6-general/bookmark_unavailable.html","Comparison",saved_banks=selected,saved_service=service,reason=str(error)),409
            return redirect(url_for("comparison",bank=selected,service=service))
        try:
            if selected:comparison_store.validate(conn,selected,service)
        except comparison_store.ComparisonInputError as error:abort(400,str(error))
        candidate=request.args.get("candidate","")
        if candidate and candidate not in {r["bank_id"] for r in data.bank_identities(conn)}:
            abort(400,"Choose a listed bank identity.")
        preselected=selected or ([candidate] if candidate else [])
        view=comparison_context(conn,selected,service,user,preselected)
        return page("2-comparison/comparison.html","Comparison",comparison=view),503 if view["recommendation"]["state"]=="database_unavailable" else 200

    @app.get("/analytics")
    @database
    def analytics(conn):
        bank=bank_filter(conn)
        service=service_filter(conn)
        group=request.args.get("classification","synthetic" if data.academic_demo() else "verified")
        respondent=request.args.get("respondent","")
        year=request.args.get("year","")
        if group not in ("verified","synthetic","secondary","preferences") or respondent not in ("","Existing","Prospective"):
            abort(400,"Choose listed analytics filters.")
        if year and (len(year)!=4 or not year.isascii() or not year.isdigit() or not 1900<=int(year)<=2100):
            abort(400,"Choose a year between 1900 and 2100.")
        if group=="preferences":
            return redirect(url_for("profile" if session.get("user_id") else "login"))
        source=request.args.get("source","bsp" if group=="secondary" else "all")
        if source not in {"all","survey","bsp","reviews"} or (group=="secondary" and source!="bsp"):
            abort(400,"Choose a listed Analytics data source.")
        view=analytics_context(conn,bank,service,respondent or None,source,group=="synthetic",year or None)
        return page("3-analytics/analytics.html","Analytics",analytics=view,
                    page_description="Explore customer satisfaction, banking performance and research insights.")

    @app.route("/bank-profile",methods=["GET","POST"])
    @database
    def bankProfile(conn):
        bank=bank_filter(conn)
        inventory=request.args.get("inventory","")
        query=request.args.get("q","").strip()
        classification=request.args.get("classification","")
        if len(query)>100 or len(classification)>80 or (bank and inventory):
            abort(400,"Choose a valid bank search or inventory entry.")
        if request.method=="POST":
            if not session.get("user_id"):
                return redirect(url_for("login"))
            if len(request.form.getlist("bank"))!=1 or len(request.form.getlist("action"))!=1 or not bank or request.form.get("bank")!=bank or request.form.get("action") not in {"save","remove"}:
                abort(400,"Choose the selected bank and a valid bookmark action.")
            data.change_saved_bank(conn,session["user_id"],bank,request.form["action"]=="remove")
            flash("Bank removed from your bookmarks." if request.form["action"]=="remove" else "Bank added to your bookmarks.","success")
            return redirect(url_for("bankProfile",bank=bank,q=query,classification=classification))
        try:
            profile_view=bank_profile_context(conn,bank,inventory,session.get("user_id"))
        except LookupError:
            abort(400,"Choose a listed canonical bank or unresolved inventory entry.")
        if classification and classification not in profile_view["classifications"]:
            abort(400,"Choose a listed bank classification.")
        return page("5-bankInfo/bankProfile.html","Bank Profile",bank_profile=profile_view,
                    search_query=query,classification_filter=classification)

    @app.get("/nearby-banks")
    @database
    def nearbyBanks(conn):
        return page("5-bankInfo/nearbyBanks.html","Nearby Banks",nearby=nearby_context(conn,request.args),
                    page_description=NEARBY_DESCRIPTION)

    @app.route("/save-banks",methods=["GET","POST"])
    @database
    def saveBanks(conn):
        if request.method=="POST":
            tab=request.form.get("tab","banks")
            if tab not in ("banks","comparisons"):abort(400,"Choose a Bookmarks tab.")
            for key in ("kind","record","bank","action","tab","confirm"):
                if len(request.form.getlist(key))>1:abort(400,"Choose one bookmark action.")
            kind=request.form.get("kind","bank");action=request.form.get("action","")
            record=request.form.get("record",request.form.get("bank",""))
            if kind=="comparison":
                if action!="remove" or request.form.get("confirm")!="yes" or not record.isascii() or not record.isdigit() or len(record)>20 or not 0<int(record)<2**64:
                    abort(400,"Confirm removal of a valid saved comparison.")
                try:comparison_store.delete(conn,session["user_id"],int(record))
                except comparison_store.ComparisonNotFound:abort(404,"Saved comparison unavailable.")
                flash("Comparison removed from your bookmarks.","success")
            elif kind=="bank":
                if action not in ("save","remove") or record not in {r["bank_id"] for r in data.bank_identities(conn)}:
                    abort(400,"Choose a listed bank and bookmark action.")
                if action=="remove":
                    if request.form.get("confirm")!="yes":abort(400,"Confirm removal of this saved bank.")
                    if record not in {r["bank_id"] for r in data.saved_banks(conn,session["user_id"])}:abort(404,"Saved bank unavailable.")
                data.change_saved_bank(conn,session["user_id"],record,action=="remove")
                flash("Bank removed from your bookmarks." if action=="remove" else "Bank added to your bookmarks.","success")
            else:abort(400,"Choose a valid bookmark kind.")
            return redirect(url_for("saveBanks",tab=tab))
        return page("6-general/saveBanks.html","Bookmarks",bookmarks=bookmarks_context(conn,session["user_id"],request.args),
                    page_description=BOOKMARKS_DESCRIPTION)

    @app.route("/profile",methods=["GET","POST"])
    @database
    def profile(conn):
        if any(k in request.values for k in ("user_id","owner_id","id","user","role")):
            abort(400,"Use the signed-in account's profile.")
        if any(len(request.args.getlist(k))>1 for k in ("edit","password")) or (request.args.get("edit")=="1" and request.args.get("password")=="1"):
            abort(400,"Choose one profile dialog.")
        user=session["user_id"];errors={};values=None
        editing=request.args.get("edit")=="1"
        changing=request.args.get("password")=="1"
        if request.method=="POST":
            if any(len(request.form.getlist(k))>1 for k in ("profile_action","full_name","email","address","current_password","new_password","confirm_new_password")):abort(400,"Submit one value per field.")
            if set(request.files)-{"profile_photo"} or len(request.files.getlist("profile_photo"))>1:
                abort(400,"Submit one profile picture.")
            action=request.form.get("profile_action")
            if request.files and action!="edit_profile":abort(400,"Use Edit Profile to update your picture.")
            try:
                if action=="edit_profile":
                    editing=True
                    values,errors,renew=save_personal(conn,user,session["session_version"],request.form,request.files.get("profile_photo"),app.config["PROFILE_PHOTO_DIRECTORY"])
                    if not errors:
                        if renew:renew_session(session,renew)
                        else:session["user"]=values["full_name"]
                        flash("Your profile has been updated successfully.","success")
                        return redirect(url_for("profile"))
                elif action=="change_password":
                    changing=True
                    errors,renew=change_password(conn,user,session["session_version"],request.form)
                    if not errors:
                        renew_session(session,renew)
                        flash("Your password has been changed successfully.","success")
                        return redirect(url_for("profile"))
                else:abort(400,"Choose a valid profile action.")
            except LookupError:
                session.clear();return redirect(url_for("login"))
        try:account=public_account(conn,user)
        except LookupError:
            session.clear();return redirect(url_for("login"))
        account["has_profile_photo"]=photo_path(app.config["PROFILE_PHOTO_DIRECTORY"],user,account.get("profile_photo")) is not None
        try:preferences=data.user_preferences(conn,user)
        except (KeyError,TypeError,ValueError) as error:raise CatalogUnavailable("Saved preference data unavailable") from error
        if errors.get("email")=="An account with this email already exists.":
            errors["email"]="This email address is already associated with another account."
        return page("6-general/profile.html","My Profile",account=account,preferences=preferences,
                    profile_view=profile_context(conn,user,account,preferences),page_description=PROFILE_DESCRIPTION,
                    editing=editing,changing_password=changing,profile_values=values or account,profile_errors=errors),422 if errors else 200

    @app.get("/profile/photo")
    @database
    def profile_photo(conn):
        if not session.get("user_id"):return redirect(url_for("login"))
        if set(request.args)-{"v"}:abort(400,"Use your own account picture.")
        try:account=public_account(conn,session["user_id"])
        except LookupError:abort(404)
        path=photo_path(app.config["PROFILE_PHOTO_DIRECTORY"],session["user_id"],account.get("profile_photo"))
        if path is None:abort(404)
        response=send_file(path,mimetype="image/webp",conditional=False,max_age=0,download_name="profile.webp")
        response.headers["Cache-Control"]="private, no-store"
        response.headers["Content-Security-Policy"]="default-src 'none'; sandbox"
        return response

    @app.route("/recommendations",methods=["GET","POST"])
    @database
    def recommendations(conn):
        user=session.get("user_id")
        if request.method=="POST":
            if not user:return redirect(url_for("login"))
            bank=request.form.get("bank","")
            action=request.form.get("action","")
            if action not in ("save","remove") or len(request.form.getlist("bank"))!=1 or not any(r["bank_id"]==bank for r in data.bank_identities(conn)):
                abort(400,"Choose one listed bank and a valid bookmark action.")
            data.change_saved_bank(conn,user,bank,action=="remove")
            flash("Bank removed from your bookmarks." if action=="remove" else "Bank added to your bookmarks.","success")
            return redirect(url_for("recommendations",**{k:request.args[k] for k in ("q","bank","service","rating","sort","page") if k in request.args}))
        view=recommendations_context(conn,user,request.args)
        return page("4-recommendations/recommendations.html","Recommendations",recommendations=view,
                    page_description=RECOMMENDATIONS_DESCRIPTION),503 if view["state"]=="database_unavailable" else 200

    @app.get("/how-it-works")
    @database
    def howItWorks(conn):
        return page("6-general/how_it_works.html","How It Works",recommendation_settings=HOW_RECOMMENDATION_SETTINGS,
                    page_description="Learn how SatisBank helps you explore, compare and discover banks that match your banking preferences.")

