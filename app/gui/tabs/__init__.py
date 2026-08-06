"""GUI Tabs Package."""

from app.gui.tabs.applications_tab import ApplicationsTab
from app.gui.tabs.dashboard_tab import DashboardTab
from app.gui.tabs.job_search_tab import JobSearchTab
from app.gui.tabs.resume_tailor_tab import ResumeTailorTab
from app.gui.tabs.settings_tab import SettingsTab

__all__ = [
    "DashboardTab",
    "JobSearchTab",
    "ResumeTailorTab",
    "ApplicationsTab",
    "SettingsTab",
]
