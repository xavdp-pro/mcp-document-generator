"""
Theme manager for document styling.
"""

from typing import Dict, Optional
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)


class Theme(ABC):
    """Base class for document themes"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Theme name"""
        pass
    
    @property
    @abstractmethod
    def font_family(self) -> str:
        """Default font family"""
        pass
    
    @property
    @abstractmethod
    def font_size(self) -> int:
        """Default font size"""
        pass
    
    @property
    @abstractmethod
    def colors(self) -> Dict[str, str]:
        """Color palette"""
        pass
    
    @property
    @abstractmethod
    def margins(self) -> Dict[str, float]:
        """Page margins (top, bottom, left, right) in inches"""
        pass


class ThemeManager:
    """Manages available themes"""
    
    def __init__(self):
        self._themes: Dict[str, Theme] = {}
    
    def register(self, theme: Theme) -> None:
        """Register a theme"""
        self._themes[theme.name] = theme
        logger.info(f"Registered theme: {theme.name}")
    
    def get(self, name: str) -> Optional[Theme]:
        """Get a theme by name"""
        return self._themes.get(name)
    
    def list(self) -> list[str]:
        """List all registered theme names"""
        return list(self._themes.keys())
    
    def has(self, name: str) -> bool:
        """Check if theme exists"""
        return name in self._themes


# Global theme manager instance
_theme_manager = ThemeManager()


def get_theme_manager() -> ThemeManager:
    """Get the global theme manager"""
    return _theme_manager


def register_theme(theme: Theme) -> None:
    """Register a theme in the global manager"""
    _theme_manager.register(theme)

