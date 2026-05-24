# Import required libraries
# Flask framework imports 
from flask import Flask, render_template, request, redirect, session, jsonify, send_file

import sqlite3   # SQLite database (lightweight database for storing users & chats)

import os   # OS module (used for file handling, environment variables, folder creation)

from dotenv import load_dotenv  # Load environment variables from .env file

from google import genai   # Google Gemini AI SDK (used to generate AI responses)

from datetime import datetime   # Datetime module (used for date & time operations)

from werkzeug.security import generate_password_hash, check_password_hash  # Security utilities for hashing and verifying passwords

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer  # ReportLab modules (used to generate PDF files)
from reportlab.lib.styles import getSampleStyleSheet

import logging  # Logging module (used to track success and error logs)

import uuid  # UUID module (used to generate unique request IDs) 

import json  # JSON module (used to read/write JSON logs)

import pytz  # Timezone handling (used to set Indian Standard Time)

from markdown import markdown  # Markdown converter (used to convert AI response to HTML)

import re  # Regular expressions (used for cleaning HTML in PDF)

# LOAD ENV VARIABLES (.env file)
load_dotenv()
gemini_key = os.getenv("GEMINI_API_KEY")

# INITIALIZE GEMINI AI CLIENT
client = genai.Client(api_key=gemini_key)

# CREATE FLASK APP
app = Flask(__name__)

# SECRET KEY FOR SESSION MANAGEMENT
app.secret_key = os.getenv("SECRET_KEY", "supersecretkey")

# CREATE LOG FOLDER IF NOT EXISTS
if not os.path.exists("logs"):
    os.makedirs("logs")

# LOGGER CONFIGURATION
logger = logging.getLogger("app_logger")
logger.setLevel(logging.DEBUG)

# LOG FORMAT
formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

# SUCCESS LOG FILE
success_handler = logging.FileHandler("logs/success.log")
success_handler.setLevel(logging.INFO)

# ERROR LOG FILE
error_handler = logging.FileHandler("logs/error.log")
error_handler.setLevel(logging.ERROR)

# APPLY FORMAT
success_handler.setFormatter(formatter)
error_handler.setFormatter(formatter)

# ADD HANDLERS
logger.addHandler(success_handler)
logger.addHandler(error_handler)

# SET TIMEZONE (IST)
ist = pytz.timezone("Asia/Kolkata")

# DATABASE CONNECTION FUNCTION
def get_db():
    return sqlite3.connect("database/database.db")

