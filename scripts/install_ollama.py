"""Ollama Health Check and Helper Script."""

import shutil
import urllib.request
import sys


def check_ollama_installation() -> bool:
    """Check if Ollama CLI binary is accessible on system path or service is running."""
    ollama_path = shutil.which("ollama")
    if ollama_path:
        print(f"[+] Found Ollama binary on PATH: {ollama_path}")
    else:
        print("[!] Note: 'ollama' CLI binary not found in PATH.")

    print("[*] Testing HTTP connection to local Ollama server (http://localhost:11434)...")
    try:
        req = urllib.request.Request("http://localhost:11434/api/tags")
        with urllib.request.urlopen(req, timeout=3) as resp:
            if resp.status == 200:
                print("[+] Local Ollama server is ONLINE and responding at http://localhost:11434")
                return True
    except Exception:
        print("[-] Local Ollama server is not running or unreachable at http://localhost:11434.")
        print("[!] Download & install Ollama from https://ollama.com before using AI features.")
        return False

    return True


if __name__ == "__main__":
    check_ollama_installation()
