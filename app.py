
from flask import Flask, render_template, render_template_string, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = "elevateme_development_secret_key"
DATABASE = "database.db"


# DATABASE
def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


def create_tables():
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            personality TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    db.commit()
    db.close()


# LOGIN PROTECTION
def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.")
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


# PERSONALITY TYPES
types = ("Creative Thinker", "Strategic Planner", "Explorer", "Social Connector")

# QUIZ QUESTIONS
quiz_data = [
    ("What do you enjoy doing in your free time?",
     ("Creating something new", "Planning my goals", "Exploring new places", "Spending time with people")),

    ("How do you approach a challenge?",
     ("Think of an unusual solution", "Analyse the situation", "Try different approaches", "Discuss it with others")),

    ("Which environment do you prefer?",
     ("A space to create", "An organised environment", "A place full of new experiences", "A lively place with people")),

    ("What motivates you most?",
     ("Expressing my ideas", "Achieving my goals", "Discovering something new", "Building relationships")),

    ("How do you make decisions?",
     ("Trust my ideas", "Compare facts", "Take a chance", "Consider others' opinions")),

    ("Which activity interests you?",
     ("Designing something", "Organising a project", "Going on an adventure", "Meeting new people")),

    ("What role do you take in a group?",
     ("Idea generator", "Organiser", "Adventurer", "Communicator")),

    ("What would you like to improve?",
     ("Creativity", "Discipline", "Trying new experiences", "Communication")),

    ("Which statement describes you?",
     ("I think outside the box", "I like having a plan", "I enjoy unfamiliar things", "I enjoy meeting people")),

    ("What would you most like to achieve?",
     ("Bring ideas to life", "Reach long-term goals", "Experience more of the world", "Build stronger connections"))
]

questions = [
    {"question": question, "options": list(zip(options, types))}
    for question, options in quiz_data
]


# PERSONALITY RESULTS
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


# PERSONALITY DEVELOPMENT PLANS
development_plans = {
    "Creative Thinker": {
        "growth": [
            "Practise expressing your ideas clearly.",
            "Explore a new creative skill.",
            "Turn your ideas into small projects."
        ],
        "tasks": [
            "Write down three new ideas.",
            "Spend 15 minutes learning something creative.",
            "Explain one idea to someone."
        ],
        "tips": [
            "Do not be afraid to think differently.",
            "Accept constructive feedback.",
            "Balance creativity with practical planning."
        ]
    },
    "Strategic Planner": {
        "growth": [
            "Improve your time-management skills.",
            "Practise confident decision-making.",
            "Learn to set realistic goals."
        ],
        "tasks": [
            "Prepare a simple plan for your day.",
            "Complete your most important task first.",
            "Spend 10 minutes learning a new skill."
        ],
        "tips": [
            "Avoid overthinking every decision.",
            "Break large goals into smaller steps.",
            "Balance planning with action."
        ]
    },
    "Explorer": {
        "growth": [
            "Develop consistency in daily activities.",
            "Explore new subjects and experiences.",
            "Improve your ability to complete goals."
        ],
        "tasks": [
            "Learn one new fact or concept.",
            "Try something you have never done before.",
            "Complete one postponed task."
        ],
        "tips": [
            "Stay curious and keep learning.",
            "Avoid starting too many things at once.",
            "Build habits that support your goals."
        ]
    },
    "Social Connector": {
        "growth": [
            "Improve your communication skills.",
            "Develop confidence in expressing opinions.",
            "Practise active listening."
        ],
        "tasks": [
            "Start a meaningful conversation.",
            "Practise listening without interrupting.",
            "Do something helpful for someone."
        ],
        "tips": [
            "Believe in your own abilities.",
            "Respect different opinions.",
            "Make time for your personal goals."
        ]
    }
}


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill in all fields.")
        elif len(password) < 6:
            flash("Password must contain at least 6 characters.")
        else:
            db = get_db()
            try:
                db.execute(
                    "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                    (name, email, generate_password_hash(password))
                )
                db.commit()
                flash("Account created successfully. Please log in.")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("Email already registered.")
            finally:
                db.close()

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        db.close()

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
    db = get_db()

    history = db.execute(
        "SELECT personality, id FROM results "
        "WHERE user_id = ? ORDER BY id DESC",
        (session["user_id"],)
    ).fetchall()

    db.close()

    return render_template("dashboard.html", history=history)


# PERSONALITY HISTORY
@app.route("/history")
@login_required
def personality_history():
    db = get_db()

    history = db.execute(
        "SELECT personality, id FROM results "
        "WHERE user_id = ? ORDER BY id DESC",
        (session["user_id"],)
    ).fetchall()

    db.close()

    return render_template("history.html", history=history)


