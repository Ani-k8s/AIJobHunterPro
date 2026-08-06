"""System Configuration and AI Runtime Settings Tab GUI Module."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from app.config.settings import get_settings


class SettingsTab(QWidget):
    """System settings & local Ollama AI runtime configuration tab."""

    def __init__(self) -> None:
        super().__init__()
        settings = get_settings()
        layout = QVBoxLayout()
        layout.setSpacing(15)

        title = QLabel("System & AI Provider Configuration")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #FFFFFF;")
        layout.addWidget(title)

        # AI Runtime Box
        ai_group = QGroupBox("Local AI Provider (Ollama)")
        ai_group.setStyleSheet(
            "QGroupBox { color: #00ADB5; font-weight: bold; border: 1px solid #3A3C42; border-radius: 6px; margin-top: 10px; padding-top: 10px; }"
        )
        ai_form = QFormLayout()

        self.input_host = QLineEdit(settings.ollama_host)
        self.input_host.setStyleSheet("background-color: #202225; color: #FFFFFF; padding: 6px; border-radius: 4px;")

        self.input_model = QLineEdit(settings.ollama_model)
        self.input_model.setStyleSheet("background-color: #202225; color: #FFFFFF; padding: 6px; border-radius: 4px;")

        self.spin_timeout = QSpinBox()
        self.spin_timeout.setRange(5, 300)
        self.spin_timeout.setValue(settings.ollama_timeout_seconds)
        self.spin_timeout.setStyleSheet("background-color: #202225; color: #FFFFFF; padding: 6px; border-radius: 4px;")

        ai_form.addRow("Ollama Host URL:", self.input_host)
        ai_form.addRow("Target AI Model:", self.input_model)
        ai_form.addRow("Request Timeout (s):", self.spin_timeout)

        ai_group.setLayout(ai_form)
        layout.addWidget(ai_group)

        # Browser Automation Box
        browser_group = QGroupBox("Browser Automation & Safety Settings")
        browser_group.setStyleSheet(
            "QGroupBox { color: #00ADB5; font-weight: bold; border: 1px solid #3A3C42; border-radius: 6px; margin-top: 10px; padding-top: 10px; }"
        )
        b_form = QFormLayout()

        self.check_headless = QCheckBox("Run Browser in Headless Mode")
        self.check_headless.setChecked(settings.browser_headless)
        self.check_headless.setStyleSheet("color: #DCDDDE;")

        self.check_human_review = QCheckBox("Mandatory Human Review Pause Before Submission")
        self.check_human_review.setChecked(True)
        self.check_human_review.setStyleSheet("color: #DCDDDE;")

        b_form.addRow(self.check_headless)
        b_form.addRow(self.check_human_review)

        browser_group.setLayout(b_form)
        layout.addWidget(browser_group)

        # Save Button
        self.btn_save = QPushButton("Save Settings")
        self.btn_save.setStyleSheet(
            "background-color: #3BA55D; color: white; font-weight: bold; padding: 10px 20px; border-radius: 6px;"
        )
        layout.addWidget(self.btn_save)

        layout.addStretch()
        self.setLayout(layout)
