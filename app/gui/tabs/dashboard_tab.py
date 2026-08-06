"""Dashboard Tab GUI Module."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.gui.components.status_card import StatusCard


class DashboardTab(QWidget):
    """Overview dashboard displaying key metrics and recent automation activity."""

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout()
        layout.setSpacing(20)

        # Title
        header = QLabel("Dashboard Overview")
        header.setStyleSheet("font-size: 20px; font-weight: bold; color: #FFFFFF;")
        layout.addWidget(header)

        # Status Cards Layout
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)

        self.card_applied = StatusCard("Applications Submitted", "24", "#3BA55D")
        self.card_pending = StatusCard("Pending Review", "3", "#FAA61A")
        self.card_ats_score = StatusCard("Avg ATS Match", "87.4%", "#00ADB5")
        self.card_ai_status = StatusCard("Ollama AI Engine", "Online", "#5865F2")

        cards_layout.addWidget(self.card_applied)
        cards_layout.addWidget(self.card_pending)
        cards_layout.addWidget(self.card_ats_score)
        cards_layout.addWidget(self.card_ai_status)

        layout.addLayout(cards_layout)

        # Recent Activity Table
        table_label = QLabel("Recent Automation Pipeline Runs")
        table_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #B9BBBE;")
        layout.addWidget(table_label)

        self.table = QTableWidget(4, 5)
        self.table.setHorizontalHeaderLabels(["Company", "Job Title", "Portal", "ATS Score", "Status"])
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

        sample_data = [
            ["TechCorp Global", "Senior DevOps Engineer", "LinkedIn", "91.5%", "Submitted"],
            ["CloudScale Systems", "SRE Cloud Architect", "Greenhouse", "85.0%", "Pending Review"],
            ["Enterprise AI Inc", "Python Lead Developer", "Lever", "88.2%", "Submitted"],
            ["DataCore Solutions", "Cloud Infrastructure SRE", "Workday", "82.4%", "Submitted"],
        ]

        for row, cols in enumerate(sample_data):
            for col, val in enumerate(cols):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, col, item)

        layout.addWidget(self.table)
        self.setLayout(layout)
