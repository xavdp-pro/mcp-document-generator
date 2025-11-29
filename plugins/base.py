"""
Base plugin class for document generation.
All document format plugins must inherit from this class.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, List, Optional, Dict
from dataclasses import dataclass, field
from enum import Enum


class ValidationResult:
    """Result of content validation"""
    
    def __init__(self, is_valid: bool, errors: List[str] = None, warnings: List[str] = None):
        self.is_valid = is_valid
        self.errors = errors or []
        self.warnings = warnings or []
    
    def __bool__(self):
        return self.is_valid


@dataclass
class Image:
    """Image data for document"""
    path: str
    width: Optional[float] = None  # in inches or pixels
    height: Optional[float] = None
    alt_text: Optional[str] = None
    caption: Optional[str] = None


@dataclass
class Table:
    """Table data for document"""
    headers: List[str] = field(default_factory=list)
    rows: List[List[Any]] = field(default_factory=list)
    style: Optional[str] = None


@dataclass
class Chart:
    """Chart data for document"""
    chart_type: str  # bar, line, pie, etc.
    data: List[List[Any]]
    title: Optional[str] = None
    x_axis: Optional[str] = None
    y_axis: Optional[str] = None


@dataclass
class Section:
    """Document section"""
    title: Optional[str] = None
    level: int = 1
    content: Any = ""  # Can be str or List[str]
    table: Optional[Table] = None
    image: Optional[Image] = None
    chart: Optional[Chart] = None
    page_break: bool = False


@dataclass
class HeaderFooter:
    """Header or footer configuration"""
    left: Optional[str] = None
    center: Optional[str] = None
    right: Optional[str] = None
    include_page_number: bool = False


@dataclass
class StyleConfig:
    """Style configuration for document"""
    theme: str = "professional"  # professional, modern, minimal
    font_family: Optional[str] = None
    font_size: Optional[int] = None
    colors: Dict[str, str] = field(default_factory=dict)
    margins: Dict[str, float] = field(default_factory=dict)  # top, bottom, left, right
    header: Optional[HeaderFooter] = None
    footer: Optional[HeaderFooter] = None


@dataclass
class DocumentContent:
    """Unified document content structure"""
    title: str
    author: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    sections: List[Section] = field(default_factory=list)
    styles: Optional[StyleConfig] = None


class DocumentPlugin(ABC):
    """
    Base class for all document format plugins.
    
    To create a new plugin:
    1. Inherit from DocumentPlugin
    2. Implement all abstract methods
    3. Place the file in the plugins/ directory
    4. The plugin will be automatically discovered
    
    Example:
        class MyFormatPlugin(DocumentPlugin):
            @property
            def format_name(self) -> str:
                return "myformat"
            
            @property
            def file_extension(self) -> str:
                return "myf"
            
            @property
            def mime_type(self) -> str:
                return "application/x-myformat"
            
            async def generate(self, content: DocumentContent, output_path: Path, 
                             style: Optional[StyleConfig] = None) -> Path:
                # Implementation here
                pass
            
            async def validate_content(self, content: DocumentContent) -> ValidationResult:
                # Implementation here
                pass
            
            def get_supported_features(self) -> List[str]:
                return ["tables", "images", "charts"]
    """
    
    @property
    @abstractmethod
    def format_name(self) -> str:
        """
        Format identifier (e.g., 'docx', 'xlsx', 'odt').
        This is used as the key in the plugin registry.
        """
        pass
    
    @property
    @abstractmethod
    def file_extension(self) -> str:
        """
        File extension without dot (e.g., 'docx', 'xlsx').
        Used for file naming.
        """
        pass
    
    @property
    @abstractmethod
    def mime_type(self) -> str:
        """
        MIME type for this format.
        Example: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        """
        pass
    
    @abstractmethod
    async def generate(self, content: DocumentContent, output_path: Path, 
                     style: Optional[StyleConfig] = None) -> Path:
        """
        Generate a document from content.
        
        Args:
            content: Document content structure
            output_path: Path where the document should be saved
            style: Optional style configuration
            
        Returns:
            Path to the generated document
            
        Raises:
            ValueError: If content is invalid
            IOError: If file cannot be written
        """
        pass
    
    @abstractmethod
    async def validate_content(self, content: DocumentContent) -> ValidationResult:
        """
        Validate content for this format.
        
        Args:
            content: Document content to validate
            
        Returns:
            ValidationResult with validation status and any errors/warnings
        """
        pass
    
    @abstractmethod
    def get_supported_features(self) -> List[str]:
        """
        List features supported by this plugin.
        
        Returns:
            List of feature names (e.g., ['tables', 'images', 'charts', 'headers', 'footers'])
        """
        pass
    
    def apply_theme(self, document: Any, theme_name: str) -> None:
        """
        Apply a theme to the document.
        This is optional - plugins can override for format-specific theming.
        
        Args:
            document: The document object (format-specific)
            theme_name: Name of the theme to apply
        """
        # Default implementation does nothing
        # Plugins should override this for format-specific theming
        pass

