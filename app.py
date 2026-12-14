import os
import sqlite3
from datetime import datetime
from functools import wraps
from flask import Flask, request, redirect, url_for, session, flash, render_template, abort

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(APP_DIR, "manager.db"))

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-this-secret")
APP_PASSWORD = os.environ.get("APP_PASSWORD", "")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, body TEXT NOT NULL, hashtags TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'Drafted',
            created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS reels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, script TEXT DEFAULT '', voice_status TEXT NOT NULL DEFAULT 'Not created',
            video_status TEXT NOT NULL DEFAULT 'Not created', status TEXT NOT NULL DEFAULT 'Drafted',
            created_at TEXT NOT NULL
        )""")

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("authenticated"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.before_request
def ensure_db():
    init_db()

@app.route("/health")
def health():
    return {"status": "ok", "app": "Facebook AI Manager"}

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if not APP_PASSWORD:
            flash("पहले Render Environment में APP_PASSWORD सेट करें।", "error")
        elif request.form.get("password", "") == APP_PASSWORD:
            session["authenticated"] = True
            return redirect(url_for("dashboard"))
        else:
            flash("पासवर्ड सही नहीं है।", "error")
    return render_template("login.html", configured=bool(APP_PASSWORD))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/")
@login_required
def dashboard():
    with db() as conn:
        posts = conn.execute("SELECT * FROM posts ORDER BY id DESC LIMIT 5").fetchall()
        reels = conn.execute("SELECT * FROM reels ORDER BY id DESC LIMIT 5").fetchall()
        post_count = conn.execute("SELECT COUNT(*) FROM posts").fetchone()[0]
        reel_count = conn.execute("SELECT COUNT(*) FROM reels").fetchone()[0]
    return render_template("dashboard.html", posts=posts, reels=reels,
                           post_count=post_count, reel_count=reel_count)

@app.route("/posts", methods=["GET", "POST"])
@login_required
def posts():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "").strip()
        hashtags = request.form.get("hashtags", "").strip()
        if not title or not body:
            flash("शीर्षक और पोस्ट का टेक्स्ट भरना ज़रूरी है।", "error")
        else:
            with db() as conn:
                conn.execute("INSERT INTO posts(title, body, hashtags, status, created_at) VALUES(?,?,?,?,?)",
                             (title, body, hashtags, "Drafted", datetime.utcnow().isoformat(timespec="seconds")))
            flash("पोस्ट ड्राफ्ट सेव हो गया। अभी Facebook पर प्रकाशित नहीं हुआ है।", "success")
            return redirect(url_for("posts"))
    with db() as conn:
        items = conn.execute("SELECT * FROM posts ORDER BY id DESC").fetchall()
    return render_template("posts.html", items=items)

@app.route("/posts/<int:item_id>/status", methods=["POST"])
@login_required
def post_status(item_id):
    status = request.form.get("status", "Drafted")
    if status not in ("Drafted", "Ready for review", "Published"):
        abort(400)
    with db() as conn:
        conn.execute("UPDATE posts SET status=? WHERE id=?", (status, item_id))
    flash("पोस्ट की स्थिति अपडेट हुई।", "success")
    return redirect(url_for("posts"))

@app.route("/reels", methods=["GET", "POST"])
@login_required
def reels():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        script = request.form.get("script", "").strip()
        if not title:
            flash("Reel का नाम भरें।", "error")
        else:
            with db() as conn:
                conn.execute("INSERT INTO reels(title, script, created_at) VALUES(?,?,?)",
                             (title, script, datetime.utcnow().isoformat(timespec="seconds")))
            flash("Reel प्रोजेक्ट सेव हुआ। आवाज़ और वीडियो अभी अलग से बनाने होंगे।", "success")
            return redirect(url_for("reels"))
    with db() as conn:
        items = conn.execute("SELECT * FROM reels ORDER BY id DESC").fetchall()
    return render_template("reels.html", items=items)

@app.route("/reels/<int:item_id>/update", methods=["POST"])
@login_required
def reel_update(item_id):
    voice = request.form.get("voice_status", "Not created")
    video = request.form.get("video_status", "Not created")
    status = request.form.get("status", "Drafted")
    allowed_voice = ("Not created", "Generated", "Audio checked")
    allowed_video = ("Not created", "Generated", "Edited", "Exported", "Ready for review")
    allowed_status = ("Drafted", "Ready for review", "Published")
    if voice not in allowed_voice or video not in allowed_video or status not in allowed_status:
        abort(400)
    with db() as conn:
        conn.execute("UPDATE reels SET voice_status=?, video_status=?, status=? WHERE id=?",
                     (voice, video, status, item_id))
    flash("Reel की स्थिति अपडेट हुई।", "success")
    return redirect(url_for("reels"))

@app.route("/settings")
@login_required
def settings():
    return render_template("settings.html",
        ai_configured=bool(os.environ.get("OPENAI_API_KEY")),
        tts_configured=bool(os.environ.get("TTS_API_KEY")),
        facebook_configured=bool(os.environ.get("FACEBOOK_PAGE_ACCESS_TOKEN") and os.environ.get("FACEBOOK_PAGE_ID")))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
