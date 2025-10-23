import os, secrets, hashlib
from cs50 import SQL
from flask import Flask, render_template, request, redirect, session, flash, make_response, url_for, jsonify
from flask_session import Session
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta

# --------------------- App setup ---------------------
app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", secrets.token_hex(16))
Session(app)

db = SQL("sqlite:///pontes.db")

@app.after_request
def no_cache(resp):
    resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    resp.headers["Pragma"] = "no-cache"
    resp.headers["Expires"] = 0
    return resp

# --------------------- DB bootstrap ---------------------
def ensure_schema():
    db.execute("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          username TEXT NOT NULL UNIQUE,
          hash TEXT NOT NULL,
          timezone TEXT
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS entries(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER NOT NULL,
          mood INTEGER NOT NULL,
          energy INTEGER NOT NULL,
          note TEXT,
          tags TEXT,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS phrases(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          situation TEXT,
          en TEXT,
          pt TEXT
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS share_tokens(
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          user_id INTEGER NOT NULL,
          token TEXT NOT NULL UNIQUE,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          expires_at DATETIME,
          is_active INTEGER DEFAULT 1,
          FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

ensure_schema()

# --------------------- Helpers ---------------------
from functools import wraps

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return redirect("/login")
        return fn(*args, **kwargs)
    return wrapped

def hsl_by_mood_energy(mood, energy):
    # Paleta simples, previsível e acessível
    hue = 40 * max(1, min(5, int(mood)))             # 40..200
    sat = 40 + max(1, min(5, int(energy))) * 10      # 50..90
    return hue, sat

# --------------------- Rotas de Auth ---------------------
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        confirm  = request.form.get("confirm") or ""
        if not username or not password or not confirm:
            flash("Preencha usuário, senha e confirmação.")
            return render_template("register.html")
        if password != confirm:
            flash("As senhas não coincidem.")
            return render_template("register.html")
        try:
            db.execute("INSERT INTO users (username, hash) VALUES (?, ?)",
                       username, generate_password_hash(password))
        except Exception:
            flash("Usuário já existe.")
            return render_template("register.html")
        flash("Conta criada! Faça login.")
        return redirect("/login")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    session.clear()
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], password):
            flash("Credenciais inválidas.")
            return render_template("login.html")
        session["user_id"] = rows[0]["id"]
        session["username"] = rows[0]["username"]
        return redirect("/dashboard")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# --------------------- Core ---------------------
@app.route("/")
def index():
    if session.get("user_id"):
        return redirect("/dashboard")
    return redirect("/login")

@app.route("/checkin", methods=["GET","POST"])
@login_required
def checkin():
    if request.method == "POST":
        try:
            mood = int(request.form.get("mood") or 3)
            energy = int(request.form.get("energy") or 3)
        except ValueError:
            flash("Valores inválidos para humor/energia.")
            return render_template("checkin.html")
        note = (request.form.get("note") or "").strip()
        tags = (request.form.get("tags") or "").strip()
        db.execute(
            "INSERT INTO entries (user_id, mood, energy, note, tags) VALUES (?, ?, ?, ?, ?)",
            session["user_id"], mood, energy, note, tags
        )
        flash("Check-in salvo. Sua mandala foi criada!")
        return redirect("/dashboard")
    return render_template("checkin.html")

@app.route("/dashboard")
@login_required
def dashboard():
    entries = db.execute("""
        SELECT id, mood, energy, note, created_at
        FROM entries
        WHERE user_id = ?
        ORDER BY datetime(created_at) DESC
        LIMIT 60
    """, session["user_id"])

    # Dados para o Chart.js
    labels = [e["created_at"] for e in reversed(entries)]
    series_mood = [e["mood"] for e in reversed(entries)]
    series_energy = [e["energy"] for e in reversed(entries)]

    # Link de compartilhamento ativo (se existir e não expirado)
    active_share = db.execute("""
        SELECT token, expires_at FROM share_tokens
        WHERE user_id = ? AND is_active = 1
        ORDER BY datetime(created_at) DESC LIMIT 1
    """, session["user_id"])
    share_url = None
    expires_at = None
    if active_share:
        token = active_share[0]["token"]
        share_url = url_for("share_safe", token=token, _external=True)
        expires_at = active_share[0]["expires_at"]

    return render_template("dashboard.html",
                           entries=entries,
                           labels=labels,
                           series_mood=series_mood,
                           series_energy=series_energy,
                           share_url=share_url,
                           expires_at=expires_at)

@app.route("/entry/<int:entry_id>")
@login_required
def entry(entry_id):
    row = db.execute("SELECT * FROM entries WHERE id = ? AND user_id = ?",
                     entry_id, session["user_id"])
    if not row:
        flash("Entrada não encontrada.")
        return redirect("/dashboard")
    e = row[0]
    return render_template("entry.html", e=e)

# --------------------- Mandala SVG ---------------------
@app.route("/mandala/<int:entry_id>.svg")
@login_required
def mandala(entry_id):
    row = db.execute("SELECT * FROM entries WHERE id=? AND user_id=?", entry_id, session["user_id"])
    if not row:
        return ("", 404)
    e = row[0]
    # Hash determinístico a partir do conteúdo + data
    base = f"{e['note'] or ''}|{e['tags'] or ''}|{e['created_at']}"
    seed = hashlib.sha256(base.encode()).hexdigest()
    petals = 8 + (int(seed[0:2], 16) % 8)         # 8–15
    base_r = 30 + (int(seed[2:4], 16) % 20)       # 30–49
    jitter  = (int(seed[4:6], 16) % 12)           # 0–11
    hue, sat = hsl_by_mood_energy(e["mood"], e["energy"])

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-110 -110 220 220" role="img" aria-label="Mandala do dia">']
    svg.append(f'<rect x="-110" y="-110" width="220" height="220" fill="hsl({hue}, {sat}%, 12%)"/>')
    # Círculo central
    svg.append(f'<circle cx="0" cy="0" r="18" fill="hsl({hue}, {sat}%, 55%)" />')
    # Pétalas em simetria radial
    for k in range(petals):
        angle = (360/petals) * k
        r = base_r + ((k*jitter) % 18)
        rad = 8 + (k % 6)
        svg.append(
            f'<g transform="rotate({angle})">'
            f'  <circle cx="{r}" cy="0" r="{rad}" fill="hsl({hue}, {sat}%, {45 + (k%5)*5}%)" />'
            f'</g>'
        )
    svg.append("</svg>")
    resp = make_response("\n".join(svg))
    resp.headers["Content-Type"] = "image/svg+xml"
    return resp

# --------------------- Frases PT-EN (com filtro) ---------------------
@app.route("/phrases")
@login_required
def phrases():
    sit = (request.args.get("sit") or "").strip()
    if not sit:
        # listar situações distintas
        situations = db.execute("SELECT DISTINCT situation FROM phrases ORDER BY situation")
        return render_template("phrases.html", situations=situations, phrases=None, current_sit=None)
    else:
        rows = db.execute("SELECT en, pt FROM phrases WHERE situation = ? ORDER BY id DESC", sit)
        situations = db.execute("SELECT DISTINCT situation FROM phrases ORDER BY situation")
        return render_template("phrases.html", situations=situations, phrases=rows, current_sit=sit)

# --------------------- Compartilhamento Seguro ---------------------
@app.route("/share/create", methods=["POST"])
@login_required
def share_create():
    # Invalida tokens antigos (opcional: manter só 1 ativo)
    db.execute("UPDATE share_tokens SET is_active = 0 WHERE user_id = ?", session["user_id"])
    token = secrets.token_urlsafe(16)
    days = int(request.form.get("days") or 7)
    expires_at = (datetime.utcnow() + timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    db.execute("INSERT INTO share_tokens (user_id, token, expires_at, is_active) VALUES (?, ?, ?, 1)",
               session["user_id"], token, expires_at)
    flash("Link seguro criado!")
    return redirect("/dashboard")

@app.route("/share/safe/<token>")
def share_safe(token):
    # valida token
    rows = db.execute("""
        SELECT user_id, expires_at, is_active FROM share_tokens
        WHERE token = ?
        ORDER BY datetime(created_at) DESC LIMIT 1
    """, token)
    if not rows:
        return render_template("share_safe.html", invalid=True)
    st = rows[0]
    if st["is_active"] != 1:
        return render_template("share_safe.html", invalid=True)
    # expiração
    if st["expires_at"]:
        try:
            if datetime.utcnow() > datetime.strptime(st["expires_at"], "%Y-%m-%d %H:%M:%S"):
                return render_template("share_safe.html", expired=True)
        except Exception:
            pass
    # pega última entrada do usuário
    last_entry = db.execute("""
        SELECT mood, energy, created_at
        FROM entries
        WHERE user_id = ?
        ORDER BY datetime(created_at) DESC LIMIT 1
    """, st["user_id"])
    if not last_entry:
        return render_template("share_safe.html", empty=True)
    e = last_entry[0]
    # Não exibimos nome / nota — apenas um cartão-resumo gentil
    return render_template("share_safe.html", summary=e, invalid=False)

# --------------------- Run ---------------------
if __name__ == "__main__":
    # Para rodar com: python app.py  (alternativa ao flask run)
    app.run(debug=True)
