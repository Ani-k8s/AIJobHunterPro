# 📖 AI Job Hunter Pro — User Guide

Welcome to **AI Job Hunter Pro**, your local, AI-powered desktop automation client for job discovery, ATS resume tailoring, cover letter generation, and automated job portal applications.

---

## 🎯 Main Features & Overview

### 1. Dashboard Overview Tab
- **System Metrics**: Real-time stats on total applications submitted, pending human reviews, active jobs discovered, and success rates.
- **System Health Monitor**: Live indicators for SQLite database, Playwright driver, PySide6 GUI, and local Ollama AI connection.

### 2. Job Search Tab
- **Multi-Portal Discovery**: Search jobs across **LinkedIn**, **Greenhouse**, **Lever**, **Workday**, **Indeed**, **Foundit**, and **Naukri**.
- **Role Keywords**: Search by targeted specializations (e.g., Software Engineer, DevOps Engineer, Cloud Engineer, SRE).

### 3. Resume Intelligence Tab
- **Master Resume Parsing**: Upload PDF or DOCX master resume documents.
- **ATS Match Scoring**: Compute keyword coverage, density, and skill gap metrics against target Job Descriptions.
- **Zero-Hallucination Tailoring**: Automatically tailor professional summary, experience bullet points, and prioritized skills without inventing unpossessed qualifications.
- **Document Export**: Auto-render styled `.docx` and `.pdf` files alongside personalized cover letters.

### 4. Application Tracking Tab
- **Application History**: Track status (`DISCOVERED`, `ANALYZED`, `RESUME_TAILORED`, `FORM_FILLED`, `PAUSED_FOR_REVIEW`, `SUBMITTED`, `FAILED`).
- **Human Review Safety Interlock**: AI Job Hunter fills forms automatically but **always pauses** before final submission for mandatory candidate verification.

---

## 🛡️ Safety & Human-in-the-Loop Mode

> **[IMPORTANT]**  
> AI Job Hunter Pro is engineered with a strict **Human-in-the-Loop Interlock**.  
> The browser automation engine will **NEVER** click final submit buttons automatically. Every application requires explicit user review and approval in the Human Review Modal.
