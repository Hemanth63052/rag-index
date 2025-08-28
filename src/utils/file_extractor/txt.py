from typing import Optional
from io import BytesIO

from src.utils.file_extractor import BaseExtractor


class Extractor(BaseExtractor):
    """
    Extractor for text files.
    Supported formats: .txt
    Supported MIME types: text/plain
    Uses built-in Python functions to read text files.
    1. Reads the entire content of the text file.
    2. Decodes the content to a string, ignoring any decoding errors.
    3. If max_chars is specified, truncates the text to the specified length.
    4. Returns the extracted text.
    5. Inherits from BaseExtractor for consistent interface.
    6. Simple and efficient for plain text extraction.
    7. Suitable for applications needing text file processing.
    8. Easy to integrate into larger systems.
    9. No external dependencies required.
    10. Handles large text files efficiently.
    """

    def extract_text(self, file_stream: BytesIO, max_chars: Optional[int] = None) -> str:
        """
        Extract test from a text file.
        :param file_stream:
        :param max_chars:
        :return:
        """
        text = file_stream.read().decode(errors="ignore")

        if max_chars:
            return text[:max_chars]
        return text
