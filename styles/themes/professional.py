"""
Professional theme - Corporate style with classic typography.
"""

from ..theme_manager import Theme


class ProfessionalTheme(Theme):
    """Professional corporate theme"""
    
    @property
    def name(self) -> str:
        return "professional"
    
    @property
    def font_family(self) -> str:
        return "Calibri"  # Common professional font, falls back to Arial
    
    @property
    def font_size(self) -> int:
        return 11
    
    @property
    def colors(self) -> dict[str, str]:
        return {
            "primary": "#2E5090",      # Deep blue
            "secondary": "#4472C4",    # Medium blue
            "accent": "#70AD47",       # Green
            "text": "#000000",         # Black
            "text_light": "#404040",   # Dark gray
            "background": "#FFFFFF",   # White
            "header_bg": "#2E5090",     # Primary color
            "header_text": "#FFFFFF",  # White
            "border": "#D0D0D0",       # Light gray
            "table_header": "#4472C4", # Secondary blue
            "table_alternate": "#F2F2F2",  # Very light gray
        }
    
    @property
    def margins(self) -> dict[str, float]:
        return {
            "top": 1.0,
            "bottom": 1.0,
            "left": 1.0,
            "right": 1.0,
        }

