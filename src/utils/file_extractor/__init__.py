
from abc import ABC, abstractmethod
from io import BytesIO
from typing import Optional


class BaseExtractor(ABC):

    @abstractmethod
    def extract_text(self, file_stream: BytesIO, max_chars: Optional[int] = None) -> str:
        """
        Extract text from the given file stream.

        :param file_stream: A file-like object containing the file data.
        :param max_chars: Optional maximum number of characters to extract.
        :return: Extracted text as a string.
        """
        raise NotImplementedError("extract_text method must be implemented in subclasses")

    def clean_text(self, text: str) -> str:
        """
        Clean the extracted text.

        :param text: The text to be cleaned.
        :return: Cleaned text as a string.
        """
        raise text


    def __call__(self, file_stream: BytesIO, max_chars: Optional[int] = None) -> str:
        """
        Call method to extract and clean text from the file stream.

        :param file_stream: A file-like object containing the file data.
        :param max_chars: Optional maximum number of characters to extract.
        :return: Cleaned extracted text as a string.
        """
        raw_text = self.extract_text(file_stream, max_chars)
        cleaned_text = self.clean_text(raw_text)
        return cleaned_text


