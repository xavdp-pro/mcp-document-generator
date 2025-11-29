"""
Minimal theme - Clean and simple design with maximum whitespace.
"""

from ..theme_manager import Theme


class MinimalTheme(Theme):
    """Minimal clean theme"""
    
    @property
    def name(self) -> str:
        return "minimal"
    
    @property
    def font_family(self) -> str:
        return "Arial"  # Simple, widely available font
    
    @property
    def font_size(self) -> int:
        return 11
    
    @property
    def colors(self) -> dict[str, str]:
        return {
            "primary": "#000000",      # Black
            "secondary": "#333333",    # Dark gray
            "accent": "#666666",       # Medium gray
            "text": "#000000",         # Black
            "text_light": "#666666",   # Medium gray
            "background": "#FFFFFF",   # White
            "header_bg": "#F5F5F5",    # Very light gray
            "header_text": "#000000",  # Black
            "border": "#CCCCCC",       # Light gray
            "table_header": "#F5F5F5", # Very light gray
            "table_alternate": "#FAFAFA",  # Almost white
        }
    
    @property
    def margins(self) -> dict[str, float]:
        return {
            "top": 1.5,
            "bottom": 1.5,
            "left": 1.5,
            "right": 1.5,
        }

