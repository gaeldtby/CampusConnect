import sqlite3
from functools import wraps

from flask import (Flask, g, render_template, request, redirect,
                   url_for, session, flash, abort)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = "changez-moi"  # à remplacer hors démo
DB = "campusconnect.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL CHECK(role IN ('etudiant','organisateur'))
);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  date TEXT NOT NULL,
  location TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  capacity INTEGER NOT NULL DEFAULT 50,
  organizer_id INTEGER NOT NULL REFERENCES users(id)
);
CREATE TABLE IF NOT EXISTS registrations (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id),
  event_id INTEGER NOT NULL REFERENCES events(id),
  UNIQUE(user_id, event_id)
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def login_required(role=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                flash("Veuillez vous connecter.")
                return redirect(url_for("login"))
            if role and session.get("role") != role:
                abort(403)
            return f(*args, **kwargs)
        return wrapper
    return decorator


def get_event(event_id):
    row = get_db().execute(
        "SELECT e.*, (SELECT COUNT(*) FROM registrations r "
        "WHERE r.event_id = e.id) AS taken FROM events e WHERE e.id = ?",
        (event_id,)).fetchone()
    if row is None:
        abort(404)
    return row


# ---------- Comptes (CCG6-5, CCG6-6) ----------
@app.route("/inscription", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        role = request.form.get("role", "etudiant")
        if not email or len(password) < 6:
            flash("E-mail requis et mot de passe d'au moins 6 caractères.")
        else:
            try:
                get_db().execute(
                    "INSERT INTO users (email, password_hash, role) VALUES (?,?,?)",
                    (email, generate_password_hash(password), role))
                get_db().commit()
                flash("Compte créé avec succès. Vous pouvez vous connecter.")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("Cette adresse e-mail est déjà utilisée.")
    return render_template("auth.html", mode="signup")


@app.route("/connexion", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = get_db().execute(
            "SELECT * FROM users WHERE email = ?",
            (request.form["email"].strip().lower(),)).fetchone()
        if user and check_password_hash(user["password_hash"],
                                        request.form["password"]):
            session.clear()
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            session["email"] = user["email"]
            return redirect(url_for("index"))
        flash("Identifiants incorrects.")
    return render_template("auth.html", mode="login")


@app.route("/deconnexion")
def logout():
    session.clear()
    return redirect(url_for("index"))


# ---------- Événements (CCG6-7, CCG6-9) ----------
@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    events = get_db().execute(
        "SELECT e.*, (SELECT COUNT(*) FROM registrations r "
        "WHERE r.event_id = e.id) AS taken FROM events e "
        "WHERE e.name LIKE ? ORDER BY e.date", (f"%{q}%",)).fetchall()
    return render_template("index.html", events=events, q=q)


@app.route("/evenements/<int:event_id>")
def event_detail(event_id):
    event = get_event(event_id)
    registered = False
    if session.get("role") == "etudiant":
        registered = get_db().execute(
            "SELECT 1 FROM registrations WHERE user_id=? AND event_id=?",
            (session["user_id"], event_id)).fetchone() is not None
    return render_template("event.html", event=event, registered=registered)


# ---------- Inscription à un événement (CCG6-10) ----------
@app.route("/evenements/<int:event_id>/inscrire", methods=["POST"])
@login_required("etudiant")
def join_event(event_id):
    event = get_event(event_id)
    if event["taken"] >= event["capacity"]:
        flash("Événement complet : l'inscription est refusée.")
    else:
        try:
            get_db().execute(
                "INSERT INTO registrations (user_id, event_id) VALUES (?,?)",
                (session["user_id"], event_id))
            get_db().commit()
            flash("Votre inscription est confirmée.")
        except sqlite3.IntegrityError:
            flash("Vous êtes déjà inscrit à cet événement.")
    return redirect(url_for("event_detail", event_id=event_id))


@app.route("/mes-inscriptions")
@login_required("etudiant")
def my_registrations():
    events = get_db().execute(
        "SELECT e.*, (SELECT COUNT(*) FROM registrations r2 "
        "WHERE r2.event_id = e.id) AS taken FROM events e "
        "JOIN registrations r ON r.event_id = e.id "
        "WHERE r.user_id = ? ORDER BY e.date", (session["user_id"],)).fetchall()
    return render_template("index.html", events=events, q="",
                           title="Mes inscriptions")


# ---------- Gestion des événements (CCG6-12, CCG6-13) ----------
def read_event_form():
    f = request.form
    try:
        capacity = int(f.get("capacity", 50))
    except ValueError:
        capacity = 0
    data = (f["name"].strip(), f["date"], f["location"].strip(),
            f.get("description", "").strip(), capacity)
    ok = all(data[:3]) and capacity > 0
    return data, ok


@app.route("/evenements/nouveau", methods=["GET", "POST"])
@login_required("organisateur")
def new_event():
    if request.method == "POST":
        data, ok = read_event_form()
        if ok:
            cur = get_db().execute(
                "INSERT INTO events (name,date,location,description,capacity,"
                "organizer_id) VALUES (?,?,?,?,?,?)",
                (*data, session["user_id"]))
            get_db().commit()
            flash("Événement publié.")
            return redirect(url_for("event_detail", event_id=cur.lastrowid))
        flash("Nom, date, lieu et capacité (> 0) sont obligatoires.")
    return render_template("event_form.html", event=None)


@app.route("/evenements/<int:event_id>/modifier", methods=["GET", "POST"])
@login_required("organisateur")
def edit_event(event_id):
    event = get_event(event_id)
    if event["organizer_id"] != session["user_id"]:
        abort(403)
    if request.method == "POST":
        data, ok = read_event_form()
        if ok:
            get_db().execute(
                "UPDATE events SET name=?, date=?, location=?, description=?, "
                "capacity=? WHERE id=?", (*data, event_id))
            get_db().commit()
            flash("Événement mis à jour.")
            return redirect(url_for("event_detail", event_id=event_id))
        flash("Nom, date, lieu et capacité (> 0) sont obligatoires.")
    return render_template("event_form.html", event=event)


if __name__ == "__main__":
    with app.app_context():
        get_db().executescript(SCHEMA)
    app.run(debug=True)