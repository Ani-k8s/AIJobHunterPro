"""Metric Status Card GUI Component."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class StatusCard(QWidget):
    """Reusable metric status card widget with modern dark theme styling."""

    def __init__(self, title: str, value: str, accent_color: str = "#00ADB5") -> None:
        super().__init__()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)

        self.title_label = QLabel(title.upper())
        self.title_label.setStyleSheet("font-size: 11px; font-weight: bold; color: #8E9297;")

        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(
            f"font-size: 24px; font-weight: bold; color: {accent_color}; font-family: 'Segoe UI', sans-serif;"
        )

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        self.setLayout(layout)

        self.setStyleSheet(
            """
            QWidget {
                background-color: #2F3136;
                border: 1px solid #3A3C42;
                border-radius: 8px;
            }
            """
        )

    def set_value(self, new_value: str) -> None:
        self.value_label.setText(new_value)
