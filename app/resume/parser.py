"""Resume Document Parser Module.

Provides native parsing capabilities for PDF, DOCX, and TXT resume files.
Uses Python standard library zipfile+ElementTree for DOCX parsing with zero third-party dependencies,
and optional pypdf/pdfplumber hooks with regex stream fallbacks for PDF files.
"""

import os
import re
import zipfile
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from loguru import logger


# ==============================================================================
# Custom Exceptions
# ==============================================================================

class ResumeError(Exception):
    """Base exception for all resume engine errors."""

    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class UnsupportedFormatError(ResumeError):
    """Raised when an unsupported file extension is provided."""


class ResumeParsingError(ResumeError):
    """Raised when document parsing fails."""


class ResumeValidationError(ResumeError):
    """Raised when extracted resume data fails validation."""


# ==============================================================================
# Base Resume Parser Interface
# ==============================================================================

class BaseResumeParser(ABC):
    """Abstract Base Class for file format resume parsers."""

    @abstractmethod
    def parse(self, file_path: Path) -> str:
        """Extract raw text content from the target file.

        Args:
            file_path: Path to the target document.

        Returns:
            str: Extracted plain text string.

        Raises:
            ResumeParsingError: If text extraction fails.
        """


# ==============================================================================
# Concrete Parsers
# ==============================================================================

class TXTResumeParser(BaseResumeParser):
    """Parser for Plain Text (.txt, .md, .text) documents."""

    def parse(self, file_path: Path) -> str:
        try:
            return file_path.read_text(encoding="utf-8", errors="replace").strip()
        except Exception as err:
            logger.error(f"Failed to read text file {file_path}: {err}")
            raise ResumeParsingError(f"Could not read text file: {file_path}", details={"error": str(err)}) from err


class DOCXResumeParser(BaseResumeParser):
    """Native standard-library DOCX parser using zipfile + ElementTree."""

    def parse(self, file_path: Path) -> str:
        try:
            # 1. Try python-docx if installed
            try:
                import docx  # type: ignore

                doc = docx.Document(str(file_path))
                text_content = [p.text for p in doc.paragraphs if p.text.strip()]
                return "\n".join(text_content).strip()
            except ImportError:
                pass

            # 2. Native zero-dependency zipfile XML extraction
            with zipfile.ZipFile(file_path, "r") as z:
                xml_content = z.read("word/document.xml")

            tree = ET.fromstring(xml_content)
            # Namespace for Word Processing ML
            namespaces = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

            paragraphs: list[str] = []
            for p in tree.findall(".//w:p", namespaces):
                texts = [node.text for node in p.findall(".//w:t", namespaces) if node.text]
                if texts:
                    paragraph_text = "".join(texts).strip()
                    if paragraph_text:
                        paragraphs.append(paragraph_text)

            extracted = "\n".join(paragraphs).strip()
            if not extracted:
                logger.warning(f"DOCX parser extracted empty content from {file_path}")
            return extracted

        except Exception as err:
            logger.error(f"Failed to parse DOCX file {file_path}: {err}")
            raise ResumeParsingError(f"DOCX parsing failed for {file_path}", details={"error": str(err)}) from err


class PDFResumeParser(BaseResumeParser):
    """Parser for PDF documents with multi-tier extraction strategy."""

    def parse(self, file_path: Path) -> str:
        # Tier 1: pypdf if available
        try:
            import pypdf  # type: ignore

            reader = pypdf.PdfReader(str(file_path))
            pages_text = [page.extract_text() or "" for page in reader.pages]
            full_text = "\n".join(pages_text).strip()
            if full_text:
                return full_text
        except ImportError:
            pass

        # Tier 2: pdfplumber if available
        try:
            import pdfplumber  # type: ignore

            with pdfplumber.open(str(file_path)) as pdf:
                pages_text = [p.extract_text() or "" for p in pdf.pages]
                full_text = "\n".join(pages_text).strip()
                if full_text:
                    return full_text
        except ImportError:
            pass

        # Tier 3: Native binary stream regex extraction (fallback for basic uncompressed PDF text)
        try:
            content = file_path.read_bytes()
            # Extract plain text enclosed in parentheses inside BT...ET blocks
            text_blocks = re.findall(rb"\((.*?)\)\s*Tj", content)
            if text_blocks:
                extracted = "\n".join([b.decode("utf-8", errors="ignore") for b in text_blocks]).strip()
                if extracted:
                    return extracted

            # Raw ASCII text fallback
            printable = re.sub(r"[^\x20-\x7E\n\r\t]", " ", content.decode("latin1", errors="ignore"))
            clean = "\n".join([line.strip() for line in printable.splitlines() if len(line.strip()) > 3])
            if clean:
                return clean

        except Exception as err:
            logger.error(f"PDF raw binary fallback failed for {file_path}: {err}")

        raise ResumeParsingError(
            f"Unable to extract text from PDF '{file_path}'. Please install 'pypdf' via pip install pypdf.",
            details={"file_path": str(file_path)},
        )


# ==============================================================================
# Resume Parser Factory
# ==============================================================================

class ResumeParserFactory:
    """Factory creating appropriate parser strategy based on file extension."""

    _parsers: dict[str, type[BaseResumeParser]] = {
        ".txt": TXTResumeParser,
        ".md": TXTResumeParser,
        ".text": TXTResumeParser,
        ".docx": DOCXResumeParser,
        ".doc": DOCXResumeParser,
        ".pdf": PDFResumeParser,
    }

    @classmethod
    def get_parser(cls, file_path: str | Path) -> BaseResumeParser:
        """Instantiate and return appropriate parser for target file extension.

        Args:
            file_path: Path or filename string.

        Returns:
            BaseResumeParser: Concrete parser instance.

        Raises:
            UnsupportedFormatError: If file format is not supported.
        """
        path = Path(file_path)
        ext = path.suffix.lower()

        if ext not in cls._parsers:
            logger.error(f"Unsupported resume file extension '{ext}' for file {path}")
            raise UnsupportedFormatError(
                f"Unsupported file format '{ext}'. Supported formats: {list(cls._parsers.keys())}",
                details={"extension": ext, "path": str(path)},
            )

        parser_cls = cls._parsers[ext]
        return parser_cls()
