from flask import Flask, render_template, request, redirect, session
import requests

app = Flask(__name__)
app.secret_key = "finance_ai_secret"

# ================= USER LOGIN =================
USER = {"username": "admin", "password": "1234"}

# ================= DATABASE SEDERHANA =================
expenses = []
savings_goals = []

OPENROUTER_API_KEY = "ISI_API_KAMU"


# ================= LOGIN =================
@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == USER["username"] and password == USER["password"]:
            session["user"] = username
            return redirect("/")
        else:
            error = "Login gagal!"

    return render_template("login.html", error=error)


# ================= LOGOUT =================
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


# ================= DASHBOARD =================
@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login")

    labels = [e["item"] for e in expenses]
    values = [e["amount"] for e in expenses]

    return render_template(
        "index.html",
        user=session["user"],
        expenses=expenses,
        labels=labels,
        values=values,
        total_expense=sum(values),
        savings_goals=savings_goals
    )


# ================= BUDGET =================
@app.route("/budget", methods=["POST"])
def budget():
    income = float(request.form["income"])

    kebutuhan = income * 0.5
    keinginan = income * 0.3
    tabungan = income * 0.2

    total_expense = sum(e["amount"] for e in expenses)
    sisa = income - total_expense

    if sisa < 0:
        status = "⚠ Uang minus!"
    elif sisa < income * 0.2:
        status = "⚠ Sisa uang sedikit"
    else:
        status = "✅ Keuangan sehat"

    labels = [e["item"] for e in expenses]
    values = [e["amount"] for e in expenses]

    return render_template(
        "index.html",
        income=income,
        kebutuhan=kebutuhan,
        keinginan=keinginan,
        tabungan=tabungan,
        sisa=sisa,
        status=status,
        expenses=expenses,
        labels=labels,
        values=values,
        total_expense=total_expense,
        user=session.get("user"),
        savings_goals=savings_goals
    )


# ================= EXPENSE =================
@app.route("/expense", methods=["POST"])
def expense():
    item = request.form["item"]
    amount = float(request.form["amount"])

    expenses.append({"item": item, "amount": amount})

    return redirect("/")


# ================= SAVINGS GOAL (5.1) =================
@app.route("/savings", methods=["POST"])
def savings():
    goal = request.form["goal"]
    target = float(request.form["target"])
    months = int(request.form["months"])

    per_month = target / months

    savings_goals.append({
        "goal": goal,
        "target": target,
        "months": months,
        "per_month": per_month
    })

    labels = [e["item"] for e in expenses]
    values = [e["amount"] for e in expenses]

    return render_template(
        "index.html",
        user=session.get("user"),
        expenses=expenses,
        labels=labels,
        values=values,
        total_expense=sum(values),
        savings_goals=savings_goals
    )


# ================= CHATBOT =================
@app.route("/chatbot", methods=["POST"])
def chatbot():
    msg = request.form["message"]

    if "hemat" in msg.lower():
        response = "💡 Tips hemat: bedakan kebutuhan dan keinginan"
    elif "investasi" in msg.lower():
        response = "📈 Mulai dari reksadana pasar uang"
    elif "utang" in msg.lower():
        response = "⚠ Prioritaskan utang bunga tinggi dulu"
    elif "budget" in msg.lower():
        response = "📊 Gunakan aturan 50/30/20"
    else:
        response = "🤖 Saya siap bantu keuangan kamu!"

    return render_template(
        "index.html",
        response=response,
        user=session.get("user"),
        expenses=expenses,
        labels=[e["item"] for e in expenses],
        values=[e["amount"] for e in expenses],
        total_expense=sum(e["amount"] for e in expenses),
        savings_goals=savings_goals
    )


# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)