# ⚙️ AI Job Hunter Pro — Administrator & Operations Guide

## 📂 Configuration Management

AI Job Hunter Pro stores system settings in `.env` located at the application root directory.

### Key Environment Variables
```env
APP_NAME=AI Job Hunter Pro
APP_VERSION=1.0.0
ENV=production
LOG_LEVEL=INFO

# Database Settings
DATABASE_URL=sqlite+aiosqlite:///./data/database/ai_job_hunter.db
DATABASE_ECHO=false

# Ollama Local LLM Configuration
OLLAMA_HOST=http://localhost:11434
OLLAMA_DEFAULT_MODEL=qwen2.5:3b
OLLAMA_TIMEOUT=120.0
OLLAMA_MAX_RETRIES=3

# Browser Automation & Human Review Settings
BROWSER_HEADLESS=false
BROWSER_SLOW_MO=500
HUMAN_REVIEW_TIMEOUT=300
```

---

## 🗄️ Database Management & Schema Migrations

The application uses **SQLAlchemy 2.0 Async Engine** backed by SQLite located at `./data/database/ai_job_hunter.db`.

### Re-initializing Database Schema
```bash
python -c "import asyncio; from app.database.database import init_schema; asyncio.run(init_schema())"
```

---

## 🕒 Background Scheduler Service

To run the background search daemon independently of the Desktop GUI:

```bash
python launch.py --scheduler
```

The background scheduler will execute job search passes at configured intervals (default: 60 minutes), evaluate ATS match metrics, and stage applications for human review.
