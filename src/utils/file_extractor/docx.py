from io import BytesIO
from typing import Optional

try:
    from docx import Document
    from docx.oxml.table import CT_Tbl
    from docx.oxml.text.paragraph import CT_P
    from docx.table import _Cell, Table
    from docx.text.paragraph import Paragraph
except ImportError:
    Document = None

from src.utils.file_extractor import BaseExtractor


class Extractor(BaseExtractor):

    def extract_text(self, file_stream: BytesIO, max_chars: Optional[int] = None) -> str:
        """
        Extract text from DOCX file including tables and paragraphs.

        Args:
            file_stream: DOCX file stream
            max_chars: Maximum characters to extract

        Returns:
            Extracted text content
        """
        if not Document:
            raise Exception("python-docx library not available. Install with: pip install python-docx")

        # Reset stream position
        file_stream.seek(0)

        try:
            doc = Document(file_stream)
            # logger.info("Processing DOCX document")

            extracted_text = []
            chars_extracted = 0

            # Process document elements in order
            for element in doc.element.body:
                if chars_extracted >= (max_chars or float('inf')):
                    break

                if isinstance(element, CT_P):
                    # Process paragraph
                    paragraph = Paragraph(element, doc)
                    text = paragraph.text.strip()
                    if text:
                        extracted_text.append(text)
                        chars_extracted += len(text)

                elif isinstance(element, CT_Tbl):
                    # Process table
                    table = Table(element, doc)
                    table_text = self._extract_table_text(table)
                    if table_text:
                        extracted_text.append(table_text)
                        chars_extracted += len(table_text)

            full_text = '\n\n'.join(extracted_text)
            cleaned_text = self.clean_text(full_text)

            # logger.info(f"Extracted {len(cleaned_text)} characters from DOCX")
            return cleaned_text[:max_chars] if max_chars else cleaned_text

        except Exception as e:
            # logger.error(f"Failed to extract DOCX content: {str(e)}")
            raise Exception(f"DOCX extraction failed: {str(e)}")

    @staticmethod
    def _extract_table_text(table: Table) -> str:
        """
        Extract text from a DOCX table.

        Args:
            table: DOCX table object

        Returns:
            Formatted table text
        """
        table_text = []

        try:
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    cell_text = cell.text.strip()
                    row_text.append(cell_text)

                # Join cells with tab separator and add row
                if any(cell for cell in row_text):  # Only add non-empty rows
                    table_text.append('\t'.join(row_text))

            if table_text:
                return '\n'.join(table_text) + '\n'

        except Exception as e:
            pass
            # logger.warning(f"Failed to extract table text: {str(e)}")

        return ""

    @staticmethod
    def extract_metadata(file_stream: BytesIO) -> dict:
        """
        Extract DOCX metadata and properties.

        Args:
            file_stream: DOCX file stream

        Returns:
            Dictionary with document metadata
        """
        if not Document:
            return {}

        file_stream.seek(0)
        metadata = {}

        try:
            doc = Document(file_stream)

            # Core properties
            core_props = doc.core_properties
            metadata.update({
                'title': core_props.title or '',
                'author': core_props.author or '',
                'subject': core_props.subject or '',
                'keywords': core_props.keywords or '',
                'comments': core_props.comments or '',
                'category': core_props.category or '',
                'created': str(core_props.created) if core_props.created else '',
                'modified': str(core_props.modified) if core_props.modified else '',
                'last_modified_by': core_props.last_modified_by or '',
                'revision': str(core_props.revision) if core_props.revision else ''
            })

            # Document statistics
            paragraph_count = len(doc.paragraphs)
            table_count = len(doc.tables)

            metadata.update({
                'paragraph_count': paragraph_count,
                'table_count': table_count
            })

        except Exception as e:
            pass
            # logger.warning(f"Failed to extract DOCX metadata: {str(e)}")

        return metadata

    @staticmethod
    def extract_styles_info(file_stream: BytesIO) -> dict:
        """
        Extract information about document styles and formatting.

        Args:
            file_stream: DOCX file stream

        Returns:
            Dictionary with style information
        """
        if not Document:
            return {}

        file_stream.seek(0)
        styles_info = {'styles': [], 'headings': []}

        try:
            doc = Document(file_stream)

            # Collect heading information
            for paragraph in doc.paragraphs:
                if paragraph.style.name.startswith('Heading'):
                    styles_info['headings'].append({
                        'level': paragraph.style.name,
                        'text': paragraph.text[:100] + '...' if len(paragraph.text) > 100 else paragraph.text
                    })

            # Collect unique styles used
            used_styles = set()
            for paragraph in doc.paragraphs:
                used_styles.add(paragraph.style.name)

            styles_info['styles'] = list(used_styles)

        except Exception as e:
            # logger.warning(f"Failed to extract DOCX styles info: {str(e)}")
            pass

        return styles_info

