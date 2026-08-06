# ⚠️ AI Job Hunter Pro — Known Limitations & Scope

This document details current operational limits and intentional design constraints of **AI Job Hunter Pro v1.0.0**.

---

## 🔒 1. Human-in-the-Loop Interlock Design
- **Constraint**: The browser automation engine is intentionally configured **never to click final application submit buttons** without human interaction.
- **Rationale**: Prevents accidental application submissions, ensuring candidates retain 100% control over submitted data.

---

## 🤖 2. Local Ollama LLM Requirement
- **Constraint**: Advanced AI resume tailoring and personalized summary generation rely on a local **Ollama** server running `qwen2.5:3b`.
- **Fallback**: If Ollama is offline or unavailable, the system automatically falls back to rule-based template generation to ensure uninterrupted workflow completion.

---

## 🌐 3. Portal Layout Changes
- **Constraint**: Job portals (e.g., LinkedIn, Greenhouse) occasionally update their web layouts or DOM element selectors.
- **Handling**: Plugin selector mappings are isolated in `app/plugins/` to allow rapid updates without modifying core workflow code.
