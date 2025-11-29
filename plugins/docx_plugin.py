"""
DOCX document plugin using python-docx.
Provides high-quality Word document generation with professional formatting.
"""

from pathlib import Path
from typing import List, Optional
from datetime import datetime

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from .base import (
    DocumentPlugin, DocumentContent, ValidationResult,
    StyleConfig, Section, Table, Image
)
from ..styles.theme_manager import get_theme_manager
from ..utils.helpers import ensure_output_dir


class DocxPlugin(DocumentPlugin):
    """
    Plugin for generating DOCX (Microsoft Word) documents.
    
    Features:
    - Professional formatting with themes
    - Tables with styled headers
    - Images with captions
    - Headers and footers
    - Page numbering
    - Table of contents (for long documents)
    """
    
    @property
    def format_name(self) -> str:
        return "docx"
    
    @property
    def file_extension(self) -> str:
        return "docx"
    
    @property
    def mime_type(self) -> str:
        return "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    
    async def generate(
        self,
        content: DocumentContent,
        output_path: Path,
        style: Optional[StyleConfig] = None
    ) -> Path:
        """Generate a DOCX document"""
        # Ensure output directory exists
        ensure_output_dir(output_path.parent)
        
        # Create document
        doc = Document()
        
        # Apply theme
        theme_name = (style.theme if style else None) or "professional"
        theme = get_theme_manager().get(theme_name) or get_theme_manager().get("professional")
        
        # Set document properties
        doc.core_properties.author = content.author or "Document Generator"
        doc.core_properties.title = content.title
        doc.core_properties.created = datetime.now()
        
        # Apply default styles
        self._apply_default_styles(doc, theme)
        
        # Add title
        title_para = doc.add_heading(content.title, level=0)
        title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        title_run = title_para.runs[0]
        title_run.font.size = Pt(24)
        title_run.font.bold = True
        if theme:
            title_run.font.color.rgb = RGBColor.from_string(theme.colors.get("primary", "#000000").replace("#", ""))
        
        # Add sections
        for section in content.sections:
            self._add_section(doc, section, theme)
        
        # Add headers and footers if specified
        if style and (style.header or style.footer):
            self._add_headers_footers(doc, style, theme)
        
        # Save document
        doc.save(str(output_path))
        return output_path
    
    def _apply_default_styles(self, doc: Document, theme) -> None:
        """Apply default paragraph styles"""
        if not theme:
            return
        
        # Set default font
        style = doc.styles['Normal']
        font = style.font
        font.name = theme.font_family
        font.size = Pt(theme.font_size)
        
        # Set margins
        sections = doc.sections
        for section in sections:
            section.top_margin = Cm(theme.margins.get("top", 2.54) * 2.54)
            section.bottom_margin = Cm(theme.margins.get("bottom", 2.54) * 2.54)
            section.left_margin = Cm(theme.margins.get("left", 2.54) * 2.54)
            section.right_margin = Cm(theme.margins.get("right", 2.54) * 2.54)
    
    def _add_section(self, doc: Document, section: Section, theme) -> None:
        """Add a section to the document"""
        # Add section title
        if section.title:
            heading = doc.add_heading(section.title, level=section.level)
            if theme:
                heading.runs[0].font.color.rgb = RGBColor.from_string(
                    theme.colors.get("primary", "#000000").replace("#", "")
                )
        
        # Add content
        if section.content:
            if isinstance(section.content, list):
                for para_text in section.content:
                    para = doc.add_paragraph(para_text)
                    para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
            else:
                para = doc.add_paragraph(str(section.content))
                para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        
        # Add table
        if section.table:
            self._add_table(doc, section.table, theme)
        
        # Add image
        if section.image:
            self._add_image(doc, section.image)
        
        # Add page break
        if section.page_break:
            doc.add_page_break()
    
    def _add_table(self, doc: Document, table: Table, theme) -> None:
        """Add a styled table"""
        if not table.rows:
            return
        
        rows_count = len(table.rows)
        cols_count = len(table.rows[0]) if rows_count > 0 else len(table.headers)
        
        doc_table = doc.add_table(rows=rows_count + (1 if table.headers else 0), cols=cols_count)
        doc_table.style = 'Light Grid Accent 1'
        
        # Add headers
        if table.headers:
            header_row = doc_table.rows[0]
            for i, header_text in enumerate(table.headers):
                cell = header_row.cells[i]
                cell.text = str(header_text)
                # Style header
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
                # Set background color
                shading_elm = OxmlElement('w:shd')
                shading_elm.set(qn('w:fill'), theme.colors.get("table_header", "#4472C4").replace("#", "") if theme else "4472C4")
                cell._element.get_or_add_tcPr().append(shading_elm)
        
        # Add data rows
        start_row = 1 if table.headers else 0
        for i, row_data in enumerate(table.rows):
            table_row = doc_table.rows[start_row + i]
            for j, cell_data in enumerate(row_data):
                if j < len(table_row.cells):
                    table_row.cells[j].text = str(cell_data)
                    
                    # Alternate row colors
                    if theme and i % 2 == 1:
                        cell = table_row.cells[j]
                        shading_elm = OxmlElement('w:shd')
                        shading_elm.set(qn('w:fill'), theme.colors.get("table_alternate", "F2F2F2").replace("#", ""))
                        cell._element.get_or_add_tcPr().append(shading_elm)
    
    def _add_image(self, doc: Document, image: Image) -> None:
        """Add an image to the document"""
        image_path = Path(image.path)
        if not image_path.exists():
            return
        
        width = Inches(image.width) if image.width else Inches(4)
        doc.add_picture(str(image_path), width=width)
        
        # Add caption if provided
        if image.caption:
            para = doc.add_paragraph(image.caption)
            para.style = 'Caption'
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    def _add_headers_footers(self, doc: Document, style: StyleConfig, theme) -> None:
        """Add headers and footers"""
        section = doc.sections[0]
        
        if style.header:
            header = section.header
            header_para = header.paragraphs[0]
            header_para.clear()
            
            if style.header.left:
                header_para.add_run(style.header.left)
            if style.header.center:
                header_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                header_para.add_run(style.header.center)
            if style.header.right:
                header_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                header_para.add_run(style.header.right)
            
            if style.header.include_page_number:
                header_para.add_run(" - Page ")
                fldChar1 = OxmlElement('w:fldChar')
                fldChar1.set(qn('w:fldCharType'), 'begin')
                header_para._element.append(fldChar1)
                
                instrText = OxmlElement('w:instrText')
                instrText.set(qn('xml:space'), 'preserve')
                instrText.text = 'PAGE'
                header_para._element.append(instrText)
                
                fldChar2 = OxmlElement('w:fldChar')
                fldChar2.set(qn('w:fldCharType'), 'end')
                header_para._element.append(fldChar2)
        
        if style.footer:
            footer = section.footer
            footer_para = footer.paragraphs[0]
            footer_para.clear()
            
            if style.footer.left:
                footer_para.add_run(style.footer.left)
            if style.footer.center:
                footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                footer_para.add_run(style.footer.center)
            if style.footer.right:
                footer_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                footer_para.add_run(style.footer.right)
            
            if style.footer.include_page_number:
                footer_para.add_run("Page ")
                fldChar1 = OxmlElement('w:fldChar')
                fldChar1.set(qn('w:fldCharType'), 'begin')
                footer_para._element.append(fldChar1)
                
                instrText = OxmlElement('w:instrText')
                instrText.set(qn('xml:space'), 'preserve')
                instrText.text = 'PAGE'
                footer_para._element.append(instrText)
                
                fldChar2 = OxmlElement('w:fldChar')
                fldChar2.set(qn('w:fldCharType'), 'end')
                footer_para._element.append(fldChar2)
    
    async def validate_content(self, content: DocumentContent) -> ValidationResult:
        """Validate content for DOCX format"""
        from ..utils.validation import validate_document_content
        return validate_document_content(content)
    
    def get_supported_features(self) -> List[str]:
        """List supported features"""
        return [
            "tables",
            "images",
            "headers",
            "footers",
            "page_numbers",
            "themes",
            "sections",
            "formatting",
        ]

