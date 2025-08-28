from src.utils.file_extractor.docx import Extractor as DocxExtractor

class Extractor(DocxExtractor):
    """
    DOCX text extractor using python-docx.
    This class provides functionality to extract text from DOCX files.
    1. extract_text: Extracts text from a DOCX file stream.
    2. clean_text: Cleans the extracted text by removing unnecessary whitespace and newlines.
    3. Supports limiting the number of characters extracted.
    4. Handles multi-paragraph DOCX files.
    5. Returns cleaned text for further processing.
    6. Inherits from BaseExtractor for consistent interface.
    7. Requires python-docx library.
    8. Suitable for applications needing DOCX text extraction.
    9. Efficient and easy to use.
    10. Can be integrated into larger systems for document processing.
    """
    pass