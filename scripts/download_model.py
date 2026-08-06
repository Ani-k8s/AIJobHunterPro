"""Ollama Model Downloader Script."""

import subprocess
import sys


def download_qwen_model(model_name: str = "qwen2.5:3b") -> bool:
    """Trigger Ollama model pull for qwen2.5:3b."""
    print(f"[*] Triggering Ollama pull for model '{model_name}'...")
    try:
        res = subprocess.run(["ollama", "pull", model_name], check=True)
        print(f"[+] Model '{model_name}' pulled successfully.")
        return True
    except Exception as err:
        print(f"[-] Could not pull model automatically: {err}")
        print(f"[!] Run 'ollama pull {model_name}' manually in a terminal.")
        return False


if __name__ == "__main__":
    download_qwen_model()
