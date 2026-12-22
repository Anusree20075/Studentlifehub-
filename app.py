"""Student Life Hub: run with `python app.py`, then open http://127.0.0.1:5000"""
import os
import sqlite3
from datetime import date

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for
from werkzeug.exceptions import HTTPException

from config import Config, load_secret_key
from database import db
from routes import finance, profile, study
from routes.common import ApiError, api, current_student, ok

PAGES = {  # url: (template, module, title)
    "/home": ("home.html", "home", "Home"),
    "/finance": ("finance_dashboard.html", "finance", "Finance Dashboard"),
    "/finance/transactions": ("finance_transactions.html", "finance", "Transaction History"),
    "/finance/budget": ("finance_budget.html", "finance", "Budget Management"),
    "/finance/analytics": ("finance_analytics.html", "finance", "Finance Analytics"),
    "/finance/calendar": ("finance_calendar.html", "finance", "Expense Calendar"),
    "/study": ("study_day.html", "study", "My Study Day"),
    "/study/progress": ("study_progress.html", "study", "My Progress"),
    "/study/timer": ("study_timer.html", "study", "Focus Timer"),
    "/study/timetable": ("study_timetable.html", "study", "Timetable"),
    "/study/exams": ("study_exams.html", "study", "Exam Planner"),
    "/study/subjects": ("study_subjects.html", "study", "Subjects and Chapters"),
    "/study/calendar": ("study_calendar.html", "study", "Study Calendar"),
    "/notifications": ("notifications.html", "home", "Notifications"),
    "/profile": ("profile.html", "home", "Profile"),
    "/settings": ("settings.html", "home", "Settings"),
}


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(overrides or {})
    app.config["SECRET_KEY"] = load_secret_key(app.config["INSTANCE_DIR"])
    db.init_app(app)
    for blueprint in (profile.bp, finance.bp, study.bp):
        app.register_blueprint(blueprint)

    @app.before_request
    def block_cross_site_writes():
        # Other websites cannot set a custom header without a CORS preflight, which we never allow.
        if request.path.startswith("/api/") and request.method != "GET":
            if request.headers.get("X-Requested-With") != "StudentLifeHub":
                abort(403)

    @app.context_processor
    def inject():
        return {"student": current_student(), "degrees": profile.DEGREES,
                "today": date.today()}

    @app.get("/")
    def index():
        if current_student():
            return redirect(url_for("page_home"))
        return render_template("registration.html",
                               profiles=db.query("SELECT id,name,avatar,avatar_style,level FROM students ORDER BY id"))

    def make_page(template, module, title):
        def view():
            if not current_student():
                return redirect(url_for("index"))
            return render_template(template, module=module, title=title)
        return view

    for path, spec in PAGES.items():
        endpoint = "page_" + path.strip("/").replace("/", "_")
        app.add_url_rule(path, endpoint, make_page(*spec))

    @app.get("/api/notifications")
    @api
    def notifications():
        student = current_student()["id"]
        study.sync_study_notifications()
        finance.sync_budget_alerts()
        items = db.query("SELECT * FROM notifications WHERE student_id=? ORDER BY id DESC LIMIT 100",
                         (student,))
        unread = db.one("SELECT COUNT(*) AS n FROM notifications WHERE student_id=? AND is_read=0",
                        (student,))["n"]
        return ok(items=items, unread=unread)

    @app.post("/api/notifications/popped")
    @api
    def mark_popped():
        db.execute("UPDATE notifications SET popped=1 WHERE student_id=?", (current_student()["id"],))
        return ok()

    @app.post("/api/notifications/read")
    @api
    def mark_read():
        data = request.get_json(silent=True) or {}
        sql, args = "UPDATE notifications SET is_read=1 WHERE student_id=?", [current_student()["id"]]
        if isinstance(data.get("id"), int):
            sql, args = sql + " AND id=?", args + [data["id"]]
        db.execute(sql, args)
        return ok()

    @app.errorhandler(ApiError)
    def api_error(error):
        return jsonify(ok=False, error=error.message), error.status

    @app.errorhandler(sqlite3.Error)
    def database_error(error):
        app.logger.exception(error)
        return jsonify(ok=False, error="The database could not complete that. Please try again."), 500

    @app.errorhandler(HTTPException)
    def http_error(error):
        if request.path.startswith("/api/"):
            return jsonify(ok=False, error=error.description), error.code
        return render_template("error.html", error=error), error.code

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)),
                     debug=os.environ.get("FLASK_DEBUG") == "1")
