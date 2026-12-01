"""System routes using the established connection factory and authentication guard."""
from functools import wraps
from flask import request,session,redirect,url_for,render_template,flash,abort
from mysql.connector import Error
from onboarding import CatalogUnavailable
from account_profile import public_account, save_personal, change_password, renew_session
import module_data as data
from recommendation_engine import recommend
from dashboard_data import dashboard_context
from bank_profile_data import context as bank_profile_context
from comparison_data import context as comparison_context
import comparison_store
from analytics_data import context as analytics_context
from recommendations_data import context as recommendations_context, failure_response as recommendations_failure, DESCRIPTION as RECOMMENDATIONS_DESCRIPTION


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
            conn=connect()
            if conn is None:
                if request.endpoint=="recommendations":return recommendations_failure(session.get("user","Guest"))
                return page("system_error.html","Temporarily unavailable"),503
            try:
                if request.endpoint in {"dashboard","recommendations","analytics"} or (request.endpoint in {"bankProfile","comparison"} and request.method=="GET"):
                    conn.start_transaction(isolation_level="REPEATABLE READ",consistent_snapshot=True)
                return view(conn,*args,**kwargs)
            except (Error,CatalogUnavailable,RuntimeError):
                conn.rollback()
                if request.endpoint=="recommendations":return recommendations_failure(session.get("user","Guest"))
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
            action=request.form.get("comparison_action")
            try:
                if action=="save":
                    chosen=[v for v in request.form.getlist("bank") if v]
                    category=request.form.get("service") or None
                    comparison_store.save(conn,user,chosen,category,request.form.get("comparison_name",""))
                    flash("Comparison saved.","success")
                    return redirect(url_for("comparison",bank=chosen,service=category))
                if action=="delete" and request.form.get("delete_confirm")=="yes":
                    value=request.form.get("comparison_id","")
                    if not value.isdigit() or len(value)>19:abort(400,"Choose a valid saved comparison.")
                    comparison_store.delete(conn,user,int(value))
                    flash("Saved comparison deleted.","success")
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
        group=request.args.get("classification","verified")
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
            if not bank or request.form.get("bank")!=bank or request.form.get("action") not in {"save","remove"}:
                abort(400,"Choose the selected bank and a valid bookmark action.")
            data.change_saved_bank(conn,session["user_id"],bank,request.form["action"]=="remove")
            flash("Bookmark removed." if request.form["action"]=="remove" else "Bank bookmarked.","success")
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
        bank=bank_filter(conn)
        localities=data.rows(conn,"SELECT lgu_id,locality_name FROM sb_localities ORDER BY locality_name")
        locality=request.args.get("locality","")
        if locality and not any(r["lgu_id"]==locality for r in localities):
            abort(400,"Choose a listed locality.")
        return page("5-bankInfo/nearbyBanks.html","Nearby Banks",locations=data.confirmed_locations(conn,bank,locality or None),
                    localities=localities,**catalogs(conn))

    @app.route("/save-banks",methods=["GET","POST"])
    @database
    def saveBanks(conn):
        if request.method=="POST":
            bank=request.form.get("bank","")
            if request.form.get("action") not in ("save","remove") or not any(r["bank_id"]==bank for r in data.bank_identities(conn)):
                abort(400,"Choose a listed bank and bookmark action.")
            data.change_saved_bank(conn,session["user_id"],bank,request.form["action"]=="remove")
            flash("Saved bank updated.","success")
            return redirect(url_for("saveBanks"))
        return page("6-general/saveBanks.html","Saved Banks",saved=data.saved_banks(conn,session["user_id"]),**catalogs(conn))

    @app.route("/profile",methods=["GET","POST"])
    @database
    def profile(conn):
        user=session["user_id"];errors={};values=None
        editing=request.args.get("edit")=="1"
        changing=request.args.get("password")=="1"
        if request.method=="POST":
            action=request.form.get("profile_action")
            try:
                if action=="edit_profile":
                    editing=True
                    values,errors,renew=save_personal(conn,user,session["session_version"],request.form)
                    if not errors:
                        if renew:renew_session(session,renew)
                        else:session["user"]=values["full_name"]
                        flash("Your personal information has been updated.","success")
                        return redirect(url_for("profile"))
                elif action=="change_password":
                    changing=True
                    errors,renew=change_password(conn,user,session["session_version"],request.form)
                    if not errors:
                        renew_session(session,renew)
                        flash("Your password has been changed. Other signed-in sessions have been signed out.","success")
                        return redirect(url_for("profile"))
                else:abort(400,"Choose a valid profile action.")
            except LookupError:
                session.clear();return redirect(url_for("login"))
        try:account=public_account(conn,user)
        except LookupError:
            session.clear();return redirect(url_for("login"))
        return page("6-general/profile.html","Profile",account=account,preferences=data.user_preferences(conn,user),
                    editing=editing,changing_password=changing,profile_values=values or account,profile_errors=errors),422 if errors else 200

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
            flash("Bank removed from Saved Banks." if action=="remove" else "Bank added to Saved Banks.","success")
            return redirect(url_for("recommendations",**{k:request.args[k] for k in ("q","bank","service","rating","sort","page") if k in request.args}))
        view=recommendations_context(conn,user,request.args)
        return page("4-recommendations/recommendations.html","Recommendations",recommendations=view,
                    page_description=RECOMMENDATIONS_DESCRIPTION),503 if view["state"]=="database_unavailable" else 200

    @app.get("/how-it-works")
    @database
    def howItWorks(conn):
        return page("6-general/how_it_works.html","How It Works")

