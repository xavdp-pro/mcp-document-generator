"""
DOCX-specific formatting utilities.
"""

from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from typing import Optional
from ..theme_manager import Theme


class DocxFormatter:
    """Formatter for DOCX documents"""
    
    @staticmethod
    def apply_theme_to_document(doc: Document, theme: Theme) -> None:
        """Apply theme to a DOCX document"""
        # Set default font
        style = doc.styles['Normal']
        font = style.font
        font.name = theme.font_family
        font.size = Pt(theme.font_size)
        
        # Set margins
        for section in doc.sections:
            section.top_margin = Cm(theme.margins.get("top", 2.54) * 2.54)
            section.bottom_margin = Cm(theme.margins.get("bottom", 2.54) * 2.54)
            section.left_margin = Cm(theme.margins.get("left", 2.54) * 2.54)
            section.right_margin = Cm(theme.margins.get("right", 2.54) * 2.54)
    
    @staticmethod
    def get_color_rgb(color_hex: str) -> RGBColor:
        """Convert hex color to RGBColor"""
        color_hex = color_hex.replace("#", "")
        return RGBColor(
            int(color_hex[0:2], 16),
            int(color_hex[2:4], 16),
            int(color_hex[4:6], 16)
        )

