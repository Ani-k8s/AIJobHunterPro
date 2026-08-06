"""Duplicate Job Application Detector Module."""

import hashlib
from typing import Set

from loguru import logger


class DuplicateDetector:
    """Detects duplicate job URLs to prevent re-applying to the same job."""

    def __init__(self) -> None:
        self._processed_hashes: Set[str] = set()

    def _hash_url(self, job_url: str) -> str:
        clean_url = job_url.strip().lower()
        return hashlib.sha256(clean_url.encode("utf-8")).hexdigest()

    def is_duplicate(self, job_url: str) -> bool:
        url_hash = self._hash_url(job_url)
        return url_hash in self._processed_hashes

    def mark_processed(self, job_url: str) -> None:
        url_hash = self._hash_url(job_url)
        self._processed_hashes.add(url_hash)
        logger.debug(f"Marked job URL as processed: {job_url[:60]}...")

    def clear(self) -> None:
        self._processed_hashes.clear()
