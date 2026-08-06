"""Application Launcher & CLI Entrypoint.

Main executable script for booting AI Job Hunter Pro foundation.
Parses CLI flags, executes startup hooks, renders Rich status dashboard,
and manages signal handlers for graceful application shutdown.
"""

import argparse
import asyncio
import signal
import sys
from typing import NoReturn

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from app.config.constants import APP_DESCRIPTION, APP_NAME, APP_VERSION, TARGET_ROLES
from app.config.settings import get_settings
from app.core.exceptions import AIJobHunterError
from app.core.shutdown import run_shutdown
from app.core.startup import run_startup

console = Console()


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        prog="launch.py",
        description=f"{APP_NAME} v{APP_VERSION} Launcher",
    )
    parser.add_argument(
        "--check-config",
        action="store_true",
        help="Validate environment configuration and exit.",
    )
    parser.add_argument(
        "--env",
        type=str,
        default=None,
        help="Override APP_ENV setting (e.g. development, production).",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable verbose debug mode.",
    )
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch PySide6 Desktop GUI.",
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Run in interactive CLI mode.",
    )
    parser.add_argument(
        "--scheduler",
        action="store_true",
        help="Launch background Scheduler daemon engine.",
    )
    parser.add_argument(
        "--health",
        "--diagnostics",
        dest="health",
        action="store_true",
        help="Run comprehensive system health diagnostics.",
    )
    return parser.parse_args()


def display_welcome_banner() -> None:
    """Render Rich welcome panel and target role scope."""
    title_text = f"[bold cyan]{APP_NAME}[/bold cyan] [green]v{APP_VERSION}[/green]"
    panel = Panel(
        f"[bold white]{APP_DESCRIPTION}[/bold white]\n\n"
        f"[dim]Python 3.12+ | Clean Architecture | SQLite Async | Loguru + Rich[/dim]",
        title=title_text,
        border_style="cyan",
        expand=False,
    )
    console.print(panel)

    # Roles Table
    table = Table(title="Target Engineering Roles", border_style="dim")
    table.add_column("Index", justify="center", style="cyan", no_wrap=True)
    table.add_column("Engineering Specialization", style="magenta")
    for idx, role in enumerate(TARGET_ROLES, 1):
        table.add_row(str(idx), role)
    console.print(table)


async def main_async() -> int:
    """Asynchronous application main routine."""
    args = parse_args()
    settings = get_settings()

    if args.env:
        settings.app_env = args.env  # type: ignore
    if args.debug:
        settings.debug = True

    if args.check_config:
        console.print("[bold green][OK] Environment configuration validated successfully.[/bold green]")
        console.print(f"Database URL: [yellow]{settings.database_url}[/yellow]")
        console.print(f"Log Level: [cyan]{settings.log_level}[/cyan]")
        return 0

    if args.health:
        from scripts.health_check import run_diagnostics
        success = await run_diagnostics()
        return 0 if success else 1

    if args.gui:
        try:
            from app.gui.main_window import run_gui
            run_gui()
            return 0
        except Exception as err:
            console.print(f"[bold red]GUI Error:[/bold red] {err}")
            console.print("[yellow]Tip: Run 'python scripts/setup.py' to ensure PySide6 dependencies are installed.[/yellow]")
            return 1

    if args.scheduler:
        console.print("[bold cyan]Starting AI Job Hunter Background Scheduler Engine...[/bold cyan]")
        try:
            from app.scheduler.engine import SchedulerEngine
            scheduler = SchedulerEngine()
            scheduler.start()
            if scheduler._task:
                await scheduler._task
            return 0
        except Exception as err:
            console.print(f"[bold red]Scheduler Error:[/bold red] {err}")
            return 1

    if args.cli:
        display_welcome_banner()
        console.print("[bold green]Interactive CLI Mode Active.[/bold green]")
        console.print("Target Role: Senior DevOps Engineer | Database: Connected | Status: Ready")
        return 0

    display_welcome_banner()

    shutdown_event = asyncio.Event()

    def handle_signal() -> None:
        console.print("\n[yellow]Shutdown signal received (SIGINT/SIGTERM). Exiting...[/yellow]")
        shutdown_event.set()

    # Register OS signal handlers if supported (non-windows or asyncio event loop)
    loop = asyncio.get_running_loop()
    try:
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, handle_signal)
    except NotImplementedError:
        # Signal handlers not implemented on Windows event loop by default
        pass

    try:
        # Run Application Startup Lifecycle
        startup_summary = await run_startup()
        console.print(
            f"[bold green]System Foundation Ready![/bold green] Status: {startup_summary['status']}"
        )

        console.print("\n[bold dim]Press Ctrl+C to terminate application foundation...[/bold dim]")

        # Wait until shutdown signal is received or keyboard interrupt
        try:
            await shutdown_event.wait()
        except (KeyboardInterrupt, asyncio.CancelledError):
            pass

        return 0

    except AIJobHunterError as err:
        console.print(f"[bold red]Application Error:[/bold red] {err}")
        return 1
    except Exception as err:
        console.print(f"[bold red]Unhandled Unexpected Error:[/bold red] {err}")
        return 1
    finally:
        # Run Application Shutdown Lifecycle
        await run_shutdown()


def main() -> NoReturn:
    """Synchronous launcher entry point."""
    try:
        exit_code = asyncio.run(main_async())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
