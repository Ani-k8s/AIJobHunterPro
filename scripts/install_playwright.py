"""Playwright and Chromium Automator Script."""

import subprocess
import sys


def install_playwright_browsers() -> bool:
    """Install Playwright Python package and Chromium browser binary."""
    print("[1/2] Installing Playwright Chromium browser binaries...")
    try:
        cmd = [sys.executable, "-m", "playwright", "install", "chromium"]
        res = subprocess.run(cmd, check=True)
        print("[+] Playwright Chromium browser installed successfully.")
        return True
    except Exception as err:
        print(f"[-] Failed to install Playwright Chromium: {err}")
        return False


if __name__ == "__main__":
    success = install_playwright_browsers()
    sys.exit(0 if success else 1)
