"""Human Review Modal Dialog GUI Component."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)


class ReviewModal(QDialog):
    """Modal dialog prompting user approval before application submission."""

    def __init__(self, job_title: str, company: str, details: str, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Human Review Required — AI Job Hunter Pro")
        self.setMinimumSize(500, 350)

        layout = QVBoxLayout()
        layout.setSpacing(15)

        title = QLabel(f"Review Application: {job_title} at {company}")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #00ADB5;")
        layout.addWidget(title)

        info = QLabel(
            "The automation engine has prepared the application form and tailored documents. "
            "Please review the details below before approving submission."
        )
        info.setWordWrap(True)
        info.setStyleSheet("color: #DCDDDE;")
        layout.addWidget(info)

        self.text_preview = QTextEdit()
        self.text_preview.setReadOnly(True)
        self.text_preview.setPlainText(details)
        self.text_preview.setStyleSheet(
            "background-color: #202225; color: #3ba55d; border: 1px solid #3A3C42; border-radius: 6px;"
        )
        layout.addWidget(self.text_preview)

        btn_layout = QHBoxLayout()

        self.btn_reject = QPushButton("Reject / Skip")
        self.btn_reject.setStyleSheet(
            "background-color: #ed4245; color: white; padding: 8px 16px; font-weight: bold; border-radius: 4px;"
        )
        self.btn_reject.clicked.connect(self.reject)

        self.btn_approve = QPushButton("Approve & Submit")
        self.btn_approve.setStyleSheet(
            "background-color: #3ba55d; color: white; padding: 8px 16px; font-weight: bold; border-radius: 4px;"
        )
        self.btn_approve.clicked.connect(self.accept)

        btn_layout.addWidget(self.btn_reject)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_approve)

        layout.addLayout(btn_layout)
        self.setLayout(layout)
        self.setStyleSheet("background-color: #36393F;")
