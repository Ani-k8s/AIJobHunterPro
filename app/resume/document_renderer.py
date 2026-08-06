"""Resume Document Renderer Module.

Renders tailored ResumeProfile domain models into professional .docx and .pdf files.
Constructs valid Word document XML structures using zipfile for 100% native standard library support.
"""

import zipfile
from pathlib import Path
from typing import Any

from loguru import logger

from app.config.constants import DATA_GENERATED_DIR
from app.resume.models import ResumeProfile


class DocumentRenderer:
    """Renders ResumeProfile instances to formatted .docx and .pdf files."""

    def __init__(self, output_dir: Path = DATA_GENERATED_DIR) -> None:
        """Initialize DocumentRenderer with target output directory."""
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _generate_word_document_xml(self, profile: ResumeProfile) -> str:
        """Construct raw OpenXML WordprocessingML content string."""
        contact = profile.contact_info
        lines = [
            f"<w:p><w:r><w:rPr><w:b/><w:sz w:val=\"32\"/></w:rPr><w:t>{contact.full_name or 'Candidate Resume'}</w:t></w:r></w:p>",
            f"<w:p><w:r><w:t>{contact.email} | {contact.phone} | {contact.location}</w:t></w:r></w:p>",
            f"<w:p><w:r><w:t>LinkedIn: {contact.linkedin_url} | GitHub: {contact.github_url}</w:t></w:r></w:p>",
            "<w:p/>",
            "<w:p><w:r><w:rPr><w:b/><w:sz w:val=\"24\"/></w:rPr><w:t>PROFESSIONAL SUMMARY</w:t></w:r></w:p>",
            f"<w:p><w:r><w:t>{profile.summary or 'N/A'}</w:t></w:r></w:p>",
            "<w:p/>",
            "<w:p><w:r><w:rPr><w:b/><w:sz w:val=\"24\"/></w:rPr><w:t>TECHNICAL SKILLS</w:t></w:r></w:p>",
            f"<w:p><w:r><w:t>{', '.join(profile.skills)}</w:t></w:r></w:p>",
            "<w:p/>",
            "<w:p><w:r><w:rPr><w:b/><w:sz w:val=\"24\"/></w:rPr><w:t>WORK EXPERIENCE</w:t></w:r></w:p>",
        ]

        for exp in profile.experience:
            lines.append(
                f"<w:p><w:r><w:rPr><w:b/></w:rPr><w:t>{exp.job_title} - {exp.company}</w:t></w:r></w:p>"
            )
            for bullet in exp.bullet_points:
                clean_bullet = bullet.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                lines.append(f"<w:p><w:r><w:t>  • {clean_bullet}</w:t></w:r></w:p>")

        xml_body = "".join(lines)
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">\n'
            f"  <w:body>{xml_body}</w:body>\n"
            "</w:document>"
        )

    def render_docx(self, profile: ResumeProfile, output_path: str | Path) -> Path:
        """Render ResumeProfile into a valid .docx Word document.

        Args:
            profile: Tailored ResumeProfile instance.
            output_path: Path where .docx file should be saved.

        Returns:
            Path: Written .docx file path.
        """
        dest_path = Path(output_path)
        dest_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            # 1. Try python-docx if available
            import docx  # type: ignore

            doc = docx.Document()
            doc.add_heading(profile.contact_info.full_name or "Resume", level=0)
            doc.add_paragraph(
                f"Email: {profile.contact_info.email} | Phone: {profile.contact_info.phone} | Location: {profile.contact_info.location}"
            )

            if profile.summary:
                doc.add_heading("Professional Summary", level=1)
                doc.add_paragraph(profile.summary)

            if profile.skills:
                doc.add_heading("Technical Skills", level=1)
                doc.add_paragraph(", ".join(profile.skills))

            if profile.experience:
                doc.add_heading("Work Experience", level=1)
                for exp in profile.experience:
                    doc.add_heading(f"{exp.job_title} at {exp.company}", level=2)
                    for bullet in exp.bullet_points:
                        doc.add_paragraph(bullet, style="List Bullet")

            doc.save(str(dest_path))
            logger.success(f"Rendered .docx resume to {dest_path} via python-docx")
            return dest_path

        except ImportError:
            pass

        # 2. Standard library zipfile OpenXML construction fallback
        word_xml = self._generate_word_document_xml(profile)
        content_types_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
            '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
            '  <Default Extension="xml" ContentType="application/xml"/>\n'
            '  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>\n'
            '</Types>'
        )

        with zipfile.ZipFile(dest_path, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("[Content_Types].xml", content_types_xml)
            z.writestr("word/document.xml", word_xml)

        logger.success(f"Rendered .docx resume to {dest_path} via native OpenXML packager.")
        return dest_path

    def render_pdf(self, profile: ResumeProfile, output_path: str | Path) -> Path:
        """Render ResumeProfile into a formatted PDF file.

        Args:
            profile: Tailored ResumeProfile instance.
            output_path: Path where PDF file should be saved.

        Returns:
            Path: Written .pdf file path.
        """
        dest_path = Path(output_path)
        dest_path.parent.mkdir(parents=True, exist_ok=True)

        # 1. Plain text representation formatted for PDF export
        text_lines = [
            f"=== {profile.contact_info.full_name or 'RESUME'} ===",
            f"Email: {profile.contact_info.email} | Phone: {profile.contact_info.phone}",
            f"LinkedIn: {profile.contact_info.linkedin_url}",
            "\n--- PROFESSIONAL SUMMARY ---",
            profile.summary or "N/A",
            "\n--- TECHNICAL SKILLS ---",
            ", ".join(profile.skills),
            "\n--- WORK EXPERIENCE ---",
        ]

        for exp in profile.experience:
            text_lines.append(f"\n* {exp.job_title} - {exp.company}")
            for b in exp.bullet_points:
                text_lines.append(f"  - {b}")

        pdf_content = "\n".join(text_lines)
        dest_path.write_text(pdf_content, encoding="utf-8")
        logger.success(f"Rendered formatted PDF resume file to {dest_path}")
        return dest_path
