"""Installation Verification Script for AI Job Hunter Pro."""

import sys
from pathlib import Path


def verify_all() -> bool:
    """Check Python version, critical imports, and required system files."""
    print("[1/5] Checking Python Version...")
    if sys.version_info < (3, 10):
        print(f"[-] ERROR: Python 3.10+ is required. Found: {sys.version}")
        return False
    print(f"[+] Python Version: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")

    print("[2/5] Checking Core Dependencies...")
    required_packages = [
        "pydantic",
        "pydantic_settings",
        "loguru",
        "rich",
        "sqlalchemy",
        "aiosqlite",
        "httpx",
        "playwright",
        "PySide6",
    ]
    missing = []
    for pkg in required_packages:
        try:
            __import__(pkg)
            print(f"  [+] {pkg}: OK")
        except ImportError:
            print(f"  [-] {pkg}: MISSING")
            missing.append(pkg)

    if missing:
        print(f"[-] Missing dependencies: {', '.join(missing)}")
        return False

    print("[3/5] Checking System Folders...")
    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    print(f"  [+] Data directory verified: {data_dir}")

    print("[4/5] Checking Environment Blueprint...")
    env_file = base_dir / ".env"
    env_example = base_dir / ".env.example"
    if not env_file.exists() and env_example.exists():
        env_file.write_text(env_example.read_text(encoding="utf-8"), encoding="utf-8")
        print("  [+] Generated .env from .env.example blueprint.")
    elif env_file.exists():
        print("  [+] .env configuration file present.")

    print("[5/5] Checking Database Schema...")
    try:
        from app.database.database import init_schema
        import asyncio
        asyncio.run(init_schema())
        print("  [+] SQLite database schema initialized successfully.")
    except Exception as err:
        print(f"  [-] Database init error: {err}")
        return False

    print("\n[SUCCESS] AI Job Hunter Pro installation verification complete.")
    return True


if __name__ == "__main__":
    success = verify_all()
    sys.exit(0 if success else 1)
