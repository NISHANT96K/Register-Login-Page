import os
import sqlite3
from flask import Flask, render_template,session, request, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()
     
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-key")

def init_db():
    conn = sqlite3.connect("database.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def home():
    return "Hello!!"

@app.route("/about")
def about():
    return "This is About Page"

@app.route("/login", methods = ["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")

        try:
            result = conn.execute(
                "SELECT * FROM users WHERE username = ?", (username, )
            )
            user = result.fetchone()

        finally:
            conn.close()

        if user and check_password_hash(user[2], password):
            session["user_id"] = user[0]
            session["username"] = user[1]
            return redirect(url_for("dashboard"))
        flash("Wrong username or password")

    return render_template("login.html") 



@app.route("/register", methods = ["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = sqlite3.connect("database.db")
        try:
            hashed  = generate_password_hash(password)
            conn.execute("INSERT INTO users (username, password) VALUES (?,?)", (username, hashed))
            conn.commit()
        except sqlite3.IntegrityError:
            flash("User already Exist!")
            return redirect(url_for("register"))
        finally:
            conn.close()

        flash("Account Created, Now log in.")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session: #is the wristband missing?
        return redirect(url_for("login")) #yes : stop here and send them  to login page

    # return f"Welcome, {session['username']}!" #no : greet them 
    return render_template("dashboard.html")


@app.route("/whoami")
def whoami():
    return f"Logged in as {session.get('username')}"

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    init_db()
    app.run(debug = True)
