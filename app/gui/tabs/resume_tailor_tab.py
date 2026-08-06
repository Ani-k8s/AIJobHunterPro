"""Resume Intelligence & Tailoring Tab GUI Module."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class ResumeTailorTab(QWidget):
    """Interactive ATS Keyword Analysis & Document Tailoring Tab."""

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout()
        layout.setSpacing(15)

        title = QLabel("Resume Intelligence & Document Tailoring Studio")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #FFFFFF;")
        layout.addWidget(title)

        # File Selection Row
        file_layout = QHBoxLayout()
        self.input_resume_path = QLineEdit()
        self.input_resume_path.setPlaceholderText("Select Master Resume file (.pdf, .docx, .txt)...")
        self.input_resume_path.setStyleSheet("background-color: #202225; color: #FFFFFF; padding: 6px; border-radius: 4px;")

        self.btn_browse = QPushButton("Browse...")
        self.btn_browse.setStyleSheet("background-color: #4F545C; color: white; padding: 6px 12px; border-radius: 4px;")
        self.btn_browse.clicked.connect(self._on_browse_resume)

        file_layout.addWidget(QLabel("Master Resume:"))
        file_layout.addWidget(self.input_resume_path)
        file_layout.addWidget(self.btn_browse)

        layout.addLayout(file_layout)

        # Job Description Input
        jd_label = QLabel("Target Job Description (Text or URL):")
        jd_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #B9BBBE;")
        layout.addWidget(jd_label)

        self.text_jd = QTextEdit()
        self.text_jd.setPlaceholderText("Paste target Job Description or job posting URL here...")
        self.text_jd.setStyleSheet("background-color: #202225; color: #FFFFFF; border: 1px solid #3A3C42; border-radius: 6px;")
        layout.addWidget(self.text_jd)

        # Analyze & Tailor Button
        self.btn_tailor = QPushButton("Run ATS Analysis & Generate Tailored Documents")
        self.btn_tailor.setStyleSheet(
            "background-color: #00ADB5; color: white; font-weight: bold; padding: 10px 20px; border-radius: 6px;"
        )
        layout.addWidget(self.btn_tailor)

        # Results Display
        result_label = QLabel("Generated Intelligence & Tailored Output Preview")
        result_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #B9BBBE;")
        layout.addWidget(result_label)

        self.text_result = QTextEdit()
        self.text_result.setReadOnly(True)
        self.text_result.setStyleSheet(
            "background-color: #1E1F22; color: #DCDDDE; font-family: 'Consolas', monospace; border: 1px solid #3A3C42; border-radius: 6px;"
        )
        layout.addWidget(self.text_result)

        self.setLayout(layout)

    def _on_browse_resume(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Master Resume", "", "Resume Files (*.pdf *.docx *.txt)"
        )
        if file_path:
            self.input_resume_path.setText(file_path)
