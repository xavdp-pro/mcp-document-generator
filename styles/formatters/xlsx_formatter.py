"""
XLSX-specific formatting utilities.
"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.styles.colors import Color
from typing import Optional
from ..theme_manager import Theme


class XlsxFormatter:
    """Formatter for XLSX documents"""
    
    @staticmethod
    def apply_header_style(cell, theme: Theme) -> None:
        """Apply header style to a cell"""
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            start_color=theme.colors.get("table_header", "4472C4").replace("#", ""),
            end_color=theme.colors.get("table_header", "4472C4").replace("#", ""),
            fill_type="solid"
        )
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = XlsxFormatter.get_border()
    
    @staticmethod
    def apply_alternate_row_style(cell, theme: Theme) -> None:
        """Apply alternate row style to a cell"""
        cell.fill = PatternFill(
            start_color=theme.colors.get("table_alternate", "F2F2F2").replace("#", ""),
            end_color=theme.colors.get("table_alternate", "F2F2F2").replace("#", ""),
            fill_type="solid"
        )
        cell.border = XlsxFormatter.get_border()
    
    @staticmethod
    def get_border() -> Border:
        """Get standard border style"""
        thin_side = Side(style='thin')
        return Border(
            left=thin_side,
            right=thin_side,
            top=thin_side,
            bottom=thin_side
        )
    
    @staticmethod
    def get_color(color_hex: str) -> Color:
        """Convert hex color to openpyxl Color"""
        return Color(rgb=color_hex.replace("#", "00"))

