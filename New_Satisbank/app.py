import os
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from mysql.connector import Error


from help_center_data import context as help_center_context

app = Flask(__name__)
app.config['ACADEMIC_DEMO_MODE'] = os.environ.get('SATISBANK_ACADEMIC_DEMO_MODE', '1') == '1'

@app.context_processor
def academic_mode_context():
    from academic_data import enabled, LABEL
    return {'academic_demo': enabled(), 'academic_demo_label': LABEL}
app.config["PROFILE_PHOTO_DIRECTORY"] = os.environ.get("SATISBANK_PROFILE_PHOTO_DIR", str(Path(__file__).resolve().parent / "instance" / "profile_photos"))

@app.before_request
def profile_upload_limit():
    # Apply before authentication reads multipart form data; other routes retain their existing limits.
    if request.endpoint == "profile" and request.method == "POST":
        from profile_images import FORM_LIMIT
        request.max_content_length = FORM_LIMIT

app.config["SUPPORT_EMAIL"] = os.environ.get("SATISBANK_SUPPORT_EMAIL", "")
# Enable only after the proposed notification schema has explicit deployment approval.
app.config["NOTIFICATIONS_ENABLED"] = os.environ.get("SATISBANK_NOTIFICATIONS_ENABLED") == "1"
app.secret_key = os.environ.get("SATISBANK_SECRET_KEY") or __import__('secrets').token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax',
                  SESSION_COOKIE_SECURE=os.environ.get('SATISBANK_HTTPS') == '1',
                  PERMANENT_SESSION_LIFETIME=__import__('datetime').timedelta(days=7))

# -----------------------
# DATABASE CONFIG
# -----------------------
DB_CONFIG = {
    "host": os.environ.get("SATISBANK_DB_HOST", "127.0.0.1"),
    "user": os.environ.get("SATISBANK_DB_USER", "root"),  # Local XAMPP default.
    "password": os.environ.get("SATISBANK_DB_PASSWORD", ""),
    "database": os.environ.get("SATISBANK_DB_NAME", "satisbank_new")
}


def get_db_connection():
    """Create and return a new MySQL connection."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        app.logger.warning("Database connection unavailable")
        return None


# -----------------------
# ROOT
# -----------------------
@app.route("/")
def index():
    if "user" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


from modules import install_modules
install_modules(app, get_db_connection)

# -----------------------
# SUPPORT - HELP & SUPPORT
# -----------------------
@app.route("/help-support")
def helpSupport():
    if "user" not in session and not session.get("guest"):
        return redirect(url_for("login"))

    return render_template(
        "support/help_center.html",
        username=session.get("user", "Guest"),page_title="Help Center",
        page_description="Find answers, explore helpful guides and learn how to make the most of SatisBank.",
        **help_center_context(app.config.get("SUPPORT_EMAIL", ""))
    )


# -----------------------
# LOGOUT
# -----------------------
@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))



# Authentication is kept separate from dashboard and analytics behavior.
from auth import install_auth
install_auth(app, get_db_connection, {})
from notification_routes import install_notifications
install_notifications(app, get_db_connection)

if __name__ == "__main__":
    app.run(host="127.0.0.1", debug=os.environ.get("SATISBANK_DEBUG") == "1")
