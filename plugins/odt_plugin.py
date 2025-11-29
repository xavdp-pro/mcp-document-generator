"""
ODT document plugin using odfpy.
Provides OpenDocument Text document generation compatible with LibreOffice.
"""

from pathlib import Path
from typing import List, Optional
from datetime import datetime

from odf.opendocument import OpenDocumentText
from odf.text import P, H, Span
from odf.style import Style, TextProperties, ParagraphProperties
from odf.table import Table as OdfTable, TableRow, TableCell, TableColumn
from odf.draw import Frame, Image as OdfImage

from .base import (
    DocumentPlugin, DocumentContent, ValidationResult,
    StyleConfig, Section, Table as TableData, Image
)
from ..styles.theme_manager import get_theme_manager
from ..utils.helpers import ensure_output_dir


class OdtPlugin(DocumentPlugin):
    """
    Plugin for generating ODT (OpenDocument Text) documents.
    
    Features:
    - Professional formatting
    - Tables
    - Images
    - Headers and footers
    - Compatible with LibreOffice
    """
    
    @property
    def format_name(self) -> str:
        return "odt"
    
    @property
    def file_extension(self) -> str:
        return "odt"
    
    @property
    def mime_type(self) -> str:
        return "application/vnd.oasis.opendocument.text"
    
    async def generate(
        self,
        content: DocumentContent,
        output_path: Path,
        style: Optional[StyleConfig] = None
    ) -> Path:
        """Generate an ODT document"""
        # Ensure output directory exists
        ensure_output_dir(output_path.parent)
        
        # Create document
        doc = OpenDocumentText()
        
        # Set metadata
        doc.meta.addElement(doc.meta.createTextNode(content.title))
        if content.author:
            doc.meta.setUserDefinedMetadataValue("author", content.author)
        
        # Get theme
        theme_name = (style.theme if style else None) or "professional"
        theme = get_theme_manager().get(theme_name) or get_theme_manager().get("professional")
        
        # Create styles
        self._create_styles(doc, theme)
        
        # Add title
        title_h = H(outlinelevel=1, stylename="Title")
        title_h.addText(content.title)
        doc.text.addElement(title_h)
        
        # Add sections
        for section in content.sections:
            self._add_section(doc, section, theme)
        
        # Save document
        doc.save(str(output_path))
        return output_path
    
    def _create_styles(self, doc: OpenDocumentText, theme) -> None:
        """Create document styles"""
        if not theme:
            return
        
        # Title style
        title_style = Style(name="Title", family="paragraph")
        title_props = ParagraphProperties(textalign="center")
        title_style.addElement(title_props)
        text_props = TextProperties(
            fontsize=f"{theme.font_size + 6}pt",
            fontweight="bold",
            color=theme.colors.get("primary", "#000000")
        )
        title_style.addElement(text_props)
        doc.styles.addElement(title_style)
        
        # Heading styles
        for level in range(1, 7):
            heading_style = Style(name=f"Heading_{level}", family="paragraph")
            text_props = TextProperties(
                fontsize=f"{theme.font_size + 6 - level}pt",
                fontweight="bold",
                color=theme.colors.get("primary", "#000000")
            )
            heading_style.addElement(text_props)
            doc.styles.addElement(heading_style)
        
        # Normal paragraph style
        normal_style = Style(name="Normal", family="paragraph")
        text_props = TextProperties(
            fontfamily=theme.font_family,
            fontsize=f"{theme.font_size}pt",
            color=theme.colors.get("text", "#000000")
        )
        normal_style.addElement(text_props)
        doc.styles.addElement(normal_style)
    
    def _add_section(self, doc: OpenDocumentText, section: Section, theme) -> None:
        """Add a section to the document"""
        # Add section title
        if section.title:
            heading = H(outlinelevel=section.level, stylename=f"Heading_{section.level}")
            heading.addText(section.title)
            doc.text.addElement(heading)
        
        # Add content
        if section.content:
            if isinstance(section.content, list):
                for para_text in section.content:
                    para = P(stylename="Normal")
                    para.addText(str(para_text))
                    doc.text.addElement(para)
            else:
                para = P(stylename="Normal")
                para.addText(str(section.content))
                doc.text.addElement(para)
        
        # Add table
        if section.table:
            self._add_table(doc, section.table, theme)
        
        # Add image
        if section.image:
            self._add_image(doc, section.image)
        
        # Add page break
        if section.page_break:
            para = P()
            para.addElement(doc.text.createTextNode(""))
            doc.text.addElement(para)
    
    def _add_table(self, doc: OpenDocumentText, table: TableData, theme) -> None:
        """Add a table to the document"""
        if not table.rows:
            return
        
        rows_count = len(table.rows)
        cols_count = len(table.rows[0]) if rows_count > 0 else len(table.headers)
        
        odf_table = OdfTable()
        
        # Add columns
        for _ in range(cols_count):
            odf_table.addElement(TableColumn())
        
        # Add headers
        if table.headers:
            header_row = TableRow()
            for header_text in table.headers:
                cell = TableCell()
                para = P()
                span = Span(stylename="Bold")
                span.addText(str(header_text))
                para.addElement(span)
                cell.addElement(para)
                header_row.addElement(cell)
            odf_table.addElement(header_row)
        
        # Add data rows
        for row_data in table.rows:
            row = TableRow()
            for cell_data in row_data:
                cell = TableCell()
                para = P()
                para.addText(str(cell_data))
                cell.addElement(para)
                row.addElement(cell)
            odf_table.addElement(row)
        
        doc.text.addElement(odf_table)
    
    def _add_image(self, doc: OpenDocumentText, image: Image) -> None:
        """Add an image to the document"""
        image_path = Path(image.path)
        if not image_path.exists():
            return
        
        # Create image frame
        width = f"{image.width * 0.393701}cm" if image.width else "10cm"
        height = f"{image.height * 0.393701}cm" if image.height else None
        
        frame = Frame(width=width, height=height)
        href = doc.addPicture(str(image_path))
        image_elem = OdfImage(href=href)
        frame.addElement(image_elem)
        
        para = P()
        para.addElement(frame)
        doc.text.addElement(para)
        
        # Add caption if provided
        if image.caption:
            para = P()
            para.addText(image.caption)
            doc.text.addElement(para)
    
    async def validate_content(self, content: DocumentContent) -> ValidationResult:
        """Validate content for ODT format"""
        from ..utils.validation import validate_document_content
        return validate_document_content(content)
    
    def get_supported_features(self) -> List[str]:
        """List supported features"""
        return [
            "tables",
            "images",
            "sections",
            "formatting",
            "themes",
        ]

