import io
from io import BytesIO
from typing import Optional
import fitz # PyMuPDF
import pytesseract
import numpy as np
from PIL import Image
import cv2

from src.utils.file_extractor import BaseExtractor


class Extractor(BaseExtractor):
    """
    PDF text extractor using PyMuPDF (fitz).
    This class provides functionality to extract text from PDF files.
    1. extract_text: Extracts text from a PDF file stream.
    2. clean_text: Cleans the extracted text by removing unnecessary whitespace and newlines.
    3. Supports limiting the number of characters extracted.
    4. Handles multipage PDFs.
    5. Returns cleaned text for further processing.
    6. Inherits from BaseExtractor for consistent interface.
    7. Requires PyMuPDF library.
    8. Suitable for applications needing PDF text extraction.
    9. Efficient and easy to use.
    10. Can be integrated into larger systems for document processing.
    """
    @staticmethod
    def _deskew(pil_image: Image.Image):
        """Deskew a PIL image using OpenCV."""
        cv_img = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        coords = np.column_stack(np.where(gray > 0))
        if len(coords) == 0:
            return pil_image  # no content, skip
        angle = cv2.minAreaRect(coords)[-1]

        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle

        (h, w) = gray.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(
            cv_img, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
        )

        return Image.fromarray(cv2.cvtColor(rotated, cv2.COLOR_BGR2RGB))
    @staticmethod
    def _correct_orientation(pil_image: Image.Image):
        """Correct orientation using Tesseract OSD."""
        try:
            osd = pytesseract.image_to_osd(pil_image)
            for line in osd.split("\n"):
                if "Rotate" in line:
                    angle = int(line.split(":")[-1].strip())
                    if angle != 0:
                        pil_image = pil_image.rotate(-angle, expand=True)
                    break
        except Exception as e:
            # If OSD fails, just return original
            pass
        return pil_image

    def extract_text(self, file_stream: BytesIO, max_chars: Optional[int] = None) -> str:
        """
        Extract text from a PDF file.

        :param file_stream: A BytesIO stream of the PDF file.
        :param max_chars: Maximum number of characters to extract. If None, extract all.
        :return: Extracted text.
        """
        document = fitz.open(stream=file_stream.read(), filetype="pdf")
        final_text = ""

        for page_num, page in enumerate(document, start=1):
            text = page.get_text("text") or ""

            # Extract images from page and OCR them
            for img_index, img in enumerate(page.get_images(full=True)):
                xref = img[0]
                base_image = document.extract_image(xref)
                image_bytes = base_image["image"]

                image = Image.open(io.BytesIO(image_bytes))

                # Fix orientation and deskew
                image = self._correct_orientation(image)
                image = self._deskew(image)

                # OCR
                ocr_text = pytesseract.image_to_string(image, lang="eng")
                if ocr_text.strip():
                    text += f"\n[Image OCR {img_index+1}]:\n{ocr_text}"

            final_text += f"\n[Page {page_num}]:\n{text}"

            # Stop early if max_chars reached
            if max_chars and len(final_text) >= max_chars:
                return final_text[:max_chars]

        return final_text
