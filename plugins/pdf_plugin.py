"""
PDF document plugin using reportlab and weasyprint.
Provides high-quality PDF generation with CSS styling support.
"""

from pathlib import Path
from typing import List, Optional
from datetime import datetime
import tempfile

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RlImage, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from .base import (
    DocumentPlugin, DocumentContent, ValidationResult,
    StyleConfig, Section, Table as TableData, Image
)
from ..styles.theme_manager import get_theme_manager
from ..utils.helpers import ensure_output_dir


class PdfPlugin(DocumentPlugin):
    """
    Plugin for generating PDF documents.
    
    Features:
    - Professional formatting
    - Tables with styling
    - Images
    - Headers and footers
    - Page numbering
    - High-quality vector output
    """
    
    @property
    def format_name(self) -> str:
        return "pdf"
    
    @property
    def file_extension(self) -> str:
        return "pdf"
    
    @property
    def mime_type(self) -> str:
        return "application/pdf"
    
    async def generate(
        self,
        content: DocumentContent,
        output_path: Path,
        style: Optional[StyleConfig] = None
    ) -> Path:
        """Generate a PDF document"""
        # Ensure output directory exists
        ensure_output_dir(output_path.parent)
        
        # Get theme
        theme_name = (style.theme if style else None) or "professional"
        theme = get_theme_manager().get(theme_name) or get_theme_manager().get("professional")
        
        # Create PDF document
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            rightMargin=inch * (theme.margins.get("right", 1.0) if theme else 1.0),
            leftMargin=inch * (theme.margins.get("left", 1.0) if theme else 1.0),
            topMargin=inch * (theme.margins.get("top", 1.0) if theme else 1.0),
            bottomMargin=inch * (theme.margins.get("bottom", 1.0) if theme else 1.0),
        )
        
        # Build story (content)
        story = []
        
        # Create styles
        styles = self._create_styles(theme)
        
        # Add title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontSize=24,
            textColor=HexColor(theme.colors.get("primary", "#000000").replace("#", "") if theme else "000000"),
            alignment=TA_CENTER,
            spaceAfter=30,
        )
        story.append(Paragraph(content.title, title_style))
        story.append(Spacer(1, 0.5 * inch))
        
        # Add sections
        for section in content.sections:
            self._add_section(story, section, styles, theme)
        
        # Build PDF
        doc.build(story, onFirstPage=self._add_header_footer(style, theme), onLaterPages=self._add_header_footer(style, theme))
        
        return output_path
    
    def _create_styles(self, theme):
        """Create paragraph styles"""
        styles = getSampleStyleSheet()
        
        if theme:
            # Customize heading styles
            for level in range(1, 7):
                style_name = f'Heading{level}'
                if style_name in styles.byName:
                    styles.byName[style_name].textColor = HexColor(theme.colors.get("primary", "#000000").replace("#", ""))
                    styles.byName[style_name].fontSize = 14 - level
        
            # Customize normal style
            styles['Normal'].fontName = theme.font_family
            styles['Normal'].fontSize = theme.font_size
            styles['Normal'].textColor = HexColor(theme.colors.get("text", "#000000").replace("#", ""))
        
        return styles
    
    def _add_section(self, story, section: Section, styles, theme) -> None:
        """Add a section to the PDF"""
        # Add section title
        if section.title:
            heading_style = styles[f'Heading{min(section.level, 6)}']
            story.append(Paragraph(section.title, heading_style))
            story.append(Spacer(1, 0.2 * inch))
        
        # Add content
        if section.content:
            if isinstance(section.content, list):
                for para_text in section.content:
                    story.append(Paragraph(str(para_text), styles['Normal']))
                    story.append(Spacer(1, 0.1 * inch))
            else:
                story.append(Paragraph(str(section.content), styles['Normal']))
                story.append(Spacer(1, 0.2 * inch))
        
        # Add table
        if section.table:
            self._add_table(story, section.table, theme)
        
        # Add image
        if section.image:
            self._add_image(story, section.image)
        
        # Add page break
        if section.page_break:
            story.append(PageBreak())
    
    def _add_table(self, story, table: TableData, theme) -> None:
        """Add a styled table"""
        if not table.rows:
            return
        
        # Prepare table data
        table_data = []
        
        # Add headers
        if table.headers:
            table_data.append([str(h) for h in table.headers])
        
        # Add rows
        for row in table.rows:
            table_data.append([str(cell) for cell in row])
        
        # Create table
        pdf_table = Table(table_data)
        
        # Style table
        table_style = [
            ('BACKGROUND', (0, 0), (-1, 0), HexColor(theme.colors.get("table_header", "#4472C4").replace("#", "") if theme else "4472C4")),
            ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('FFFFFF')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), HexColor('FFFFFF')),
            ('GRID', (0, 0), (-1, -1), 1, HexColor(theme.colors.get("border", "#D0D0D0").replace("#", "") if theme else "D0D0D0")),
        ]
        
        # Alternate row colors
        if theme:
            for i in range(1, len(table_data)):
                if i % 2 == 1:
                    table_style.append(('BACKGROUND', (0, i), (-1, i), HexColor(theme.colors.get("table_alternate", "#F2F2F2").replace("#", ""))))
        
        pdf_table.setStyle(TableStyle(table_style))
        story.append(pdf_table)
        story.append(Spacer(1, 0.2 * inch))
    
    def _add_image(self, story, image: Image) -> None:
        """Add an image to the PDF"""
        image_path = Path(image.path)
        if not image_path.exists():
            return
        
        width = image.width * inch if image.width else 4 * inch
        height = image.height * inch if image.height else None
        
        img = RlImage(str(image_path), width=width, height=height)
        story.append(img)
        story.append(Spacer(1, 0.1 * inch))
        
        # Add caption if provided
        if image.caption:
            from reportlab.lib.styles import getSampleStyleSheet
            styles = getSampleStyleSheet()
            story.append(Paragraph(f"<i>{image.caption}</i>", styles['Normal']))
            story.append(Spacer(1, 0.2 * inch))
    
    def _add_header_footer(self, style: Optional[StyleConfig], theme):
        """Create header/footer function"""
        def on_page(canvas, doc):
            if not style:
                return
            
            canvas.saveState()
            
            # Header
            if style.header:
                y = doc.height + doc.topMargin - 0.5 * inch
                if style.header.left:
                    canvas.drawString(doc.leftMargin, y, style.header.left)
                if style.header.center:
                    canvas.drawCentredString(doc.width / 2.0 + doc.leftMargin, y, style.header.center)
                if style.header.right:
                    canvas.drawRightString(doc.width + doc.leftMargin, y, style.header.right)
            
            # Footer
            if style.footer:
                y = doc.bottomMargin - 0.5 * inch
                footer_text = ""
                if style.footer.left:
                    footer_text += style.footer.left
                if style.footer.center:
                    footer_text = style.footer.center
                if style.footer.right:
                    footer_text = style.footer.right
                if style.footer.include_page_number:
                    footer_text += f" - Page {canvas.getPageNumber()}"
                canvas.drawCentredString(doc.width / 2.0 + doc.leftMargin, y, footer_text)
            
            canvas.restoreState()
        
        return on_page
    
    async def validate_content(self, content: DocumentContent) -> ValidationResult:
        """Validate content for PDF format"""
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
            "vector_graphics",
        ]

