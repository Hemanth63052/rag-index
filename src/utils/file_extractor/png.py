from io import BytesIO
from typing import Optional

from src.utils.file_extractor import BaseExtractor


class Extractor(BaseExtractor):

    def extract_text(self, file_stream: BytesIO, max_chars: Optional[int] = None) -> str:
        """
        Extract text from a png file.
        :param file_stream:
        :param max_chars:
        :return:
        """
        from PIL import Image
        import pytesseract

        image = Image.open(file_stream)
        text = pytesseract.image_to_string(image)

        if max_chars:
            return text[:max_chars]
        return text

