"""Small JSON-only notification endpoints; existing global auth/CSRF hooks still apply."""
from flask import request,session,jsonify
from mysql.connector import Error
import notification_service as service

def install_notifications(app,connect):
    @app.context_processor
    def notification_context():
        return dict(notification_enabled=service.enabled(),notification_timezone="Asia/Manila")

    def run(operation):
        user=session.get("user_id")
        if not isinstance(user,int) or isinstance(user,bool) or user<=0:
            return jsonify(error="Sign in to view notifications."),401
        if not service.enabled():return jsonify(error="Notifications are not available yet."),503
        conn=connect()
        if conn is None:return jsonify(error="Unable to load notifications. Please try again."),503
        try:return operation(conn,user)
        except ValueError:return jsonify(error="Choose a valid notification request."),400
        except Error:
            conn.rollback()
            return jsonify(error="Unable to load notifications. Please try again."),503
        finally:conn.close()

    @app.get("/notifications")
    def notifications_list():
        def operation(conn,user):
            if set(request.args)-{"filter","before"} or any(len(request.args.getlist(k))!=1 for k in request.args):
                raise ValueError("Unsupported parameters")
            mode=request.args.get("filter","all")
            if mode not in ("all","unread"):raise ValueError("Unsupported filter")
            before=service.positive_id(request.args["before"]) if "before" in request.args else None
            conn.start_transaction(isolation_level="REPEATABLE READ",consistent_snapshot=True)
            return jsonify(service.page(conn,user,mode,before))
        return run(operation)

    @app.post("/notifications/mark-read")
    def notifications_mark_read():
        def operation(conn,user):
            if request.args or set(request.form)-{"notification_id","csrf_token"} or len(request.form.getlist("notification_id"))!=1:
                raise ValueError("Unsupported parameters")
            ident=service.positive_id(request.form["notification_id"])
            if not service.mark_read(conn,user,ident):
                conn.rollback();return jsonify(error="Notification unavailable."),404
            conn.commit()
            return jsonify(ok=True,unread_count=service.unread_count(conn,user))
        return run(operation)

    @app.post("/notifications/mark-all-read")
    def notifications_mark_all_read():
        def operation(conn,user):
            if request.args or set(request.form)-{"csrf_token"}:raise ValueError("Unsupported parameters")
            service.mark_all_read(conn,user);conn.commit()
            return jsonify(ok=True,unread_count=service.unread_count(conn,user))
        return run(operation)
