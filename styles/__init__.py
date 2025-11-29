"""
Style and theme management for document generation.
"""

from .theme_manager import ThemeManager, get_theme_manager, register_theme
from .themes.professional import ProfessionalTheme
from .themes.modern import ModernTheme
from .themes.minimal import MinimalTheme

# Auto-register themes
_theme_manager = get_theme_manager()
_theme_manager.register(ProfessionalTheme())
_theme_manager.register(ModernTheme())
_theme_manager.register(MinimalTheme())

__all__ = [
    'ThemeManager',
    'get_theme_manager',
    'register_theme',
    'ProfessionalTheme',
    'ModernTheme',
    'MinimalTheme',
]

