# AI Chatbot 🤖

A Flask-based AI chatbot powered by Google Gemini with user authentication, chat history, analytics dashboard, and PDF export.

## Features
- User registration and login (hashed passwords)
- Real-time chat with Google Gemini AI
- User memory (remembers identity, preferences, goals)
- Chat history stored in SQLite
- Analytics dashboard with charts
- Download chat as PDF
- Voice input support
- JSON logs per user session

## Project Structure
```
ai-chatbot/
├── app.py               # Main Flask application
├── view_db.py           # Database viewer/debug tool
├── app/                 # Modular package (routes, models, utils)
├── templates/           # HTML templates
├── static/css/          # Stylesheets
├── database/            # SQLite database
├── logs/                # Success, error, and per-user JSON logs
├── instance/            # Flask instance config (secrets)
├── .env                 # Environment variables
└── requirements.txt     # Python dependencies
```

## Setup
1. Clone the repository
2. Create a virtual environment: `python -m venv venv`
3. Activate it: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Linux/Mac)
4. Install dependencies: `pip install -r requirements.txt`
5. Add your Gemini API key to `.env`
6. Run: `python app.py`
7. Open: `http://127.0.0.1:5000`

## Environment Variables (.env)
```
GEMINI_API_KEY=your_gemini_api_key
SECRET_KEY=your_secret_key
```
