# 🍳 ChefAI

**Your Personal AI Cooking Assistant**

ChefAI is an AI-powered cooking assistant designed to help users discover recipes, choose meals, and prepare food based on their ingredients, preferences, and dietary requirements.

## ✨ Features

- 🤖 AI-powered cooking assistant
- 🥗 Personalized meal recommendations
- 📝 Step-by-step cooking instructions
- 🧂 Ingredient-based recipe suggestions
- ❤️ Food preferences and favorites
- 🚫 Allergy and dietary restriction support
- 💬 Chat history and conversation management
- 💾 SQLite database for storing conversations and preferences
- 🌐 Responsive web interface
- 🇮🇷 Persian-language interaction

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend |
| FastAPI | API and web server |
| Google Gemini API | AI responses |
| OpenAI Python SDK | Gemini API compatibility |
| SQLite | Database |
| SQLAlchemy | Database ORM |
| HTML, CSS, JavaScript | Frontend |

## 📁 Project Structure

```text
ChefAI/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── chefai.db
│
└── static/
    ├── index.html
    ├── style.css
    └── app.js
```

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd ChefAI
```

### 2. Install dependencies

```bash
python3 -m pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
OPENAI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
OPENAI_MODEL=gemini-2.5-flash
APP_NAME=ChefAI
DATABASE_URL=sqlite:///./chefai.db
```

Replace `YOUR_GEMINI_API_KEY` with your own API key.

### 4. Run the application

```bash
python3 -m uvicorn app:app --reload
```

### 5. Open ChefAI

Visit:

```text
http://127.0.0.1:8000
```

## 🔐 Security

- API keys are stored in environment variables.
- Never commit your `.env` file.
- Do not expose API keys in frontend JavaScript.
- User conversations and preferences are stored locally in SQLite.

## 🎯 Project Goal

The goal of ChefAI is to make cooking easier, smarter, and more personalized through artificial intelligence.

## 👨‍💻 Developer

**Parsa Mirzaheidari**

AI & Machine Learning Enthusiast | Python Developer

---

*Built with Python, FastAPI, and Google Gemini.*
