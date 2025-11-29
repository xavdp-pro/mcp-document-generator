"""
Markdown document plugin.
Provides GitHub Flavored Markdown (GFM) document generation.
"""

from pathlib import Path
from typing import List, Optional
from datetime import datetime

from .base import (
    DocumentPlugin, DocumentContent, ValidationResult,
    StyleConfig, Section, Table as TableData, Image
)
from ..utils.helpers import ensure_output_dir


class MarkdownPlugin(DocumentPlugin):
    """
    Plugin for generating Markdown documents.
    
    Features:
    - GitHub Flavored Markdown (GFM) support
    - Tables
    - Images with alt text
    - Code blocks
    - Links
    - Lists
    """
    
    @property
    def format_name(self) -> str:
        return "markdown"
    
    @property
    def file_extension(self) -> str:
        return "md"
    
    @property
    def mime_type(self) -> str:
        return "text/markdown"
    
    async def generate(
        self,
        content: DocumentContent,
        output_path: Path,
        style: Optional[StyleConfig] = None
    ) -> Path:
        """Generate a Markdown document"""
        # Ensure output directory exists
        ensure_output_dir(output_path.parent)
        
        lines = []
        
        # Add title
        lines.append(f"# {content.title}\n")
        
        # Add metadata if present
        if content.author:
            lines.append(f"**Author:** {content.author}\n")
        if content.metadata:
            for key, value in content.metadata.items():
                lines.append(f"**{key}:** {value}\n")
        
        lines.append("\n---\n\n")
        
        # Add sections
        for section in content.sections:
            self._add_section(lines, section)
        
        # Write to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        return output_path
    
    def _add_section(self, lines: List[str], section: Section) -> None:
        """Add a section to the markdown"""
        # Add section title
        if section.title:
            heading_level = '#' * min(section.level + 1, 6)  # +1 because title is already # level 1
            lines.append(f"{heading_level} {section.title}\n")
        
        # Add content
        if section.content:
            if isinstance(section.content, list):
                for para_text in section.content:
                    lines.append(f"{para_text}\n\n")
            else:
                lines.append(f"{section.content}\n\n")
        
        # Add table
        if section.table:
            self._add_table(lines, section.table)
        
        # Add image
        if section.image:
            self._add_image(lines, section.image)
        
        # Add page break (as horizontal rule in markdown)
        if section.page_break:
            lines.append("\n---\n\n")
    
    def _add_table(self, lines: List[str], table: TableData) -> None:
        """Add a markdown table"""
        if not table.rows:
            return
        
        # Add headers
        if table.headers:
            header_row = "| " + " | ".join(str(h) for h in table.headers) + " |"
            separator = "| " + " | ".join("---" for _ in table.headers) + " |"
            lines.append(header_row)
            lines.append(separator)
        
        # Add rows
        for row in table.rows:
            row_str = "| " + " | ".join(str(cell) for cell in row) + " |"
            lines.append(row_str)
        
        lines.append("")  # Empty line after table
    
    def _add_image(self, lines: List[str], image: Image) -> None:
        """Add an image to the markdown"""
        alt_text = image.alt_text or "Image"
        image_path = image.path
        
        # Use relative path if possible
        if Path(image_path).is_absolute():
            # Keep absolute path
            image_ref = image_path
        else:
            image_ref = image_path
        
        image_markdown = f"![{alt_text}]({image_ref})"
        lines.append(image_markdown)
        
        # Add caption if provided
        if image.caption:
            lines.append(f"\n*{image.caption}*")
        
        lines.append("")  # Empty line after image
    
    async def validate_content(self, content: DocumentContent) -> ValidationResult:
        """Validate content for Markdown format"""
        from ..utils.validation import validate_document_content
        return validate_document_content(content)
    
    def get_supported_features(self) -> List[str]:
        """List supported features"""
        return [
            "tables",
            "images",
            "links",
            "code_blocks",
            "lists",
            "headings",
            "formatting",
        ]