# DATABASE INITIALIZATION (CREATE TABLES)
def init_db():
    db = get_db()
    cur = db.cursor()

    # USERS TABLE
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    # CHATS TABLE
    cur.execute("""
    CREATE TABLE IF NOT EXISTS chats(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        message TEXT,
        reply TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
     #  MEMORY TABLE 
    cur.execute("""
    CREATE TABLE IF NOT EXISTS memory(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        category TEXT,
        content TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    db.commit()
    db.close()

# CALL DATABASE INIT
init_db()

# SAVE REQUEST LOG IN JSON FILE
def save_request_log(username, message, reply):
    record = {
        "request": {
            "username": username,
            "message": message,
            "timestamp": datetime.now(ist).strftime("%Y-%m-%d %H:%M:%S")
        },
        "response": {
            "reply": reply
        }
    }

    try:
        # GET SESSION REQUEST ID
        request_id = session.get("request_id")

        # CREATE USER LOG FOLDER
        user_folder = f"logs/{username}"
        if not os.path.exists(user_folder):
            os.makedirs(user_folder)

        file_path = f"{user_folder}/{request_id}.json"

        # READ EXISTING DATA
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
                data = json.load(f)
        else:
            data = []

        # APPEND NEW RECORD
        data.append(record)

        # WRITE BACK TO FILE
        with open(file_path, "w") as f:
            json.dump(data, f, indent=4)

        logger.info(f"JSON log saved | User={username}")

    except Exception as e:
        logger.error(f"JSON log failed | Error={str(e)}")

        #  SAVE MEMORY 
def save_memory(username, message):
    text = message.lower()
    db = get_db()
    cur = db.cursor()

    if "i am" in text:
        cur.execute("INSERT INTO memory(username, category, content) VALUES (?,?,?)",
                    (username, "identity", message))

    if "i like" in text:
        cur.execute("INSERT INTO memory(username, category, content) VALUES (?,?,?)",
                    (username, "preference", message))

    if "i want" in text or "i will" in text:
        cur.execute("INSERT INTO memory(username, category, content) VALUES (?,?,?)",
                    (username, "goal", message))

    db.commit()
    db.close()

#  GET MEMORY 
def get_memory(username):
    db = get_db()
    cur = db.cursor()

    cur.execute("SELECT category, content FROM memory WHERE username=?", (username,))
    rows = cur.fetchall()

    db.close()

    if not rows:
        return ""

    memory_text = "User Profile:\n"
    for category, content in rows:
        memory_text += f"- ({category}) {content}\n"

    return memory_text


# HOME ROUTE (CHAT PAGE)
@app.route("/")
def home():
    # CHECK LOGIN
    if "user" not in session:
        return redirect("/login")
    return render_template("chat.html", user=session["user"])

# REGISTER ROUTE
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        confirm = request.form["confirm_password"]

        # CHECK PASSWORD MATCH
        if password != confirm:
            return "Passwords do not match"

        # HASH PASSWORD
        hashed = generate_password_hash(password)

        db = get_db()
        try:
            # INSERT USER
            db.execute("INSERT INTO users(username,password) VALUES (?,?)", (username, hashed))
            db.commit()
        except:
            db.close()
            return "User already exists"

        db.close()
        return redirect("/login")

    return render_template("register.html")

# LOGIN ROUTE
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        cur = db.cursor()

        # FETCH USER PASSWORD
        cur.execute("SELECT password FROM users WHERE username=?", (username,))
        data = cur.fetchone()
        db.close()

        # VERIFY PASSWORD
        if data and check_password_hash(data[0], password):
            session["user"] = username

            # GENERATE UNIQUE REQUEST ID PER LOGIN
            session["request_id"] = str(uuid.uuid4())

            return redirect("/")

        return "Invalid login"

    return render_template("login.html")

# LOGOUT ROUTE
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# SEND MESSAGE ROUTE (CHATBOT)
@app.route("/send", methods=["POST"])
def send():
    if "user" not in session:
        return jsonify({"reply": "Login required"})

    msg = request.form["message"]
    text = msg.lower()
    # MEMORY
    save_memory(session["user"], msg)
    memory = get_memory(session["user"])


    # BASIC COMMAND RESPONSES
    if "date" in text:
        reply = f"Today's date is {datetime.now(ist).strftime('%A, %B %d, %Y')}"

    elif "time" in text:
        reply = f"Current time is {datetime.now(ist).strftime('%I:%M %p')}"

    elif "day" in text:
        reply = f"Today is {datetime.now(ist).strftime('%A')}"

    else:
        try:
            # CALL GEMINI AI
            context = f"""
User Memory:
{memory}

User: {msg}
"""

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=context
            )

            # EXTRACT RESPONSE
            if response.candidates:
                reply = response.candidates[0].content.parts[0].text
            else:
                reply = "No response from AI"

        except Exception as e:
            print("GEMINI ERROR:", e)
            logger.error(f"AI error: {str(e)}")
            reply = "AI error occurred"

    # SAVE CHAT TO DATABASE
    db = get_db()
    db.execute(
        "INSERT INTO chats(username,message,reply) VALUES (?,?,?)",
        (session["user"], msg, reply)
    )
    db.commit()
    db.close()

    # SAVE JSON LOG
    save_request_log(session["user"], msg, reply)

    return jsonify({"reply": reply})

# GET CHAT HISTORY
@app.route("/history")
def history():
    db = get_db()
    cur = db.cursor()

    # FETCH USER CHAT HISTORY
    cur.execute("SELECT message, reply FROM chats WHERE username=?", (session["user"],))
    data = cur.fetchall()

    db.close()
    return jsonify(data)

# CLEAR CHAT HISTORY
@app.route("/clear", methods=["POST"])
def clear():
    db = get_db()

    # DELETE USER CHAT DATA
    db.execute("DELETE FROM chats WHERE username=?", (session["user"],))
    db.commit()
    db.close()

    return jsonify({"status": "cleared"})

# ANALYTICS ROUTE
@app.route("/analytics")
def analytics():
    db = get_db()
    cur = db.cursor()

    # TOTAL USERS
    cur.execute("SELECT COUNT(*) FROM users")
    total_users = cur.fetchone()[0]

    # TOTAL MESSAGES
    cur.execute("SELECT COUNT(*) FROM chats")
    total_messages = cur.fetchone()[0]

    # MOST ACTIVE USER
    cur.execute("""
        SELECT username, COUNT(*) 
        FROM chats 
        GROUP BY username 
        ORDER BY COUNT(*) DESC LIMIT 1
    """)
    result = cur.fetchone()
    most_active_user = result[0] if result else "N/A"

    # DAILY DATA
    cur.execute("""
        SELECT DATE(created_at), COUNT(*) 
        FROM chats 
        GROUP BY DATE(created_at)
    """)
    daily_data = cur.fetchall()

    #  GROWTH DATA
    growth_data = []
    prev = 0
    for date, count in daily_data:
        growth = count - prev
        growth_data.append((date, growth))
        prev = count

    #  MULTI DATA
    multi_data = []
    for date, count in daily_data:
        cur.execute(
            "SELECT COUNT(DISTINCT username) FROM chats WHERE DATE(created_at)=?",
            (date,)
        )
        users = cur.fetchone()[0]

        multi_data.append({
            "date": date,
            "messages": count,
            "users": users
        })
#  USER ACTIVITY (ADD HERE)
    cur.execute("""
    SELECT username, COUNT(*) 
    FROM chats 
    GROUP BY username
""")
    user_activity = cur.fetchall()
    db.close()

    #  FINAL RETURN (outside loops)
    return jsonify({
        "total_users": total_users,
        "total_messages": total_messages,
        "most_active_user": most_active_user,
        "daily_data": daily_data,
        "growth_data": growth_data,
        "multi_data": multi_data,
        "user_activity": user_activity 
    })
# DASHBOARD PAGE
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")
    return render_template("analytics.html")
def dashboard():
    return render_template("analytics.html")

# CLEAN HTML FOR PDF
def clean_html(text):
    text = re.sub(r"<ul>|</ul>", "", text)
    text = re.sub(r"<li>", "• ", text)
    text = re.sub(r"</li>", "<br/>", text)
    return text

# DOWNLOAD CHAT AS PDF
@app.route("/download")
def download():
    db = get_db()
    cur = db.cursor()

    # FETCH CHAT DATA
    cur.execute("SELECT message,reply,created_at FROM chats WHERE username=?", (session["user"],))
    chats = cur.fetchall()
    db.close()

    # CREATE PDF DOCUMENT
    doc = SimpleDocTemplate("chat.pdf")
    styles = getSampleStyleSheet()

    # CUSTOM STYLES
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib import colors

    user_style = ParagraphStyle(
        name="UserStyle",
        parent=styles["Normal"],
        backColor=colors.HexColor("#2563eb"),
        textColor=colors.white,
        spaceAfter=8,
        leftIndent=200
    )

    ai_style = ParagraphStyle(
        name="AIStyle",
        parent=styles["Normal"],
        backColor=colors.HexColor("#1e293b"),
        textColor=colors.white,
        spaceAfter=12,
        rightIndent=200
    )

    time_style = ParagraphStyle(
        name="TimeStyle",
        parent=styles["Normal"],
        fontSize=8,
        textColor=colors.grey,
        spaceAfter=10
    )

    title_style = ParagraphStyle(
        name="TitleStyle",
        parent=styles["Title"],
        textColor=colors.HexColor("#2563eb"),
        spaceAfter=20
    )

    story = []

    # TITLE
    story.append(Paragraph("💬 Chat History", title_style))
    story.append(Spacer(1, 10))

    # LOOP THROUGH CHATS
    for m, r, d in chats:
        html_reply = markdown(r)
        html_reply = clean_html(html_reply)

        story.append(Paragraph(f"<b>You:</b> {m}", user_style))
        story.append(Paragraph(f"<b>AI:</b><br/>{html_reply}", ai_style))
        story.append(Paragraph(d, time_style))

    # BUILD PDF
    doc.build(story)

    # SEND FILE TO USER
    return send_file("chat.pdf", as_attachment=True)

# RUN SERVER
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
