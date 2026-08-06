"""AI Runtime System Diagnostics Module.

Detects system hardware metrics (RAM, CPU, OS), checks Ollama binary CLI presence,
and compiles holistic system diagnostic reports.
"""

import os
import platform
import shutil
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from loguru import logger

from app.ai.runtime.health import HealthCheckResult, HealthStatus


@dataclass
class HardwareSpecs:
    """Hardware system metrics."""

    os_name: str
    os_version: str
    python_version: str
    cpu_count: int
    total_ram_gb: float
    available_ram_gb: float
    is_ollama_cli_installed: bool
    ollama_binary_path: str | None = None


@dataclass
class DiagnosticReport:
    """Complete diagnostic report payload for AI runtime."""

    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    hardware: HardwareSpecs | None = None
    health: HealthCheckResult | None = None
    installed_models: list[str] = field(default_factory=list)
    recommended_model: str | None = None
    active_model: str | None = None
    is_ready: bool = False
    diagnostic_summary: str = ""
    details: dict[str, Any] = field(default_factory=dict)


class SystemDiagnostics:
    """Detects system hardware environment and CLI binaries."""

    @staticmethod
    def get_system_ram_gb() -> tuple[float, float]:
        """Detect total and available system RAM in Gigabytes cleanly across platforms.

        Returns:
            tuple[float, float]: (total_ram_gb, available_ram_gb)
        """
        # 1. Try psutil if available
        try:
            import psutil  # type: ignore

            mem = psutil.virtual_memory()
            total_gb = round(mem.total / (1024**3), 2)
            available_gb = round(mem.available / (1024**3), 2)
            return total_gb, available_gb
        except ImportError:
            pass

        # 2. Windows ctypes fallback
        if sys.platform == "win32":
            try:
                import ctypes

                class MEMORYSTATUSEX(ctypes.Structure):
                    _fields_ = [
                        ("dwLength", ctypes.c_ulong),
                        ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong),
                        ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong),
                        ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong),
                        ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
                    ]

                stat = MEMORYSTATUSEX()
                stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
                ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))

                total_gb = round(stat.ullTotalPhys / (1024**3), 2)
                available_gb = round(stat.ullAvailPhys / (1024**3), 2)
                return total_gb, available_gb
            except Exception as err:
                logger.debug(f"Windows memory detection fallback failed: {err}")

        # 3. Linux /proc/meminfo fallback
        elif sys.platform.startswith("linux"):
            try:
                with open("/proc/meminfo") as f:
                    lines = f.readlines()
                mem_dict = {}
                for line in lines:
                    parts = line.split(":")
                    if len(parts) == 2:
                        key = parts[0].strip()
                        val = parts[1].split()[0].strip()
                        mem_dict[key] = int(val)

                total_kb = mem_dict.get("MemTotal", 16777216)
                avail_kb = mem_dict.get("MemAvailable", mem_dict.get("MemFree", 8388608))
                return round(total_kb / (1024**2), 2), round(avail_kb / (1024**2), 2)
            except Exception as err:
                logger.debug(f"Linux /proc/meminfo fallback failed: {err}")

        # Default fallback estimate (16GB total / 8GB available)
        logger.warning("Could not accurately query system RAM. Falling back to default baseline (16GB).")
        return 16.0, 8.0

    @classmethod
    def collect_hardware_specs(cls) -> HardwareSpecs:
        """Gather hardware specifications and CLI installation status."""
        total_ram, avail_ram = cls.get_system_ram_gb()
        ollama_bin = shutil.which("ollama")

        return HardwareSpecs(
            os_name=platform.system(),
            os_version=platform.version(),
            python_version=platform.python_version(),
            cpu_count=os.cpu_count() or 4,
            total_ram_gb=total_ram,
            available_ram_gb=avail_ram,
            is_ollama_cli_installed=ollama_bin is not None,
            ollama_binary_path=ollama_bin,
        )