# USER PROFILE
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    db = get_db()

    if request.method == "POST":
        name = request.form["name"].strip()
        if name:
            db.execute(
                "UPDATE users SET name = ? WHERE id = ?",
                (name, session["user_id"])
            )
            db.commit()
            session["user_name"] = name
            flash("Profile updated successfully!")

    user = db.execute(
        "SELECT name, email FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()

    db.close()
    return render_template("profile.html", user=user)



# PERSONALITY QUIZ
@app.route("/quiz", methods=["GET", "POST"])
@login_required
def quiz():
    if request.method == "GET":
        if "question_index" not in session:
            session["answers"] = {}
            session["question_index"] = 0

    else:
        index = int(request.form["index"])
        selected = request.form.get("answer")
        action = request.form.get("action", "next")
        answers = session.get("answers", {})

        if selected:
            answers[str(index)] = selected
            session["answers"] = answers

        if action == "previous":
            session["question_index"] = max(0, index - 1)
            return redirect(url_for("quiz"))

        if not selected:
            flash("Please select an answer.")
            session["question_index"] = index
            return redirect(url_for("quiz"))

        session["question_index"] = index + 1

        if session["question_index"] == len(questions):
            scores = dict.fromkeys(types, 0)

            for answer in answers.values():
                if answer in scores:
                    scores[answer] += 1

            personality = max(scores, key=scores.get)

            db = get_db()
            db.execute(
                "INSERT INTO results (user_id, personality) VALUES (?, ?)",
                (session["user_id"], personality)
            )
            db.commit()
            db.close()

            session["personality"] = personality
            session.pop("answers", None)
            session.pop("question_index", None)

            return redirect(url_for("result"))

        return redirect(url_for("quiz"))

    index = session.get("question_index", 0)

    return render_template(
        "quiz.html",
        question=questions[index],
        index=index,
        total=len(questions),
        progress=((index + 1) / len(questions)) * 100,
        selected=session.get("answers", {}).get(str(index))
    )


# RESULT PAGE
@app.route("/result")
@login_required
def result():
    personality = session.get("personality")

    if not personality:
        db = get_db()
        saved = db.execute(
            "SELECT personality FROM results WHERE user_id = ? ORDER BY id DESC LIMIT 1",
            (session["user_id"],)
        ).fetchone()
        db.close()

        if not saved:
            return redirect(url_for("dashboard"))

        personality = saved["personality"]

    return render_template(
        "result.html",
        personality=personality,
        details=personality_details[personality]
    )


# PERSONALITY DEVELOPMENT PAGE


@app.route("/development")
@login_required
def development():

    conn = get_db()
    result = conn.execute(
        "SELECT personality FROM results WHERE user_id = ? ORDER BY id DESC LIMIT 1",
        (session["user_id"],)
    ).fetchone()
    conn.close()

    if not result:
        flash("Please complete the personality quiz first.")
        return redirect(url_for("quiz"))

    plans = {
        "Creative Thinker": {
            "description": "Develop your imagination and transform creative ideas into meaningful achievements.",
            "goals": [
                "Improve creative thinking and problem-solving.",
                "Develop skills in writing, designing or creating.",
                "Learn to turn ideas into practical projects."
            ],
            "tasks": [
                "Write down three new ideas.",
                "Spend 15 minutes learning a creative skill.",
                "Share one of your ideas with someone."
            ],
            "tips": [
                "Don't be afraid to think differently.",
                "Accept constructive feedback.",
                "Balance creativity with practical planning."
            ]
        },

        "Strategic Planner": {
            "description": "Strengthen your planning, decision-making and ability to achieve long-term goals.",
            "goals": [
                "Improve time management and organisation.",
                "Develop confident decision-making.",
                "Set realistic goals and work towards them."
            ],
            "tasks": [
                "Prepare a simple plan for your day.",
                "Complete your most important task first.",
                "Spend 15 minutes learning something useful."
            ],
            "tips": [
                "Avoid spending too much time overthinking.",
                "Break large goals into smaller steps.",
                "Balance planning with taking action."
            ]
        },

        "Explorer": {
            "description": "Build consistency while expanding your knowledge and exploring new experiences.",
            "goals": [
                "Develop consistent daily habits.",
                "Explore new subjects and experiences.",
                "Improve your ability to complete long-term goals."
            ],
            "tasks": [
                "Learn one new fact or concept.",
                "Try something you have never done before.",
                "Complete one postponed activity."
            ],
            "tips": [
                "Stay curious and open to learning.",
                "Avoid starting too many things at once.",
                "Build habits that support your goals."
            ]
        },

        "Social Connector": {
            "description": "Strengthen communication, relationships and confidence in social situations.",
            "goals": [
                "Improve communication skills.",
                "Express your opinions confidently.",
                "Develop active listening and teamwork."
            ],
            "tasks": [
                "Start a meaningful conversation.",
                "Practise listening without interrupting.",
                "Do something helpful for another person."
            ],
            "tips": [
                "Believe in your own abilities.",
                "Respect different opinions.",
                "Make time for your individual goals."
            ]
        }
    }

    personality = result["personality"]
    development_plan = plans.get(personality)

    if not development_plan:
        flash("Please retake the personality quiz.")
        return redirect(url_for("quiz"))

    return render_template_string("""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Personality Development | Elevate Me</title>
        <link rel="stylesheet"
        href="{{ url_for('static', filename='style.css') }}">

        <style>
            
body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #f5f1ff;
    color: #29213d;
}

.navbar {
    background: #ffffff;
    padding: 18px 7%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 2px 12px rgba(70, 40, 120, 0.07);
}

.logo {
    color: #6938c5;
    font-size: 23px;
    font-weight: bold;
    text-decoration: none;
}

.nav-link {
    color: #6938c5;
    text-decoration: none;
    font-weight: bold;
}

.development-page {
    max-width: 900px;
    margin: 45px auto;
    padding: 20px;
}

.development-heading {
    text-align: center;
    margin-bottom: 35px;
}

.development-heading h1 {
    color: #5425a8;
    font-size: 36px;
    margin-bottom: 10px;
}

.development-heading p {
    color: #776b8c;
    font-size: 16px;
}

.personality-label {
    display: inline-block;
    background: #e9ddff;
    color: #6435b5;
    padding: 9px 20px;
    border-radius: 30px;
    font-weight: bold;
    margin-top: 12px;
}

.development-card {
    background: #ffffff;
    padding: 30px;
    margin-bottom: 24px;
    border-radius: 18px;
    border: 1px solid #e9defc;
    border-left: 6px solid #8b5cf6;
    box-shadow: 0 8px 25px rgba(91, 50, 150, 0.07);
}

.development-card h2 {
    color: #5b2caf;
    margin-top: 0;
    font-size: 23px;
}

.development-card p {
    color: #6f6480;
    line-height: 1.7;
}

.development-card ul {
    padding-left: 22px;
    line-height: 2;
    color: #514763;
}

.development-card li {
    padding-left: 5px;
    margin-bottom: 7px;
}

.development-card:nth-of-type(2) {
    border-left-color: #a78bfa;
}

.development-card:nth-of-type(3) {
    border-left-color: #c084fc;
}

.development-card:nth-of-type(4) {
    background: #f0eaff;
    border-left-color: #7c3aed;
}

.development-back {
    display: inline-block;
    background: #6938c5;
    color: white;
    padding: 13px 24px;
    border-radius: 10px;
    text-decoration: none;
    font-weight: bold;
    margin-top: 10px;
    transition: 0.3s;
}

.development-back:hover {
    background: #51249e;
    transform: translateY(-2px);
}

@media (max-width: 600px) {
    .development-page {
        margin: 20px auto;
        padding: 15px;
    }

    .development-heading h1 {
        font-size: 28px;
    }

    .development-card {
        padding: 22px;
   
     }
        }

        </style>
    </head>

    <body>

    <nav class="navbar">
        <a class="logo" href="/">Elevate Me</a>
        <a href="{{ url_for('logout') }}" class="nav-link">Logout</a>
    </nav>

    <main class="development-page">

        <header class="development-heading">
            <p class="eyebrow">YOUR PERSONAL GROWTH</p>
            <h1>Personality Development</h1>
            <p>
                A personalised development guide to help you
                understand your strengths and improve yourself.
            </p>
            <span class="personality-label">
                Personality Type: {{ personality }}
            </span>
        </header>

        <section class="development-card">
            <h2>01. Personal Growth Plan</h2>
            <p>{{ development_plan.description }}</p>

            <h3>Your Development Goals</h3>
            <ul>
                {% for goal in development_plan.goals %}
                <li>{{ goal }}</li>
                {% endfor %}
            </ul>
        </section>

        <section class="development-card">
            <h2>02. Daily Development Tasks</h2>
            <p>
                Simple activities that can help you develop
                positive habits and improve your abilities.
            </p>
            <ul>
                {% for task in development_plan.tasks %}
                <li>{{ task }}</li>
                {% endfor %}
            </ul>
        </section>

        <section class="development-card">
            <h2>03. Personal Development Tips</h2>
            <p>
                Keep these suggestions in mind as you work
                towards becoming a better version of yourself.
            </p>
            <ul>
                {% for tip in development_plan.tips %}
                <li>{{ tip }}</li>
                {% endfor %}
            </ul>
        </section>

        <a href="{{ url_for('dashboard') }}" class="development-back">
            ← Back to Dashboard
        </a>

    </main>

    </body>
    </html>
    """, personality=personality, development_plan=development_plan)




# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("home"))


# RUN APPLICATION
if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
