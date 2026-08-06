# 📦 AI Job Hunter Pro — Installation & Deployment Guide

## 📋 System Requirements

| Specification | Minimum Requirement | Recommended Requirement |
| :--- | :--- | :--- |
| **Operating System** | Windows 10/11 (64-bit), macOS 12+, Ubuntu 22.04+ | Windows 11 (64-bit) |
| **Python** | Python 3.10 | Python 3.12+ |
| **RAM** | 8 GB | 16 GB+ |
| **Storage** | 5 GB Free Disk Space | 10 GB Free SSD Storage |
| **AI Inference** | CPU (Ollama local server) | NVIDIA GPU (CUDA enabled for Ollama) |

---

## ⚡ Quick Start: One-Command Bootstrap

1. **Clone Repository**:
   ```bash
   git clone https://github.com/your-org/AIJobHunterPro.git
   cd AIJobHunterPro
   ```

2. **Execute One-Command Bootstrap Script**:
   ```bash
   python scripts/setup.py
   ```

3. **Verify Health & Dependencies**:
   ```bash
   python launch.py --health
   ```

4. **Launch PySide6 Desktop Application**:
   ```bash
   python launch.py --gui
   ```

---

## 🤖 Local AI Runtime Setup (Ollama)

AI Job Hunter Pro uses **Ollama** running the `qwen2.5:3b` model for zero-telemetry local LLM processing.

1. **Install Ollama**: Download the installer from [https://ollama.com](https://ollama.com).
2. **Start Ollama Service**:
   ```bash
   ollama serve
   ```
3. **Download Qwen Model**:
   ```bash
   python scripts/download_model.py
   # or manually:
   ollama pull qwen2.5:3b
   ```

---

## 🌐 Browser Automation Setup (Playwright)

1. `setup.py` automatically installs Playwright and Chromium binaries.
2. Manual installation if needed:
   ```bash
   python scripts/install_playwright.py
   # or:
   playwright install chromium
   ```
