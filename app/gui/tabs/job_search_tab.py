"""Job Search and Bulk Automation Tab GUI Module."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class JobSearchTab(QWidget):
    """Job search parameters, portal selection, and execution control tab."""

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout()
        layout.setSpacing(15)

        title = QLabel("Automated Job Search & Application Launcher")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #FFFFFF;")
        layout.addWidget(title)

        group = QGroupBox("Search Parameters")
        group.setStyleSheet(
            "QGroupBox { color: #00ADB5; font-weight: bold; border: 1px solid #3A3C42; border-radius: 6px; margin-top: 10px; padding-top: 10px; }"
        )
        form = QFormLayout()

        self.input_role = QLineEdit("Senior DevOps Engineer")
        self.input_role.setStyleSheet("background-color: #202225; color: #FFFFFF; padding: 6px; border-radius: 4px;")

        self.input_location = QLineEdit("Remote")
        self.input_location.setStyleSheet("background-color: #202225; color: #FFFFFF; padding: 6px; border-radius: 4px;")

        self.combo_portal = QComboBox()
        self.combo_portal.addItems(["LinkedIn", "Greenhouse", "Lever", "Workday", "Indeed", "Foundit", "Naukri"])
        self.combo_portal.setStyleSheet("background-color: #202225; color: #FFFFFF; padding: 6px; border-radius: 4px;")

        self.spin_limit = QSpinBox()
        self.spin_limit.setRange(1, 50)
        self.spin_limit.setValue(10)
        self.spin_limit.setStyleSheet("background-color: #202225; color: #FFFFFF; padding: 6px; border-radius: 4px;")

        form.addRow("Role / Target Keyword:", self.input_role)
        form.addRow("Location Filter:", self.input_location)
        form.addRow("Target Portal:", self.combo_portal)
        form.addRow("Max Job Limit:", self.spin_limit)

        group.setLayout(form)
        layout.addWidget(group)

        # Execution Controls
        btn_layout = QHBoxLayout()
        self.btn_start = QPushButton("Start Automation Search Pass")
        self.btn_start.setStyleSheet(
            "background-color: #00ADB5; color: white; font-weight: bold; padding: 10px 20px; border-radius: 6px;"
        )

        self.btn_stop = QPushButton("Pause Engine")
        self.btn_stop.setStyleSheet(
            "background-color: #ED4245; color: white; font-weight: bold; padding: 10px 20px; border-radius: 6px;"
        )

        btn_layout.addWidget(self.btn_start)
        btn_layout.addWidget(self.btn_stop)
        btn_layout.addStretch()

        layout.addLayout(btn_layout)

        # Output Log Console
        log_label = QLabel("Live Automation Execution Console Output")
        log_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #B9BBBE;")
        layout.addWidget(log_label)

        self.console_log = QTextEdit()
        self.console_log.setReadOnly(True)
        self.console_log.setPlainText(
            "[INFO] Ready to search for target engineering roles.\n"
            "[INFO] Browser Engine: Headless mode, persistent cookies enabled.\n"
            "[INFO] Safety Interlock: Human-in-the-loop review enabled prior to submit.\n"
        )
        self.console_log.setStyleSheet(
            "background-color: #1E1F22; color: #3BA55D; font-family: 'Consolas', monospace; border: 1px solid #3A3C42; border-radius: 6px;"
        )
        layout.addWidget(self.console_log)

        self.setLayout(layout)
