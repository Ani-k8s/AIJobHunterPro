# 🚀 AI Job Hunter Pro

**AI Job Hunter Pro** is a production-ready, autonomous AI-powered desktop application engineered to streamline the end-to-end job search process for high-skilled tech professionals.

---

## 💻 System Requirements

- **Operating System**: Windows 10/11 (64-bit), macOS, or Linux
- **Python**: Python 3.10+ (Python 3.12+ recommended)
- **Local AI Provider**: Ollama (running model `qwen2.5:3b`)
- **RAM**: Minimum 8 GB (16 GB recommended for local LLM inference)

---

## ⚡ One-Command Quick Start

### 1. Clone Repository & Run Automatic Setup

```bash
# Navigate to project directory
cd AIJobHunter

# Run automated one-command setup
python scripts/setup.py
```

`setup.py` automatically:
- Creates required application folder structure (`data/`, `logs/`, `database/`, etc.)
- Generates `.env` from blueprint if missing
- Installs all Python baseline dependencies and `PySide6`
- Installs `Playwright` and Chromium headless browser binaries
- Initializes the async SQLite database schema
- Performs system health diagnostics

---

## 🚀 Running the Application

### 🖥️ 1. Launch Desktop GUI (Recommended)

```bash
python launch.py --gui
```
*Launches the PySide6 modern dark-mode application featuring 5 tabs: Dashboard, Job Search & Apply, Resume Intelligence, Application History, and Settings.*

### 🏥 2. Run Health Check & System Diagnostics

```bash
python launch.py --health
# or
python launch.py --diagnostics
```

### ⏰ 3. Run Background Scheduler Daemon

```bash
python launch.py --scheduler
```

### 💻 4. Run Interactive CLI Mode

```bash
python launch.py --cli
```

### ⚙️ 5. Validate Environment Configuration

```bash
python launch.py --check-config
```

---

## 🤖 Ollama Local AI Setup Guide

1. **Install Ollama**: Download from [https://ollama.com](https://ollama.com)
2. **Start Ollama Server**:
   ```bash
   ollama serve
   ```
3. **Pull Target LLM Model**:
   ```bash
   python scripts/download_model.py
   # or manually:
   ollama pull qwen2.5:3b
   ```

---

## 🧪 Running Automated Unit Tests

Run the full test suite (17/17 tests verifying Browser Engine, Portal Plugins, ATS Matcher, Resume Engine, Workflow Pipeline, and Scheduler):

```bash
python -c "import unittest; suite = unittest.TestLoader().discover('tests'); unittest.TextTestRunner(verbosity=2).run(suite)"
```

---

## ❓ Troubleshooting & FAQ

### Q: PySide6 GUI fails to open or throws an import error.
**A**: Run `pip install PySide6` or execute `python scripts/setup.py`.

### Q: Ollama local server unreachable.
**A**: Ensure Ollama is running (`ollama serve`) and listening at `http://localhost:11434`.

### Q: Playwright Chromium browser missing.
**A**: Run `python scripts/install_playwright.py` or `playwright install chromium`.

---

## 🔒 License
Distributed under the MIT License. See `LICENSE` for details.
