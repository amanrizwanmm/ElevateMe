from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = "elevateme_development_secret_key"

DATABASE = "database.db"


# DATABASE CONNECTION
def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# CREATE DATABASE TABLES
def create_tables():
    connection = get_db()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            personality TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    connection.commit()
    connection.close()


# LOGIN PROTECTION
def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.")
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


# QUIZ QUESTIONS
questions = [
    {
        "question": "What do you enjoy doing in your free time?",
        "options": [
            ("Creating something new", "Creative Thinker"),
            ("Planning my goals", "Strategic Planner"),
            ("Exploring new places", "Explorer"),
            ("Spending time with people", "Social Connector")
        ]
    },
    {
        "question": "How do you approach a challenge?",
        "options": [
            ("Think of an unusual solution", "Creative Thinker"),
            ("Analyse the situation", "Strategic Planner"),
            ("Try different approaches", "Explorer"),
            ("Discuss it with others", "Social Connector")
        ]
    },
    {
        "question": "Which environment do you prefer?",
        "options": [
            ("A space to create", "Creative Thinker"),
            ("An organised environment", "Strategic Planner"),
            ("A place full of new experiences", "Explorer"),
            ("A lively place with people", "Social Connector")
        ]
    },
    {
        "question": "What motivates you most?",
        "options": [
            ("Expressing my ideas", "Creative Thinker"),
            ("Achieving my goals", "Strategic Planner"),
            ("Discovering something new", "Explorer"),
            ("Building relationships", "Social Connector")
        ]
    },
    {
        "question": "How do you make decisions?",
        "options": [
            ("Trust my ideas", "Creative Thinker"),
            ("Compare facts", "Strategic Planner"),
            ("Take a chance", "Explorer"),
            ("Consider others' opinions", "Social Connector")
        ]
    },
    {
        "question": "Which activity interests you?",
        "options": [
            ("Designing something", "Creative Thinker"),
            ("Organising a project", "Strategic Planner"),
            ("Going on an adventure", "Explorer"),
            ("Meeting new people", "Social Connector")
        ]
    },
    {
        "question": "What role do you take in a group?",
        "options": [
            ("Idea generator", "Creative Thinker"),
            ("Organiser", "Strategic Planner"),
            ("Adventurer", "Explorer"),
            ("Communicator", "Social Connector")
        ]
    },
    {
        "question": "What would you like to improve?",
        "options": [
            ("Creativity", "Creative Thinker"),
            ("Discipline", "Strategic Planner"),
            ("Trying new experiences", "Explorer"),
            ("Communication", "Social Connector")
        ]
    },
    {
        "question": "Which statement describes you?",
        "options": [
            ("I think outside the box", "Creative Thinker"),
            ("I like having a plan", "Strategic Planner"),
            ("I enjoy unfamiliar things", "Explorer"),
            ("I enjoy meeting people", "Social Connector")
        ]
    },
    {
        "question": "What would you most like to achieve?",
        "options": [
            ("Bring ideas to life", "Creative Thinker"),
            ("Reach long-term goals", "Strategic Planner"),
            ("Experience more of the world", "Explorer"),
            ("Build stronger connections", "Social Connector")
        ]
    }
]


# PERSONALITY INFORMATION
personality_details = {
    "Creative Thinker": {
        "description": "You enjoy imagination, original ideas and creative thinking.",
        "strengths": "Creativity, curiosity and problem-solving.",
        "improve": "Try turning your ideas into practical plans.",
        "suggestion": "Explore design, writing and creative projects."
    },
    "Strategic Planner": {
        "description": "You prefer structure, thoughtful decisions and clear goals.",
        "strengths": "Organisation, analysis and goal setting.",
        "improve": "Stay flexible and allow room for unexpected opportunities.",
        "suggestion": "Plan a personal project and track your progress."
    },
    "Explorer": {
        "description": "You enjoy discovering new things and learning through experiences.",
        "strengths": "Adaptability, independence and curiosity.",
        "improve": "Work on consistency and long-term goals.",
        "suggestion": "Learn a new skill or explore unfamiliar subjects."
    },
    "Social Connector": {
        "description": "You value relationships, communication and collaboration.",
        "strengths": "Communication, empathy and teamwork.",
        "improve": "Make time for your individual goals too.",
        "suggestion": "Try group activities and collaborative projects."
    }
}


# WELCOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if not name or not email or not password:
            flash("Please fill in all fields.")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Password must contain at least 6 characters.")
            return redirect(url_for("register"))

        connection = get_db()

        try:
            hashed_password = generate_password_hash(password)

            connection.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, hashed_password)
            )
            connection.commit()

            flash("Account created successfully. Please log in.")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            flash("Email already registered.")
            return redirect(url_for("register"))

        finally:
            connection.close()

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        connection = get_db()

        user = connection.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()

        connection.close()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


# DASHBOARD
@app.route("/dashboard")
@login_required
def dashboard():
    connection = get_db()

    result = connection.execute(
        "SELECT personality FROM results WHERE user_id = ? ORDER BY id DESC LIMIT 1",
        (session["user_id"],)
    ).fetchone()

    connection.close()

    return render_template("dashboard.html", result=result)


# PERSONALITY QUIZ
@app.route("/quiz", methods=["GET", "POST"])
@login_required
def quiz():

    if request.method == "GET":
        session["answers"] = {}
        session["question_index"] = 0

    if request.method == "POST":
        index = int(request.form["index"])
        selected = request.form.get("answer")
        action = request.form.get("action", "next")

        answers = session.get("answers", {})

        if action == "previous":
            session["question_index"] = max(0, index - 1)

        elif not selected:
            flash("Please select an answer.")
            session["question_index"] = index

        else:
            answers[str(index)] = selected
            session["answers"] = answers
            session["question_index"] = index + 1

        if session["question_index"] < len(questions):
            return redirect(url_for("quiz"))

        scores = {
            "Creative Thinker": 0,
            "Strategic Planner": 0,
            "Explorer": 0,
            "Social Connector": 0
        }

        for answer in session.get("answers", {}).values():
            if answer in scores:
                scores[answer] += 1

        personality = max(scores, key=scores.get)

        connection = get_db()
        connection.execute(
            "INSERT INTO results (user_id, personality) VALUES (?, ?)",
            (session["user_id"], personality)
        )
        connection.commit()
        connection.close()

        session["personality"] = personality
        session.pop("answers", None)
        session.pop("question_index", None)

        return redirect(url_for("result"))

    index = session.get("question_index", 0)

    return render_template(
        "quiz.html",
        question=questions[index],
        index=index,
        total=len(questions),
        selected=session.get("answers", {}).get(str(index))
    )


# RESULT PAGE
@app.route("/result")
@login_required
def result():
    personality = session.get("personality")

    if not personality:
        connection = get_db()
        saved_result = connection.execute(
            "SELECT personality FROM results WHERE user_id = ? ORDER BY id DESC LIMIT 1",
            (session["user_id"],)
        ).fetchone()
        connection.close()

        if saved_result:
            personality = saved_result["personality"]
        else:
            return redirect(url_for("dashboard"))

    details = personality_details[personality]

    return render_template(
        "result.html",
        personality=personality,
        details=details
    )


# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("home"))


# START APPLICATION
if __name__ == "__main__":
    create_tables()
    app.run(debug=True)

