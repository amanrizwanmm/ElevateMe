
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

    db.execute("""
        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            activity_date TEXT NOT NULL,
            activity_time TEXT NOT NULL
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS skill_assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            communication INTEGER NOT NULL,
            leadership INTEGER NOT NULL,
            teamwork INTEGER NOT NULL,
            problem_solving INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    db.commit()
    db.close()


def get_latest_personality(db):
    return db.execute(
        "SELECT personality FROM results WHERE user_id = ? ORDER BY id DESC LIMIT 1",
        (session["user_id"],)
    ).fetchone()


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
types = (
    "Creative Thinker",
    "Strategic Planner",
    "Explorer",
    "Social Connector"
)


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
    return render_template("dashboard.html")


# USER PROFILE
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    db = get_db()

    if request.method == "POST":
        name = request.form.get("name", "").strip()

        if name:
            db.execute(
                "UPDATE users SET name = ? WHERE id = ?",
                (name, session["user_id"])
            )
            db.commit()
            session["user_name"] = name

    user = db.execute(
        "SELECT name, email FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()

    personality = get_latest_personality(db)
    db.close()

    return render_template(
        "profile.html",
        user=user,
        personality=personality
    )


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
    db = get_db()
    saved = get_latest_personality(db)
    db.close()

    personality = session.get("personality")

    if not personality and saved:
        personality = saved["personality"]

    if personality not in personality_details:
        return redirect(url_for("dashboard"))

    return render_template(
        "result.html",
        personality=personality,
        details=personality_details[personality]
    )


# PERSONALITY DEVELOPMENT
@app.route("/development")
@login_required
def development():
    db = get_db()
    result = get_latest_personality(db)
    db.close()

    if not result:
        flash("Please complete the personality quiz first.")
        return redirect(url_for("quiz"))

    personality = result["personality"]
    development_plan = development_plans.get(personality)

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
        <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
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


# PERSONAL SCHEDULE PLANNER
@app.route("/schedule", methods=["GET", "POST"])
@login_required
def schedule():
    db = get_db()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        activity_date = request.form.get("activity_date", "")
        activity_time = request.form.get("activity_time", "")

        if title and activity_date and activity_time:
            db.execute("""
                INSERT INTO schedules
                (user_id, title, description, activity_date, activity_time)
                VALUES (?, ?, ?, ?, ?)
            """, (
                session["user_id"], title, description,
                activity_date, activity_time
            ))
            db.commit()
            db.close()
            flash("Activity added successfully!")
            return redirect(url_for("schedule"))

    activities = db.execute("""
        SELECT * FROM schedules
        WHERE user_id = ?
        ORDER BY activity_date, activity_time
    """, (session["user_id"],)).fetchall()

    db.close()
    return render_template("schedule.html", activities=activities)


# EDIT SCHEDULE ACTIVITY
@app.route("/schedule/edit/<int:activity_id>", methods=["GET", "POST"])
@login_required
def edit_schedule(activity_id):
    db = get_db()

    activity = db.execute("""
        SELECT * FROM schedules
        WHERE id = ? AND user_id = ?
    """, (activity_id, session["user_id"])).fetchone()

    if activity is None:
        db.close()
        return redirect(url_for("schedule"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        activity_date = request.form.get("activity_date", "")
        activity_time = request.form.get("activity_time", "")

        if title and activity_date and activity_time:
            db.execute("""
                UPDATE schedules
                SET title = ?, description = ?, activity_date = ?, activity_time = ?
                WHERE id = ? AND user_id = ?
            """, (
                title, description, activity_date, activity_time,
                activity_id, session["user_id"]
            ))
            db.commit()
            db.close()
            flash("Activity updated successfully!")
            return redirect(url_for("schedule"))

    db.close()
    return render_template("edit_schedule.html", activity=activity)


# DELETE SCHEDULE ACTIVITY
@app.route("/schedule/delete/<int:activity_id>", methods=["POST"])
@login_required
def delete_schedule(activity_id):
    db = get_db()
    db.execute(
        "DELETE FROM schedules WHERE id = ? AND user_id = ?",
        (activity_id, session["user_id"])
    )
    db.commit()
    db.close()

    flash("Activity deleted successfully!")
    return redirect(url_for("schedule"))


# SOFT SKILLS ASSESSMENT
soft_skill_questions = [
    {
        "id": "q1", "skill": "Communication",
        "question": "How comfortable are you speaking in front of a group?",
        "options": ["Not comfortable", "Slightly comfortable", "Comfortable", "Very comfortable"]
    },
    {
        "id": "q2", "skill": "Communication",
        "question": "How well do you express your ideas to others?",
        "options": ["I find it difficult", "I need improvement", "I can express them clearly", "I express them very confidently"]
    },
    {
        "id": "q3", "skill": "Communication",
        "question": "How well do you listen when someone is speaking?",
        "options": ["I often lose focus", "I listen sometimes", "I usually listen carefully", "I listen actively and understand"]
    },
    {
        "id": "q4", "skill": "Leadership",
        "question": "How comfortable are you taking responsibility for a task?",
        "options": ["Not comfortable", "Slightly comfortable", "Comfortable", "Very comfortable"]
    },
    {
        "id": "q5", "skill": "Leadership",
        "question": "How do you handle making decisions in a group?",
        "options": ["I avoid making decisions", "I need others to guide me", "I can make reasonable decisions", "I confidently make thoughtful decisions"]
    },
    {
        "id": "q6", "skill": "Leadership",
        "question": "How well do you motivate others?",
        "options": ["I find it difficult", "I rarely do it", "I can encourage others", "I regularly motivate others"]
    },
    {
        "id": "q7", "skill": "Teamwork",
        "question": "How well do you cooperate with team members?",
        "options": ["I find cooperation difficult", "I cooperate when needed", "I work well with others", "I actively support the team"]
    },
    {
        "id": "q8", "skill": "Teamwork",
        "question": "How do you respond to different opinions in a team?",
        "options": ["I find it difficult to accept them", "I sometimes consider them", "I respect different opinions", "I encourage different perspectives"]
    },
    {
        "id": "q9", "skill": "Teamwork",
        "question": "How willing are you to help a team member?",
        "options": ["Not very willing", "Only when necessary", "Usually willing", "Always ready to help"]
    },
    {
        "id": "q10", "skill": "Problem-solving",
        "question": "What do you do when you face an unexpected problem?",
        "options": ["I struggle to respond", "I wait for someone to help", "I try to find a solution", "I analyse it and find a solution"]
    },
    {
        "id": "q11", "skill": "Problem-solving",
        "question": "How do you approach a difficult task?",
        "options": ["I avoid it", "I need guidance", "I divide it into smaller steps", "I analyse different approaches"]
    },
    {
        "id": "q12", "skill": "Problem-solving",
        "question": "How do you react when your first solution fails?",
        "options": ["I usually give up", "I find it difficult to continue", "I try another solution", "I evaluate and explore alternatives"]
    }
]


@app.route("/soft-skills", methods=["GET", "POST"])
@login_required
def soft_skills():
    if request.method == "POST":
        scores = {
            "Communication": [],
            "Leadership": [],
            "Teamwork": [],
            "Problem-solving": []
        }

        for question in soft_skill_questions:
            answer = request.form.get(question["id"])

            if answer not in ["1", "2", "3", "4"]:
                flash("Please answer every question.")
                return redirect(url_for("soft_skills"))

            scores[question["skill"]].append(int(answer))

        # Each skill has three questions, so the maximum score is 12.
        results = {
            skill: round(sum(values) / 12 * 100)
            for skill, values in scores.items()
        }

        db = get_db()
        cursor = db.execute("""
            INSERT INTO skill_assessments
            (user_id, communication, leadership, teamwork, problem_solving)
            VALUES (?, ?, ?, ?, ?)
        """, (
            session["user_id"],
            results["Communication"],
            results["Leadership"],
            results["Teamwork"],
            results["Problem-solving"]
        ))

        assessment_id = cursor.lastrowid
        db.commit()
        db.close()

        return redirect(url_for(
            "soft_skills_result",
            assessment_id=assessment_id
        ))

    return render_template(
        "soft_skills.html",
        questions=soft_skill_questions
    )


# SOFT SKILLS RESULT
@app.route("/soft-skills/result/<int:assessment_id>")
@login_required
def soft_skills_result(assessment_id):
    db = get_db()
    result = db.execute("""
        SELECT * FROM skill_assessments
        WHERE id = ? AND user_id = ?
    """, (assessment_id, session["user_id"])).fetchone()
    db.close()

    if result is None:
        return redirect(url_for("soft_skills"))

    skills = [
        ("Communication", result["communication"]),
        ("Leadership", result["leadership"]),
        ("Teamwork", result["teamwork"]),
        ("Problem-solving", result["problem_solving"])
    ]

    suggestions = {}

    for skill, score in skills:
        if score < 50:
            suggestions[skill] = "Start with small exercises and practise this skill regularly."
        elif score < 75:
            suggestions[skill] = "You have a good foundation. Continue practising to improve."
        else:
            suggestions[skill] = "Great work! Keep developing and applying this strength."

    return render_template(
        "soft_skills_result.html",
        result=result,
        skills=skills,
        suggestions=suggestions
    )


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
