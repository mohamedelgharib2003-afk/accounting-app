from flask import Flask, render_template, request, redirect, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "secret123"

# ---------- قاعدة البيانات ----------
def get_db():
    return sqlite3.connect("database.db")

# ---------- الصفحة الرئيسية ----------
@app.route("/")
def home():
    if "user_id" in session:
        return redirect("/dashboard")
    return """
    <h2>مرحبا 👋</h2>
    <a href="/register">تسجيل مستخدم جديد</a><br><br>
    <a href="/login">تسجيل الدخول</a>
    """

# ---------- تسجيل مستخدم ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        db = get_db()
        db.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )
        db.commit()
        db.close()

        return redirect("/login")

    return render_template("register.html")

# ---------- تسجيل الدخول ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        user = db.execute(
            "SELECT id, password FROM users WHERE username=?",
            (username,)
        ).fetchone()
        db.close()

        if user and check_password_hash(user[1], password):
            session["user_id"] = user[0]
            return redirect("/dashboard")

        return "<h3>المعلومات خاطئة ❌</h3><a href='/login'>رجوع</a>"

    return render_template("login.html")

# ---------- تسجيل خروج ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ---------- لوحة المحاسبة ----------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    user_id = session["user_id"]
    db = get_db()

    income_total = db.execute(
        "SELECT SUM(amount) FROM income WHERE user_id=?",
        (user_id,)
    ).fetchone()[0] or 0

    expense_total = db.execute(
        "SELECT SUM(amount) FROM expenses WHERE user_id=?",
        (user_id,)
    ).fetchone()[0] or 0

    income_list = db.execute(
        "SELECT id, amount, created_at FROM income WHERE user_id=? ORDER BY created_at DESC",
        (user_id,)
    ).fetchall()

    expense_list = db.execute(
        "SELECT id, amount, created_at FROM expenses WHERE user_id=? ORDER BY created_at DESC",
        (user_id,)
    ).fetchall()

    db.close()

    return render_template(
        "dashboard.html",
        income=income_total,
        expenses=expense_total,
        balance=income_total - expense_total,
        income_list=income_list,
        expense_list=expense_list
    )

# ---------- إضافة دخل ----------
@app.route("/add-income", methods=["POST"])
def add_income():
    if "user_id" not in session:
        return redirect("/login")

    amount = request.form["amount"]
    db = get_db()
    db.execute(
        "INSERT INTO income (user_id, amount) VALUES (?, ?)",
        (session["user_id"], amount)
    )
    db.commit()
    db.close()

    return redirect("/dashboard")

# ---------- إضافة مصروف ----------
@app.route("/add-expense", methods=["POST"])
def add_expense():
    if "user_id" not in session:
        return redirect("/login")

    amount = request.form["amount"]
    db = get_db()
    db.execute(
        "INSERT INTO expenses (user_id, amount) VALUES (?, ?)",
        (session["user_id"], amount)
    )
    db.commit()
    db.close()

    return redirect("/dashboard")

# ---------- حذف دخل ----------
@app.route("/delete-income/<int:id>")
def delete_income(id):
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()
    db.execute(
        "DELETE FROM income WHERE id=? AND user_id=?",
        (id, session["user_id"])
    )
    db.commit()
    db.close()

    return redirect("/dashboard")

# ---------- حذف مصروف ----------
@app.route("/delete-expense/<int:id>")
def delete_expense(id):
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()
    db.execute(
        "DELETE FROM expenses WHERE id=? AND user_id=?",
        (id, session["user_id"])
    )
    db.commit()
    db.close()

    return redirect("/dashboard")

# ---------- تشغيل ----------
if __name__ == "__main__":
    app.run()
