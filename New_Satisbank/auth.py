"""Account and onboarding routes using the existing MySQL connection."""
import json
import os
import re
import secrets
from flask import request, session, redirect, url_for, render_template, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash
from mysql.connector import Error, IntegrityError
from account_profile import personal_values, personal_errors, password_error
from notification_service import queue_event

from onboarding import (
    ACCESS, LABELS, RATINGS, SCALE, CatalogUnavailable, fetch_preferences,
    get_user_preferences, load_catalog, normalize, read_form, readable,
    saved_document, save_preferences, validate,
)


def install_auth(app, connect, banks):
    demo_emails = {x.strip().lower() for x in os.environ.get('SATISBANK_DEMO_EMAILS', '').split(',') if x.strip()}
    recovery_enabled = os.environ.get('SATISBANK_DEMO_MODE') == '1' and bool(demo_emails)

    def token():
        if 'csrf_token' not in session:
            session['csrf_token'] = secrets.token_urlsafe(32)
        return session['csrf_token']
    app.jinja_env.globals['csrf_token'] = token

    @app.before_request
    def guard():
        if request.method == 'POST' and not secrets.compare_digest(session.get('csrf_token', '').encode('utf-8'), request.form.get('csrf_token', '').encode('utf-8')):
            abort(400, 'Invalid form token. Reload the page and try again.')
        if request.method == 'POST' and not session.get('csrf_token'):
            abort(400)
        protected = {'profile', 'saveBanks', 'survey'}
        if request.endpoint in protected and not session.get('user_id'):
            flash('Sign in or create an account to save banks and manage personal preferences.', 'info')
            return redirect(url_for('login'))
        if session.get('user_id') and request.endpoint not in {'static', 'logout', 'login', 'privacy_policy', 'terms_and_conditions', 'forgot_password'}:
            conn = connect()
            if conn is None:
                if request.endpoint=='recommendations':
                    from recommendations_data import failure_response
                    return failure_response(session.get('user','Guest'))
                if request.endpoint=='nearbyBanks':
                    from nearby_data import failure_response
                    return failure_response(session.get('user','Guest'))
                if request.endpoint=='saveBanks':
                    from bookmarks_data import failure_response
                    return failure_response(session.get('user',''))
                if request.endpoint=='profile':
                    from profile_data import failure_response
                    return failure_response(session.get('user',''))
                return 'Database unavailable. Please try again later.', 503
            cursor = conn.cursor(dictionary=True)
            try:
                cursor.execute('SELECT session_version, onboarding_completed FROM users WHERE id=%s', (session['user_id'],))
                user = cursor.fetchone()
                if not user or user['session_version'] != session.get('session_version'):
                    session.clear()
                    return redirect(url_for('login'))
                if not user['onboarding_completed'] and request.endpoint not in {'survey','recommendations'}:
                    return redirect(url_for('survey'))
            except Error:
                if request.endpoint=='recommendations':
                    from recommendations_data import failure_response
                    return failure_response(session.get('user','Guest'))
                if request.endpoint=='nearbyBanks':
                    from nearby_data import failure_response
                    return failure_response(session.get('user','Guest'))
                if request.endpoint=='saveBanks':
                    from bookmarks_data import failure_response
                    return failure_response(session.get('user',''))
                if request.endpoint=='profile':
                    from profile_data import failure_response
                    return failure_response(session.get('user',''))
                return 'Account schema unavailable. Run the documented auth migration.', 503
            finally:
                cursor.close(); conn.close()

    @app.after_request
    def headers(response):
        if (session.get('user_id') and request.endpoint != 'static') or request.endpoint in {'login','register','survey','forgot_password','profile','dashboard','recommendations','analytics','saveBanks'}:
            response.headers['Cache-Control'] = 'no-store'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        return response

    def establish(user, remember=False):
        session.clear()
        session.update(user_id=user['id'], user=user.get('full_name') or user['username'], role=user['role'], session_version=user['session_version'])
        session.permanent = remember

    def account_form(kind):
        if kind in {'login','register'} and session.get('user_id'):
            return redirect(url_for('dashboard'))
        if kind == 'register':
            return registration_form()
        if request.method == 'POST':
            email = request.form.get('email','').strip().lower()
            password = request.form.get('password','')
            name = request.form.get('full_name','').strip()
            error = None
            if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or len(email)>254:
                error = 'Enter a valid email address.'
            elif not password or len(password)>256:
                error = 'Enter a password of no more than 256 characters.'
            elif kind != 'login' and (len(password)<8 or password != request.form.get('confirm_password')):
                error = 'Passwords must match and contain at least eight characters.'
            elif kind == 'forgot_password' and (not recovery_enabled or email not in demo_emails):
                error = 'Recovery is available only for configured demonstration accounts.'
            if error:
                flash(error,'error')
            else:
                conn=connect()
                if conn is None:
                    flash('Database unavailable. Please try again later.','error')
                else:
                    cursor=conn.cursor(dictionary=True)
                    try:
                        cursor.execute('SELECT * FROM users WHERE email=%s',(email,))
                        user=cursor.fetchone()
                        if kind == 'login':
                            if not user or not user['password'].startswith(('scrypt:', 'pbkdf2:')) or not check_password_hash(user['password'],password):
                                flash('Invalid email or password.','error')
                            else:
                                establish(user, bool(request.form.get('remember')))
                                return redirect(url_for('dashboard' if user['onboarding_completed'] else 'survey'))
                        elif user and user['is_demo']:
                            cursor.execute('UPDATE users SET password=%s,session_version=session_version+1 WHERE id=%s',(generate_password_hash(password),user['id']))
                            conn.commit(); session.clear()
                            flash('Password reset successfully. Sign in with your new password.','success')
                            return redirect(url_for('login'))
                        else:
                            flash('No designated demonstration account matches that email.','error')
                    except IntegrityError:
                        conn.rollback(); flash('An account with these details already exists.','error')
                    except Error:
                        conn.rollback(); flash('Unable to save account information. Check the database migration and try again.','error')
                    finally:
                        cursor.close(); conn.close()
        return render_template('auth/'+kind+'.html',recovery_enabled=recovery_enabled)

    def registration_form():
        errors={}
        if request.method=="POST":
            values=personal_values(request.form)
            errors=personal_errors(values)
            password=request.form.get("password","")
            problem=password_error(password)
            if problem:errors["password"]=problem
            if password!=request.form.get("confirm_password",""):
                errors["confirm_password"]="Passwords must match."
            if request.form.get("terms") not in {"on","1","yes"}:
                errors["terms"]="Accept the Terms and Conditions to create your account."
            if not errors:
                conn=connect()
                if conn is None:
                    errors["account"]="Database unavailable. Please try again later."
                else:
                    try:
                        with conn.cursor(dictionary=True) as cursor:
                            cursor.execute("SELECT id FROM users WHERE email=%s",(values["email"],))
                            if cursor.fetchone():
                                errors["email"]="An account with this email already exists."
                            else:
                                cursor.execute("INSERT INTO users (username,full_name,address,email,password,terms_accepted_at) VALUES (%s,%s,%s,%s,%s,UTC_TIMESTAMP())",
                                    ("account-"+secrets.token_hex(12),values["full_name"],values["address"],values["email"],generate_password_hash(password)))
                                user_id=cursor.lastrowid
                                queue_event(conn,user_id,"welcome")
                                conn.commit()
                                establish(dict(id=user_id,username=values["full_name"],full_name=values["full_name"],role="user",session_version=0))
                                return redirect(url_for("survey"))
                    except IntegrityError:
                        conn.rollback();errors["email"]="An account with this email already exists."
                    except Error:
                        conn.rollback();errors["account"]="Unable to create your account. Please try again later."
                    finally:
                        conn.close()
        return render_template("auth/register.html",errors=errors),422 if errors else 200

    @app.route('/login',methods=['GET','POST'])
    def login(): return account_form('login')
    @app.route('/register',methods=['GET','POST'])
    def register(): return account_form('register')
    @app.route('/forgot-password',methods=['GET','POST'])
    def forgot_password(): return account_form('forgot_password')
    @app.post('/guest')
    def guest():
        session.clear(); session['guest']=True
        return redirect(url_for('dashboard'))
    @app.get('/privacy-policy')
    def privacy_policy(): return render_template('auth/privacy_policy.html')
    @app.get('/terms-and-conditions')
    def terms_and_conditions(): return render_template('auth/terms_and_conditions.html')

    @app.route('/survey',methods=['GET','POST'])
    def survey():
        if any(k in request.values for k in ("user_id","owner_id","id","user","role")):
            abort(400,"Use the signed-in account's questionnaire.")
        if len(request.args.getlist("return_to"))>1:abort(400,"Choose one questionnaire return page.")
        if request.method=="GET":
            destination=request.args.get("return_to","")
            if destination not in ("","recommendations","profile"):
                abort(400,"Choose a valid questionnaire return page.")
            if destination:session["survey_return_to"]=destination
            else:session.pop("survey_return_to",None)
        user_id=session["user_id"]
        conn=connect()
        catalog=None
        answers={}
        errors=[]
        status=200
        confirm=False
        if conn is not None:
            try:
                catalog=load_catalog(conn)
                previous,_,_=fetch_preferences(conn,user_id,lock=request.method=="POST")
                answers=normalize(previous,catalog)
                if request.method=="POST":
                    answers=read_form(request.form,answers["legacy"])
                    intent=request.form.get("intent","review")
                    errors=validate(answers,catalog,request.form)
                    if intent not in ("review","save"):
                        errors.append("Choose Review or Save to continue.")
                    if errors:
                        status=422
                    elif request.args.get("edit")=="1":
                        pass
                    elif intent=="review":
                        confirm=True
                    else:
                        save_preferences(conn,user_id,saved_document(answers,previous,catalog))
                        destination=session.pop("survey_return_to","dashboard")
                        flash("Your banking preferences have been updated successfully." if destination=="profile" else "Your banking preferences have been saved.","success")
                        return redirect(url_for({"recommendations":"recommendations","profile":"profile"}.get(destination,"dashboard")))
            except (Error,CatalogUnavailable):
                conn.rollback()
                status=503
                errors.append("Banking preferences are temporarily unavailable. Please retry.")
            except LookupError:
                conn.rollback()
                session.clear()
                return redirect(url_for("login"))
            finally:
                conn.close()
        else:
            status=503
        return render_template("auth/survey.html",catalog=catalog,answers=answers,errors=errors,
                               status=status,confirm=confirm,accessibility=ACCESS,ratings=RATINGS,
                               scale=SCALE,labels=LABELS,summary=readable(answers,catalog) if answers and catalog else {}),status
