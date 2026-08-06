"""Main Application Window GUI Module."""

import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from app.config.constants import APP_NAME, APP_VERSION
from app.gui.tabs.applications_tab import ApplicationsTab
from app.gui.tabs.dashboard_tab import DashboardTab
from app.gui.tabs.job_search_tab import JobSearchTab
from app.gui.tabs.resume_tailor_tab import ResumeTailorTab
from app.gui.tabs.settings_tab import SettingsTab


class MainWindow(QMainWindow):
    """Main application window for AI Job Hunter Pro desktop GUI."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.resize(1150, 750)
        self.setMinimumSize(900, 600)

        # Central Container
        central_widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)

        # Tab Widget
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(
            """
            QTabWidget::pane {
                border: 1px solid #3A3C42;
                background-color: #36393F;
                border-radius: 6px;
            }
            QTabBar::tab {
                background-color: #2F3136;
                color: #8E9297;
                font-weight: bold;
                padding: 10px 20px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #36393F;
                color: #00ADB5;
                border-bottom: 2px solid #00ADB5;
            }
            """
        )

        # Instantiate Tabs
        self.dashboard_tab = DashboardTab()
        self.job_search_tab = JobSearchTab()
        self.resume_tailor_tab = ResumeTailorTab()
        self.applications_tab = ApplicationsTab()
        self.settings_tab = SettingsTab()

        self.tabs.addTab(self.dashboard_tab, "Dashboard")
        self.tabs.addTab(self.job_search_tab, "Job Search & Apply")
        self.tabs.addTab(self.resume_tailor_tab, "Resume Intelligence")
        self.tabs.addTab(self.applications_tab, "Application History")
        self.tabs.addTab(self.settings_tab, "Settings")

        layout.addWidget(self.tabs)
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

        # Window Theme Styling
        self.setStyleSheet("QMainWindow { background-color: #202225; }")


from app.config.user_profile import is_first_run
from app.gui.dialogs.setup_wizard_dialog import SetupWizardDialog


def run_gui() -> None:
    """Launch PySide6 GUI Application."""
    app = QApplication(sys.argv)
    window = MainWindow()

    if is_first_run():
        wizard = SetupWizardDialog(window)
        wizard.exec()

    window.show()
    sys.exit(app.exec())
