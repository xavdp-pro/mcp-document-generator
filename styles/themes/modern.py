"""
Modern theme - Contemporary design with vibrant colors.
"""

from ..theme_manager import Theme


class ModernTheme(Theme):
    """Modern contemporary theme"""
    
    @property
    def name(self) -> str:
        return "modern"
    
    @property
    def font_family(self) -> str:
        return "Segoe UI"  # Modern font, falls back to Arial
    
    @property
    def font_size(self) -> int:
        return 12
    
    @property
    def colors(self) -> dict[str, str]:
        return {
            "primary": "#0078D4",      # Microsoft blue
            "secondary": "#00BCF2",    # Cyan
            "accent": "#FF6B6B",      # Coral red
            "text": "#1A1A1A",        # Almost black
            "text_light": "#666666",   # Medium gray
            "background": "#FFFFFF",   # White
            "header_bg": "#0078D4",    # Primary color
            "header_text": "#FFFFFF",  # White
            "border": "#E0E0E0",      # Light gray
            "table_header": "#00BCF2",  # Secondary color
            "table_alternate": "#F5F5F5",  # Very light gray
        }
    
    @property
    def margins(self) -> dict[str, float]:
        return {
            "top": 1.25,
            "bottom": 1.25,
            "left": 1.25,
            "right": 1.25,
        }

