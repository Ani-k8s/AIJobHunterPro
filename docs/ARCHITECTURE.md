# 🏛️ AI Job Hunter Pro — System Architecture & Design

## 🏗️ Layered Architecture Diagram

```
+-------------------------------------------------------------------+
|                     PySide6 Desktop Application                   |
|  (Dashboard, Job Search, Resume Tailor, Applications, Settings)  |
+-------------------------------------------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                        Workflow Engine                            |
| (WorkflowState, Context, Executor, Events, Logger, History Store)  |
+-------------------------------------------------------------------+
       |                          |                         |
       v                          v                         v
+--------------+        +-------------------+     +------------------+
| AI Runtime   |        | Browser Automation|     | Plugin Registry  |
| (Ollama,     |        | (Playwright, Form |     | (LinkedIn,       |
|  qwen2.5:3b, |        |  Filler, Review   |     |  Greenhouse,     |
|  Prompts)    |        |  Interlock)       |     |  Lever, Workday) |
+--------------+        +-------------------+     +------------------+
       |                          |                         |
       +--------------------------+-------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                  SQLAlchemy 2.0 Async Storage                     |
|           SQLite Database (./data/database/ai_job_hunter.db)      |
+-------------------------------------------------------------------+
```

---

## 🔒 Security & Data Privacy

1. **Zero External Telemetry**: Local AI inference via Ollama (`qwen2.5:3b`); candidate resume data never leaves the host machine.
2. **Path Traversal Protection**: File paths are strictly validated against base data directories.
3. **Human-in-the-Loop Interlock**: Final portal submit triggers are blocked until explicitly confirmed by candidate user interface input.
