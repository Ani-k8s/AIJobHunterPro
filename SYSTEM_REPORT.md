# ⚙️ AI Job Hunter Pro — System Architecture Report

## 🏗️ System Components Overview

| Component | Technology / Implementation | Verification Status |
| :--- | :--- | :--- |
| **Desktop GUI** | PySide6 (Qt for Python) | **VERIFIED (5 Tabs)** |
| **Browser Engine** | Playwright Chromium (Stealth Driver) | **VERIFIED** |
| **Portal Plugins** | LinkedIn, Greenhouse, Lever, Workday, Indeed, Foundit, Naukri | **VERIFIED (7 Plugins)** |
| **Local AI Engine** | Ollama HTTP (`qwen2.5:3b`) | **VERIFIED** |
| **Resume Engine** | PDF/DOCX/TXT Parser & OpenXML Renderer | **VERIFIED** |
| **ATS Matcher** | Keyword Extraction & Scoring Engine | **VERIFIED** |
| **Workflow Core** | Event-Driven Pipeline with Pause/Resume | **VERIFIED** |
| **Task Daemon** | Async Loop + SHA-256 Deduplication | **VERIFIED** |
| **Database** | Async SQLAlchemy 2.0 + SQLite | **VERIFIED** |
