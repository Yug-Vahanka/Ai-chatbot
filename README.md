# 🤖 AI Chatbot — Powered by Google Gemini

> A full-stack AI chatbot web application built with Flask and Google Gemini 2.5 Flash. Features user authentication, persistent chat memory, analytics dashboard, voice input, and PDF export.

## ✨ Features

- 🔐 **User Authentication** — Register, login, logout with hashed passwords
- 🧠 **AI Memory** — Remembers your identity, preferences, and goals across the session
- 💬 **Real-time Chat** — Powered by Google Gemini 2.5 Flash
- 🎤 **Voice Input** — Speak your message using the microphone
- 📊 **Analytics Dashboard** — Charts for daily messages, user activity, growth rate
- 📄 **PDF Export** — Download your full chat history as a styled PDF
- 📝 **Session Logging** — Per-user JSON logs saved for every session
- ⚡ **Fast Commands** — Instant responses for date, time, and day queries

---

## 🗂️ Project Structure

```
ai-chatbot/
│
├── app/
│   ├── __init__.py         # Python package init
│   ├── routes.py           # (Flask routes — future modular version)
│   ├── models.py           # (DB logic — future upgrade)
│   └── utils.py            # (Helper functions — future refactor)
│
├── templates/
│   ├── chat.html           # Main chat interface
│   ├── login.html          # Login page
│   ├── register.html       # Registration page
│   └── analytics.html      # Analytics dashboard
│
├── static/
│   └── css/
│       └── style.css       # Dark theme stylesheet
│
├── database/
│   └── database.db         # SQLite database (auto-created)
│
├── logs/
│   ├── success.log         # Info-level logs
│   ├── error.log           # Error-level logs
│   └── <username>/         # Per-user JSON session logs
├── Screenshot
├── instance/
│   └── config.py           # Flask instance config (secrets)
│
├── app.py                  # ⭐ Main entry point
├── view_db.py              # Database viewer / debug tool
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (not committed)
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or higher
- A [Google Gemini API Key](https://aistudio.google.com/app/apikey) (free)

### 1. Clone the repository
```bash
git clone https://github.com/your-username/ai-chatbot.git
cd ai-chatbot
```

### 2. Create a virtual environment
```bash
python -m venv venv
```

### 3. Activate the virtual environment
```bash
# Windows
venv\Scripts\activate

# Mac / Linux
source venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Set up environment variables

Create a `.env` file in the root folder:
```env
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_secret_key_here
```

### 6. Run the app
```bash
python app.py
```

### 7. Open in browser
```
http://127.0.0.1:5000
```

---

## 🔑 Environment Variables

| Variable | Description |
|----------|-------------|
| `GEMINI_API_KEY` | Your Google Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey) |
| `SECRET_KEY` | Flask session secret key (any random string) |

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `flask` | Web framework |
| `google-genai` | Google Gemini AI SDK |
| `python-dotenv` | Load `.env` variables |
| `werkzeug` | Password hashing |
| `reportlab` | PDF generation |
| `markdown` | Convert AI responses to HTML |
| `pytz` | Indian Standard Time (IST) |

Install all at once:
```bash
pip install -r requirements.txt
```

---

## 🧠 How AI Memory Works

The chatbot automatically detects and saves personal information from your messages:

| Trigger phrase | Category saved |
|----------------|---------------|
| `I am ...` | Identity |
| `I like ...` | Preference |
| `I want ...` | Goal |
| `I will ...` | Goal |

This memory is included in every Gemini API call so the AI gives personalized responses.

---

## 📊 Analytics Dashboard

Visit `/dashboard` after logging in to see:

- 📅 Daily message bar chart
- 👤 User activity pie chart
- 📈 Growth rate line chart
- 📊 Messages vs Users comparison chart

---

## 🛠️ Useful Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Chat page (redirects to login if not authenticated) |
| `/login` | GET, POST | Login page |
| `/register` | GET, POST | Register page |
| `/logout` | GET | Logout and clear session |
| `/send` | POST | Send message, get AI reply |
| `/history` | GET | Fetch chat history as JSON |
| `/clear` | POST | Clear chat history |
| `/dashboard` | GET | Analytics dashboard page |
| `/analytics` | GET | Analytics data as JSON |
| `/download` | GET | Download chat as PDF |

---

## 🗄️ Database Schema

```sql
-- Users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
);

-- Chats table
CREATE TABLE chats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    message TEXT,
    reply TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Memory table
CREATE TABLE memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    category TEXT,
    content TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 🐛 Common Issues

**`ModuleNotFoundError: No module named 'flask'`**
→ Virtual environment not activated. Run `venv\Scripts\activate` first.

**`ModuleNotFoundError: No module named 'google'`**
→ Run `pip install google-genai`

**`Address already in use` on port 5000**
→ Change to `app.run(debug=True, port=5001)` in `app.py`

**Pylance red underlines in VS Code**
→ Not real errors. Select the `venv` Python interpreter via `Ctrl+Shift+P` → `Python: Select Interpreter`

---

## 🔒 Security Notes

- Passwords are hashed using `werkzeug.security` (PBKDF2 + SHA256)
- `.env` file is excluded from Git via `.gitignore`
- Sessions are managed with Flask's signed cookies

---

## 👨‍💻 Author

**Your Name**
- GitHub: [@Yug-Vahanka](https://github.com/Yug-Vahanka)

---

## 📄 License

This project is licensed under the MIT License — feel free to use and modify it.

---

⭐ **If you found this project helpful, please give it a star!**
