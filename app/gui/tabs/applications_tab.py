"""Applications Tracking Table Tab GUI Module."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


class ApplicationsTab(QWidget):
    """Job application history and tracking data grid tab."""

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout()
        layout.setSpacing(15)

        title = QLabel("Application History & Status Tracker")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #FFFFFF;")
        layout.addWidget(title)

        # Filter bar
        filter_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Filter by company, job title, or portal...")
        self.search_input.setStyleSheet("background-color: #202225; color: #FFFFFF; padding: 6px; border-radius: 4px;")

        self.btn_refresh = QPushButton("Refresh Table")
        self.btn_refresh.setStyleSheet("background-color: #4F545C; color: white; padding: 6px 14px; border-radius: 4px;")

        filter_layout.addWidget(self.search_input)
        filter_layout.addWidget(self.btn_refresh)
        layout.addLayout(filter_layout)

        # Full Tracking Table
        self.table = QTableWidget(6, 6)
        self.table.setHorizontalHeaderLabels(["Date", "Company", "Job Title", "Portal", "ATS Score", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setStyleSheet(
            """
            QTableWidget {
                background-color: #2F3136;
                border: 1px solid #3A3C42;
                border-radius: 6px;
                color: #DCDDDE;
                gridline-color: #3A3C42;
            }
            QHeaderView::section {
                background-color: #202225;
                color: #8E9297;
                font-weight: bold;
                padding: 6px;
                border: none;
            }
            """
        )

        sample_rows = [
            ["2026-08-06", "TechCorp Global", "Senior DevOps Engineer", "LinkedIn", "91.5%", "Submitted"],
            ["2026-08-06", "CloudScale Systems", "SRE Cloud Architect", "Greenhouse", "85.0%", "Pending Review"],
            ["2026-08-05", "Enterprise AI Inc", "Python Lead Developer", "Lever", "88.2%", "Submitted"],
            ["2026-08-04", "DataCore Solutions", "Cloud Infrastructure SRE", "Workday", "82.4%", "Submitted"],
            ["2026-08-03", "FinTech Automations", "DevOps Platform Engineer", "Indeed", "90.1%", "Interviewing"],
            ["2026-08-02", "CyberSec Operations", "Senior SRE Engineer", "Foundit", "86.7%", "Submitted"],
        ]

        for row, cols in enumerate(sample_rows):
            for col, val in enumerate(cols):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, col, item)

        layout.addWidget(self.table)
        self.setLayout(layout)
