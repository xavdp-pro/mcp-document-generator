"""
PDF-specific formatting utilities.
"""

from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from typing import Dict
from ..theme_manager import Theme


class PdfFormatter:
    """Formatter for PDF documents"""
    
    @staticmethod
    def create_styles(theme: Theme) -> Dict[str, ParagraphStyle]:
        """Create paragraph styles based on theme"""
        styles = getSampleStyleSheet()
        
        # Customize heading styles
        for level in range(1, 7):
            style_name = f'Heading{level}'
            if style_name in styles.byName:
                styles.byName[style_name].textColor = HexColor(
                    theme.colors.get("primary", "#000000").replace("#", "")
                )
                styles.byName[style_name].fontSize = 14 - level
        
        # Customize normal style
        styles['Normal'].fontName = theme.font_family
        styles['Normal'].fontSize = theme.font_size
        styles['Normal'].textColor = HexColor(
            theme.colors.get("text", "#000000").replace("#", "")
        )
        
        return styles
    
    @staticmethod
    def get_color(color_hex: str) -> HexColor:
        """Convert hex color to HexColor"""
        return HexColor(color_hex.replace("#", ""))

