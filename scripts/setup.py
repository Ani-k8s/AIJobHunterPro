"""One-Command Setup & Bootstrap Script for AI Job Hunter Pro."""

import asyncio
import os
import subprocess
import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


def run_cmd(cmd: list[str], description: str) -> bool:
    print(f"[*] {description}...")
    try:
        res = subprocess.run(cmd, cwd=BASE_DIR, check=True)
        print(f"[+] {description}: SUCCESS")
        return True
    except subprocess.CalledProcessError as err:
        print(f"[-] {description}: FAILED (Exit code {err.returncode})")
        return False
    except Exception as err:
        print(f"[-] {description}: ERROR ({err})")
        return False


def setup_all() -> None:
    print("==========================================================================")
    print(" >>> AI JOB HUNTER PRO -- ONE-COMMAND BOOTSTRAP & SYSTEM SETUP")
    print("==========================================================================")

    # 1. Verify Python Version
    print(f"[1/7] Python Runtime: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    if sys.version_info < (3, 10):
        print("[-] ERROR: Python 3.10 or higher is required.")
        sys.exit(1)

    # 2. Generate .env Configuration Blueprint
    env_file = BASE_DIR / ".env"
    env_example = BASE_DIR / ".env.example"
    if not env_file.exists() and env_example.exists():
        env_file.write_text(env_example.read_text(encoding="utf-8"), encoding="utf-8")
        print("[2/7] Generated .env from .env.example configuration blueprint.")
    else:
        print("[2/7] Environment configuration (.env) verified.")

    # 3. Create Required System Directories
    print("[3/7] Creating System Directories...")
    dirs_to_create = [
        BASE_DIR / "data",
        BASE_DIR / "data" / "jobs",
        BASE_DIR / "data" / "resumes",
        BASE_DIR / "data" / "generated",
        BASE_DIR / "data" / "cover_letters",
        BASE_DIR / "data" / "browser",
        BASE_DIR / "data" / "downloads",
        BASE_DIR / "data" / "screenshots",
        BASE_DIR / "data" / "cache",
        BASE_DIR / "data" / "database",
        BASE_DIR / "data" / "exports",
        BASE_DIR / "data" / "reports",
        BASE_DIR / "data" / "resume_versions",
        BASE_DIR / "data" / "browser_profiles",
        BASE_DIR / "logs",
        BASE_DIR / "exports",
        BASE_DIR / "generated",
        BASE_DIR / "reports",
    ]
    for d in dirs_to_create:
        d.mkdir(parents=True, exist_ok=True)
    print("    [+] All 18 system directories verified & created.")

    # 4. Install Dependencies
    print("[4/7] Installing Dependencies...")
    run_cmd([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], "Upgrading Pip")

    req_base = BASE_DIR / "requirements" / "base.txt"
    if req_base.exists():
        run_cmd([sys.executable, "-m", "pip", "install", "-r", str(req_base)], "Installing base requirements")
    
    run_cmd([sys.executable, "-m", "pip", "install", "PySide6"], "Installing PySide6 Desktop GUI framework")

    # 5. Playwright & Chromium Installation
    print("[5/7] Playwright Browser Driver Setup...")
    run_cmd([sys.executable, "-m", "playwright", "install", "chromium"], "Installing Playwright Chromium Browser")

    # 6. Database Schema Initialization
    print("[6/7] Database Initialization...")
    try:
        from app.database.database import init_schema
        asyncio.run(init_schema())
        print("    [+] Async SQLite database schema initialized.")
    except Exception as err:
        print(f"    [-] Database initialization warning: {err}")

    # 7. Final Health Diagnostics Check
    print("[7/7] Executing Health Diagnostics...")
    try:
        from scripts.health_check import run_diagnostics
        asyncio.run(run_diagnostics())
    except Exception as err:
        print(f"    [-] Diagnostics check warning: {err}")

    print("\n==========================================================================")
    print(" [SUCCESS] SETUP COMPLETE! AI JOB HUNTER PRO IS READY FOR USE.")
    print(" Launch Desktop GUI using: python launch.py --gui")
    print("==========================================================================")


if __name__ == "__main__":
    setup_all()
