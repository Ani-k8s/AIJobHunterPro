# 📜 AI Job Hunter Pro — Changelog

All notable changes to **AI Job Hunter Pro** will be documented in this file.

## [1.0.0] - 2026-08-06

### Added
- **One-Command Bootstrap System**: Created `scripts/setup.py` for automated environment creation, Playwright Chromium downloads, directory setup, database initialization, and system health checks.
- **Desktop GUI**: Implemented PySide6 Desktop GUI dashboard with dark-theme styling, status metric cards, job search interface, resume tailor views, application tracking table, and interactive human review modal.
- **Resume Intelligence Service**: Automated master resume parsing (PDF/DOCX/TXT), zero-hallucination AI resume tailoring via Ollama `qwen2.5:3b`, native OpenXML DOCX rendering, formatted PDF rendering, and rule-based cover letter generation.
- **Browser Automation Engine**: Integrated Playwright browser manager with cookie persistence, exponential retry handling, screenshot failure logging, form auto-filling, and human-in-the-loop review interlock.
- **Portal Plugin System**: Modular adapters for 7 job portals (`LinkedIn`, `Greenhouse`, `Lever`, `Workday`, `Indeed`, `Foundit`, `Naukri`).
- **Async Database Layer**: SQLite storage powered by SQLAlchemy 2.0 with async connection pooling.
- **Unit Test Suite**: 17 unit/integration tests with 100% passing rate.
