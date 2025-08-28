from io import BytesIO
from typing import Optional
from markdown import Markdown
from bs4 import BeautifulSoup

from src.utils.file_extractor import BaseExtractor


class Extractor(BaseExtractor):

    def extract_text(self, file_stream: BytesIO, max_chars: Optional[int] = None) -> str:
        """
        Extract text from a Markdown file.
        :param file_stream:
        :param max_chars:
        :return:
        """

        md_content = file_stream.read().decode("utf-8")
        html_content = Markdown(md_content)
        soup = BeautifulSoup(html_content, "html.parser")
        text = soup.get_text()

        if max_chars:
            return text[:max_chars]
        return text

