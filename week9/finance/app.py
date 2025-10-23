import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""

    # Ações do usuário (apenas as com saldo positivo)
    stocks = db.execute(
        """
        SELECT symbol, SUM(shares) AS shares
        FROM transactions
        WHERE user_id = :user_id
        GROUP BY symbol
        HAVING shares > 0
        """,
        user_id=session["user_id"]
    )

    # Saldo em caixa
    cash = db.execute(
        "SELECT cash FROM users WHERE id = :user_id",
        user_id=session["user_id"]
    )[0]["cash"]

    # Enriquecer lista com nome, preço atual e valor por posição
    holdings_total = 0
    for s in stocks:
        quote = lookup(s["symbol"])
        if not quote:
            # Se der erro de API para um símbolo, trate graciosamente
            s["name"] = s["symbol"]
            s["price"] = 0.0
            s["value"] = 0.0
            continue

        s["name"] = quote["name"]
        s["price"] = quote["price"]
        s["value"] = round(s["price"] * s["shares"], 2)
        holdings_total += s["value"]

    grand_total = cash + holdings_total

    # Você pode formatar no template com |usd, mas se preferir já enviar formatado:
    return render_template(
        "index.html",
        stocks=stocks,
        cash=usd(cash),
        holdings_total=usd(holdings_total),
        grand_total=usd(grand_total)
    )


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""
    if request.method == "POST":
        symbol = request.form.get("symbol")
        shares = request.form.get("shares")

        # Validações
        if not symbol:
            return apology("Symbol is required", 400)
        symbol = symbol.upper()

        if not shares or not shares.isdigit() or int(shares) <= 0:
            return apology("Must be a positive number of shares", 400)

        shares = int(shares)

        quote = lookup(symbol)
        if quote is None:
            return apology("Symbol not found", 400)

        price = quote["price"]
        total_cost = shares * price

        # Saldo atual
        cash = db.execute(
            "SELECT cash FROM users WHERE id = :user_id",
            user_id=session["user_id"]
        )[0]["cash"]

        if cash < total_cost:
            return apology("You don't have enough cash", 400)

        # Debita o caixa
        db.execute(
            "UPDATE users SET cash = cash - :amount WHERE id = :user_id",
            amount=total_cost,
            user_id=session["user_id"]
        )

        # Registra a transação (shares positivo)
        db.execute(
            """
            INSERT INTO transactions (user_id, symbol, shares, price)
            VALUES (:user_id, :symbol, :shares, :price)
            """,
            user_id=session["user_id"],
            symbol=symbol,
            shares=shares,
            price=price
        )

        flash(f"Bought {shares} shares of {symbol} for {usd(total_cost)}!")
        return redirect("/")
    else:
        return render_template("buy.html")


@app.route("/history")
@login_required
def history():
    """Show history of transactions"""
    transactions = db.execute(
        """
        SELECT symbol, shares, price, timestamp
        FROM transactions
        WHERE user_id = :user_id
        ORDER BY timestamp DESC
        """,
        user_id=session["user_id"]
    )
    # OBS: se sua coluna de data tiver outro nome (ex.: 'time'), troque no SELECT e ORDER BY.
    return render_template("history.html", transactions=transactions)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""
    session.clear()

    if request.method == "POST":
        if not request.form.get("username"):
            return apology("must provide username", 403)

        if not request.form.get("password"):
            return apology("must provide password", 403)

        rows = db.execute(
            "SELECT * FROM users WHERE username = ?",
            request.form.get("username")
        )

        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        session["user_id"] = rows[0]["id"]
        return redirect("/")
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""
    session.clear()
    return redirect("/")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote."""
    if request.method == "POST":
        symbol = request.form.get("symbol")
        if not symbol:
            return apology("Symbol is required", 400)

        symbol = symbol.upper()
        quote = lookup(symbol)   # mantido como 'quote' conforme seu pedido

        if not quote:
            return apology("Invalid symbol", 400)

        return render_template("quoted.html", quote=quote)

    # GET
    return render_template("quote.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    session.clear()

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username:
            return apology("Username is required", 400)
        if not password:
            return apology("Password is required", 400)
        if not confirmation:
            return apology("You must confirm your password", 400)
        if password != confirmation:
            return apology("Passwords do not match", 400)

        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        if len(rows) != 0:
            return apology("Username already exists", 400)

        db.execute(
            "INSERT INTO users (username, hash) VALUES (?, ?)",
            username,
            generate_password_hash(password),
        )

        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        session["user_id"] = rows[0]["id"]
        return redirect("/")
    else:
        return render_template("register.html")


@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""

    # Símbolos que o usuário possui (saldo > 0) – úteis para o <select>
    stocks = db.execute(
        """
        SELECT symbol, SUM(shares) AS shares
        FROM transactions
        WHERE user_id = :user_id
        GROUP BY symbol
        HAVING shares > 0
        """,
        user_id=session["user_id"]
    )

    if request.method == "POST":
        symbol = request.form.get("symbol")
        shares = request.form.get("shares")

        if not symbol:
            return apology("Symbol is required", 400)
        symbol = symbol.upper()

        if not shares or not shares.isdigit() or int(shares) <= 0:
            return apology("Must be a positive number of shares", 400)

        shares = int(shares)

        # Verifica se o usuário tem ações suficientes desse símbolo
        owned = {s["symbol"]: s["shares"] for s in stocks}
        if symbol not in owned or owned[symbol] < shares:
            return apology("You don't have enough shares", 400)

        quote = lookup(symbol)
        if quote is None:
            return apology("Symbol not found", 400)

        price = quote["price"]
        total_sale = shares * price

        # Credita o caixa
        db.execute(
            "UPDATE users SET cash = cash + :amount WHERE id = :user_id",
            amount=total_sale,
            user_id=session["user_id"]
        )

        # Registra transação com shares NEGATIVO
        db.execute(
            """
            INSERT INTO transactions (user_id, symbol, shares, price)
            VALUES (:user_id, :symbol, :shares, :price)
            """,
            user_id=session["user_id"],
            symbol=symbol,
            shares=-shares,
            price=price
        )

        flash(f"Sold {shares} shares of {symbol} for {usd(total_sale)}!")
        return redirect("/")

    # GET: renderiza formulário com a lista de símbolos disponíveis
    return render_template("sell.html", stocks=stocks)
