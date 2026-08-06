"""First-Run Experience Setup Wizard GUI Dialog."""

from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.config.user_profile import UserProfile, load_user_profile, save_user_profile


class SetupWizardDialog(QDialog):
    """First-Run setup wizard dialog for single candidate pre-configuration."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("AI Job Hunter Pro — Personal Setup Wizard")
        self.resize(750, 550)
        self.setStyleSheet(
            """
            QDialog {
                background-color: #202225;
                color: #FFFFFF;
            }
            QLabel {
                color: #DCDDDE;
            }
            QLineEdit, QTextEdit {
                background-color: #2F3136;
                border: 1px solid #3A3C42;
                border-radius: 4px;
                padding: 6px;
                color: #FFFFFF;
            }
            QPushButton {
                background-color: #00ADB5;
                color: #FFFFFF;
                font-weight: bold;
                padding: 8px 16px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #008B92;
            }
            """
        )

        self.profile = load_user_profile()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # Header Title
        title_label = QLabel("Welcome to AI Job Hunter Pro")
        title_label.setStyleSheet("font-size: 22px; font-weight: bold; color: #00ADB5;")
        subtitle_label = QLabel("Let's configure your personal candidate profile for 1-click job search & applications.")
        subtitle_label.setStyleSheet("font-size: 13px; color: #B9BBBE; margin-bottom: 10px;")

        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)

        # Form Layout
        form = QFormLayout()
        form.setSpacing(12)

        self.name_edit = QLineEdit(self.profile.full_name)
        self.email_edit = QLineEdit(self.profile.email)
        self.phone_edit = QLineEdit(self.profile.phone)
        self.linkedin_edit = QLineEdit(self.profile.linkedin_url)
        self.github_edit = QLineEdit(self.profile.github_url)
        self.portfolio_edit = QLineEdit(self.profile.portfolio_url)

        self.roles_edit = QLineEdit(", ".join([self.profile.primary_role] + self.profile.secondary_roles))
        self.exp_edit = QLineEdit(self.profile.preferred_experience)
        self.locations_edit = QLineEdit(", ".join(self.profile.preferred_locations))

        # Master Resume Selection
        resume_layout = QHBoxLayout()
        self.resume_path_edit = QLineEdit(self.profile.master_resume_path)
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self._browse_resume)
        resume_layout.addWidget(self.resume_path_edit)
        resume_layout.addWidget(browse_btn)

        form.addRow("Full Name:", self.name_edit)
        form.addRow("Email Address:", self.email_edit)
        form.addRow("Phone Number:", self.phone_edit)
        form.addRow("LinkedIn URL:", self.linkedin_edit)
        form.addRow("GitHub URL:", self.github_edit)
        form.addRow("Portfolio URL:", self.portfolio_edit)
        form.addRow("Target Roles:", self.roles_edit)
        form.addRow("Target Experience:", self.exp_edit)
        form.addRow("Preferred Locations:", self.locations_edit)
        form.addRow("Master Resume:", resume_layout)

        layout.addLayout(form)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.save_btn = QPushButton("Complete Setup & Start")
        self.save_btn.setStyleSheet("background-color: #3BA55D; font-size: 14px; padding: 10px 20px;")
        self.save_btn.clicked.connect(self._save_and_finish)
        btn_layout.addWidget(self.save_btn)

        layout.addLayout(btn_layout)

    def _browse_resume() -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Master Resume File", "", "Resume Files (*.txt *.pdf *.docx)"
        )
        if file_path:
            self.resume_path_edit.setText(file_path)

    def _save_and_finish(self) -> None:
        self.profile.full_name = self.name_edit.text().strip() or "John Doe"
        self.profile.email = self.email_edit.text().strip() or "john.doe@example.com"
        self.profile.phone = self.phone_edit.text().strip() or "+1 555-019-2831"
        self.profile.linkedin_url = self.linkedin_edit.text().strip()
        self.profile.github_url = self.github_edit.text().strip()
        self.profile.portfolio_url = self.portfolio_edit.text().strip()

        roles = [r.strip() for r in self.roles_edit.text().split(",") if r.strip()]
        if roles:
            self.profile.primary_role = roles[0]
            self.profile.secondary_roles = roles[1:]

        self.profile.preferred_experience = self.exp_edit.text().strip()
        self.profile.preferred_locations = [l.strip() for l in self.locations_edit.text().split(",") if l.strip()]
        self.profile.master_resume_path = self.resume_path_edit.text().strip()
        self.profile.first_run_completed = True

        save_user_profile(self.profile)
        QMessageBox.information(
            self,
            "Setup Complete",
            f"Welcome, {self.profile.full_name}!\n\nYour profile and master resume settings have been successfully saved.",
        )
        self.accept()
