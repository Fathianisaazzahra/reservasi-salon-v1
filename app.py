import os
import sqlite3
import logging
from functools import wraps
from flask import (Flask, render_template, request, redirect,
                   session, abort, flash)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]          # dari env, bukan hard-code
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

DB = os.environ.get("DB_PATH", "data/data.db")
STATUS_VALID = {"Menunggu", "Dikonfirmasi", "Selesai", "Batal"}

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS reservasi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pelanggan TEXT NOT NULL, layanan TEXT NOT NULL,
            tanggal TEXT NOT NULL, jam TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Menunggu')""")
        c.execute("""CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL)""")
        for username, env_key, role in [("admin", "ADMIN_PASSWORD", "admin"),
                                        ("user1", "USER_PASSWORD", "user")]:
            c.execute("INSERT OR REPLACE INTO users VALUES (?, ?, ?)",
                      (username, generate_password_hash(os.environ[env_key]), role))

init_db()

def role_required(role=None):
    def deco(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if "user" not in session:
                return redirect("/login")
            if role and session.get("role") != role:
                logging.warning("ACCESS DENIED user=%s path=%s",
                                session.get("user"), request.path)
                abort(403)
            return f(*args, **kwargs)
        return wrapper
    return deco

@app.errorhandler(403)
def forbidden(e):
    return "<h1>ACCESS DENIED</h1><a href='/'>Kembali</a>", 403

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        row = db().execute("SELECT * FROM users WHERE username=?",
                           (username,)).fetchone()
        if row and check_password_hash(row["password_hash"], request.form["password"]):
            session.clear()
            session["user"], session["role"] = row["username"], row["role"]
            logging.info("LOGIN OK user=%s", username)
            return redirect("/")
        logging.warning("LOGIN FAILED user=%s", username)
        flash("Username atau password salah")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/")
@role_required()
def index():
    rows = db().execute("SELECT * FROM reservasi ORDER BY tanggal, jam").fetchall()
    return render_template("index.html", rows=rows)

@app.route("/admin")
@role_required("admin")
def admin():
    return "<h1>Halaman Admin</h1><a href='/'>Kembali</a>"

@app.route("/add", methods=["POST"])
@role_required("admin")
def add():
    with db() as c:
        c.execute("INSERT INTO reservasi (pelanggan, layanan, tanggal, jam) VALUES (?,?,?,?)",
                  (request.form["pelanggan"], request.form["layanan"],
                   request.form["tanggal"], request.form["jam"]))
    logging.info("RESERVASI ADDED by=%s", session["user"])
    return redirect("/")

@app.route("/status/<int:id>", methods=["POST"])
@role_required("admin")
def status(id):
    new_status = request.form["status"]
    if new_status not in STATUS_VALID:
        abort(400)
    with db() as c:
        c.execute("UPDATE reservasi SET status=? WHERE id=?", (new_status, id))
    logging.info("STATUS CHANGED id=%s by=%s", id, session["user"])
    return redirect("/")

@app.route("/delete/<int:id>", methods=["POST"])
@role_required("admin")
def delete(id):
    with db() as c:
        c.execute("DELETE FROM reservasi WHERE id=?", (id,))
    logging.info("RESERVASI DELETED id=%s by=%s", id, session["user"])
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)