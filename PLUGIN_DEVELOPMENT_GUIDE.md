# Plugin Development Guide for AI Agents

This guide explains how to implement a new document format plugin for the MCP Document Generator.

## Overview

The MCP Document Generator uses a plugin-based architecture. Each document format (DOCX, XLSX, PDF, etc.) is implemented as a separate plugin that inherits from the `DocumentPlugin` base class.

## Quick Start: Creating a New Plugin

### Step 1: Create the Plugin File

Create a new file in `plugins/` directory named `{format}_plugin.py` (e.g., `rtf_plugin.py`).

### Step 2: Implement the Base Class

```python
from pathlib import Path
from typing import List, Optional
from .base import (
    DocumentPlugin, DocumentContent, ValidationResult,
    StyleConfig
)
from ..styles.theme_manager import get_theme_manager
from ..utils.helpers import ensure_output_dir


class MyFormatPlugin(DocumentPlugin):
    """Plugin for generating {FORMAT} documents."""
    
    @property
    def format_name(self) -> str:
        return "myformat"  # Format identifier
    
    @property
    def file_extension(self) -> str:
        return "myf"  # File extension without dot
    
    @property
    def mime_type(self) -> str:
        return "application/x-myformat"  # MIME type
    
    async def generate(
        self,
        content: DocumentContent,
        output_path: Path,
        style: Optional[StyleConfig] = None
    ) -> Path:
        """Generate a document in your format"""
        ensure_output_dir(output_path.parent)
        
        # Get theme
        theme_name = (style.theme if style else None) or "professional"
        theme = get_theme_manager().get(theme_name)
        
        # Your generation logic here
        # ...
        
        # Save the document
        # ...
        
        return output_path
    
    async def validate_content(
        self, 
        content: DocumentContent
    ) -> ValidationResult:
        """Validate content for your format"""
        from ..utils.validation import validate_document_content
        return validate_document_content(content)
    
    def get_supported_features(self) -> List[str]:
        """List features your format supports"""
        return ["tables", "images", "formatting"]
```

### Step 3: Automatic Discovery

The plugin will be automatically discovered when the server starts. No registration needed!

## Understanding DocumentContent

The `DocumentContent` structure is standardized across all plugins:

```python
@dataclass
class DocumentContent:
    title: str                    # Document title
    author: Optional[str]         # Author name
    metadata: Dict[str, Any]       # Additional metadata
    sections: List[Section]       # Document sections
    styles: Optional[StyleConfig] # Style configuration
```

### Section Structure

```python
@dataclass
class Section:
    title: Optional[str]      # Section heading
    level: int = 1            # Heading level (1-6)
    content: Any = ""         # Text content (str or List[str])
    table: Optional[Table]    # Table data
    image: Optional[Image]    # Image data
    chart: Optional[Chart]    # Chart data
    page_break: bool = False  # Page break after section
```

### Table Structure

```python
@dataclass
class Table:
    headers: List[str]              # Column headers
    rows: List[List[Any]]            # Data rows
    style: Optional[str] = None      # Style name
```

### Image Structure

```python
@dataclass
class Image:
    path: str                    # Image file path
    width: Optional[float]       # Width in inches
    height: Optional[float]      # Height in inches
    alt_text: Optional[str]      # Alternative text
    caption: Optional[str]       # Image caption
```

## Working with Themes

Themes provide consistent styling across formats:

```python
from ..styles.theme_manager import get_theme_manager

theme = get_theme_manager().get("professional")

# Access theme properties:
theme.font_family      # Font name
theme.font_size        # Font size in points
theme.colors           # Dict of color values
theme.margins          # Dict of margin values (top, bottom, left, right)
```

Available themes:
- `professional`: Corporate style, classic typography
- `modern`: Contemporary design, vibrant colors
- `minimal`: Clean and simple, maximum whitespace

## Validation

Use the built-in validation utility:

```python
from ..utils.validation import validate_document_content

validation = await validate_document_content(content)
if not validation.is_valid:
    # Handle errors
    for error in validation.errors:
        print(f"Error: {error}")
```

## Helper Functions

Useful utilities available in `utils/helpers.py`:

```python
from ..utils.helpers import (
    ensure_output_dir,    # Create output directory
    sanitize_filename,     # Clean filename
    get_file_size,        # Get file size in KB
)
```

## Example: Complete Plugin Implementation

Here's a complete example for a simple text format:

```python
from pathlib import Path
from typing import List, Optional
from .base import DocumentPlugin, DocumentContent, ValidationResult, StyleConfig
from ..utils.helpers import ensure_output_dir


class TxtPlugin(DocumentPlugin):
    """Simple text file plugin"""
    
    @property
    def format_name(self) -> str:
        return "txt"
    
    @property
    def file_extension(self) -> str:
        return "txt"
    
    @property
    def mime_type(self) -> str:
        return "text/plain"
    
    async def generate(
        self,
        content: DocumentContent,
        output_path: Path,
        style: Optional[StyleConfig] = None
    ) -> Path:
        ensure_output_dir(output_path.parent)
        
        lines = []
        lines.append(content.title)
        lines.append("=" * len(content.title))
        lines.append("")
        
        if content.author:
            lines.append(f"Author: {content.author}")
            lines.append("")
        
        for section in content.sections:
            if section.title:
                lines.append(section.title)
                lines.append("-" * len(section.title))
                lines.append("")
            
            if section.content:
                if isinstance(section.content, list):
                    lines.extend(section.content)
                else:
                    lines.append(str(section.content))
                lines.append("")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        return output_path
    
    async def validate_content(
        self, 
        content: DocumentContent
    ) -> ValidationResult:
        from ..utils.validation import validate_document_content
        return validate_document_content(content)
    
    def get_supported_features(self) -> List[str]:
        return ["text", "sections"]
```

## Testing Your Plugin

1. Place your plugin file in `plugins/`
2. Restart the MCP server
3. Check logs for plugin registration message
4. Use `list_formats` tool to verify your plugin appears
5. Test generation with `generate_document` tool

## Best Practices

1. **Error Handling**: Always validate inputs and handle errors gracefully
2. **Theme Support**: Apply themes when possible for consistency
3. **Documentation**: Include comprehensive docstrings
4. **Feature Support**: Clearly list supported features in `get_supported_features()`
5. **File Paths**: Always use `ensure_output_dir()` before writing files
6. **Encoding**: Use UTF-8 encoding for text files

## Common Patterns

### Handling Tables

```python
if section.table:
    headers = section.table.headers
    rows = section.table.rows
    # Process table data
```

### Handling Images

```python
if section.image:
    image_path = Path(section.image.path)
    if image_path.exists():
        # Process image
        width = section.image.width
        height = section.image.height
```

### Applying Styles

```python
if style:
    theme_name = style.theme or "professional"
    theme = get_theme_manager().get(theme_name)
    # Apply theme colors, fonts, etc.
```

## Questions?

- Check existing plugins in `plugins/` for reference
- See `plugins/base.py` for the complete base class interface
- Review `styles/theme_manager.py` for theme usage

