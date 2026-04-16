import sqlite3
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user,
    current_user,
)

# 1️⃣ FIRST create app
app = Flask(__name__)

# 2️⃣ THEN secret key
app.secret_key = "secretkey123"

# 3️⃣ THEN login manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# ---------------- USER DB (simple demo) ----------------
users = {"admin": {"password": "admin123"}}


class User(UserMixin):
    def __init__(self, id):
        self.id = id


@login_manager.user_loader
def load_user(user_id):
    return User(user_id)


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username in users and users[username]["password"] == password:
            user = User(username)
            login_user(user)
            return redirect(url_for("home"))
        else:
            return "Invalid username or password ❌"

    return render_template("login.html")


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("login"))


# ---------------- HOME ----------------
@app.route("/")
@login_required
def home():
    chats = get_chat_history(current_user.id)
    return render_template("index.html", chats=chats)


# ---------------- CHAT ----------------


def chatbot_response(msg):
    msg = msg.lower()

    # greetings
    if any(word in msg for word in ["hi", "hello", "hey"]):
        return "Hello 👋 How can I help you today?"

    # name
    elif "name" in msg:
        return "I am your AI Chatbot 🤖 built using Flask"

    # job / project
    elif "job" in msg:
        return "You can track job applications using your Job Tracker system 💼"

    # help
    elif "help" in msg:
        return "I can answer basic questions like greeting, name, and job info 😊"

    # time
    elif "time" in msg:
        import datetime

        return "Current time is: " + str(datetime.datetime.now().strftime("%H:%M:%S"))

    # bye
    elif any(word in msg for word in ["bye", "goodbye"]):
        return "Goodbye 👋 Have a great day!"

    # default smart fallback
    else:
        return "I'm still learning 🤖 Try asking something simple like hello, name, job, or help."


@app.route("/chat", methods=["POST"])
@login_required
def chat():
    user_msg = request.json["message"]
    bot_reply = chatbot_response(user_msg)

    conn = sqlite3.connect("chat.db")
    c = conn.cursor()

    c.execute(
        "INSERT INTO chats (username, user, bot) VALUES (?, ?, ?)",
        (current_user.id, user_msg, bot_reply),
    )

    conn.commit()
    conn.close()

    return jsonify({"reply": bot_reply})


def init_db():
    conn = sqlite3.connect("chat.db")
    c = conn.cursor()
    c.execute(
        """CREATE TABLE IF NOT EXISTS chats
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT,
                  user TEXT,
                  bot TEXT)"""
    )
    conn.commit()
    conn.close()


def get_chat_history(username):
    conn = sqlite3.connect("chat.db")
    c = conn.cursor()

    c.execute("SELECT user, bot FROM chats WHERE username = ?", (username,))
    data = c.fetchall()

    conn.close()
    return data


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=10000)
