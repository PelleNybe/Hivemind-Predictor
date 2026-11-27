# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

"""
text processing service
"""

from typing import List  # noqa: E402
from ..utils.file_parser import FileParser, split_text_into_chunks  # noqa: E402
import re


class TextProcessor:
    """text processor"""

    @staticmethod
    def extract_from_files(file_paths: List[str]) -> str:
        """Extract text from multiple files"""
        return FileParser.extract_from_multiple(file_paths)

    @staticmethod
    def split_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        split text

        Args:
            text: original text
            chunk_size: block size
            overlap: overlap size

        Returns:
            text block list
        """
        return split_text_into_chunks(text, chunk_size, overlap)

    @staticmethod
    def preprocess_text(text: str) -> str:
        """
        Preprocess text
        - Remove extra white space
        - Standardized line breaks

        Args:
            text: original text

        Returns:
            processed text
        """

        # Standardized line breaks
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # Remove consecutive blank lines (keep up to two newlines)
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Remove leading and trailing whitespace
        lines = [line.strip() for line in text.split("\n")]
        text = "\n".join(lines)

        return text.strip()

    @staticmethod
    def get_text_stats(text: str) -> dict:
        """Get text statistics"""
        return {
            "total_chars": len(text),
            "total_lines": text.count("\n") + 1,
            "total_words": len(text.split()),
        }
