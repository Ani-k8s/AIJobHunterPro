"""Comprehensive System Diagnostics and Health Check Tool."""

import asyncio
import os
import shutil
import sys
import urllib.request
from pathlib import Path

base_dir = Path(__file__).resolve().parent.parent
if str(base_dir) not in sys.path:
    sys.path.insert(0, str(base_dir))


def print_status(name: str, status: bool, info: str = "") -> None:
    tag = "[  OK  ]" if status else "[FAILED]"
    color_prefix = "\033[92m" if status else "\033[91m"
    color_reset = "\033[0m"
    detail = f" - {info}" if info else ""
    print(f"{color_prefix}{tag}{color_reset} {name:<32}{detail}")


async def run_diagnostics() -> bool:
    print("\n==========================================================================")
    print(" >>> AI JOB HUNTER PRO -- SYSTEM HEALTH DIAGNOSTICS REPORT")
    print("==========================================================================")
    all_ok = True

    # 1. Python Environment
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    py_ok = sys.version_info >= (3, 10)
    print_status("Python Environment", py_ok, f"Version: {py_ver}")
    all_ok = all_ok and py_ok

    # 2. Disk Space
    stat = shutil.disk_usage(base_dir)
    free_gb = round(stat.free / (1024 ** 3), 2)
    disk_ok = free_gb >= 1.0
    print_status("Disk Space Availability", disk_ok, f"{free_gb} GB Free")
    all_ok = all_ok and disk_ok

    # 3. Environment Blueprint (.env)
    env_file = base_dir / ".env"
    print_status("Configuration (.env)", env_file.exists(), str(env_file))

    # 4. Critical Dependencies
    dependencies = [
        ("PySide6 (Desktop GUI)", "PySide6"),
        ("Playwright (Browser Driver)", "playwright"),
        ("SQLAlchemy 2.0 (ORM Engine)", "sqlalchemy"),
        ("Loguru (Logging Engine)", "loguru"),
        ("Pydantic Settings", "pydantic_settings"),
        ("HTTPX Async Client", "httpx"),
    ]
    for label, pkg in dependencies:
        try:
            __import__(pkg)
            print_status(label, True)
        except ImportError:
            print_status(label, False, "Not Installed")
            all_ok = False

    # 5. Database Connectivity
    try:
        from app.database.database import init_schema
        await init_schema()
        print_status("Async SQLite Database Engine", True, "Database Connected & Schema Ready")
    except Exception as err:
        print_status("Async SQLite Database Engine", False, str(err))
        all_ok = False

    # 6. Local Ollama Server
    ollama_ok = False
    try:
        req = urllib.request.Request("http://localhost:11434/api/tags")
        with urllib.request.urlopen(req, timeout=2) as resp:
            if resp.status == 200:
                ollama_ok = True
    except Exception:
        ollama_ok = False
    print_status("Local Ollama Server", ollama_ok, "http://localhost:11434")

    # 7. Workflow Engine Step Registry
    try:
        from app.workflow.registry import WorkflowRegistry
        from app.jobs.pipeline import register_standard_pipeline
        register_standard_pipeline()
        steps = WorkflowRegistry.get_steps()
        steps_ok = len(steps) >= 4
        print_status("Workflow Engine Pipeline", steps_ok, f"{len(steps)} Steps Registered")
    except Exception as err:
        print_status("Workflow Engine Pipeline", False, str(err))
        all_ok = False

    # 8. Portal Plugins Registry
    try:
        from app.plugins.registry import PluginRegistry
        plugins = PluginRegistry.list_plugins()
        plg_ok = len(plugins) >= 7
        print_status("Portal Plugin Registry", plg_ok, f"{len(plugins)} Plugins Active ({', '.join(plugins)})")
    except Exception as err:
        print_status("Portal Plugin Registry", False, str(err))
        all_ok = False

    print("==========================================================================")
    if all_ok:
        print(" \033[92m[SUCCESS] All core system diagnostic checks passed successfully!\033[0m")
    else:
        print(" \033[93m[WARNING] Some non-critical diagnostic items require attention.\033[0m")
    print("==========================================================================\n")

    return all_ok


if __name__ == "__main__":
    asyncio.run(run_diagnostics())
