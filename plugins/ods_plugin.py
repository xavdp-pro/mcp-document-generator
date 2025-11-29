"""
ODS document plugin using odfpy.
Provides OpenDocument Spreadsheet generation compatible with LibreOffice Calc.
"""

from pathlib import Path
from typing import List, Optional
from datetime import datetime

from odf.opendocument import OpenDocumentSpreadsheet
from odf.table import Table as OdfTable, TableRow, TableCell, TableColumn
from odf.style import Style, TableCellProperties, TextProperties

from .base import (
    DocumentPlugin, DocumentContent, ValidationResult,
    StyleConfig, Section, Table as TableData
)
from ..styles.theme_manager import get_theme_manager
from ..utils.helpers import ensure_output_dir


class OdsPlugin(DocumentPlugin):
    """
    Plugin for generating ODS (OpenDocument Spreadsheet) documents.
    
    Features:
    - Multiple sheets
    - Styled tables
    - Professional formatting
    - Compatible with LibreOffice Calc
    """
    
    @property
    def format_name(self) -> str:
        return "ods"
    
    @property
    def file_extension(self) -> str:
        return "ods"
    
    @property
    def mime_type(self) -> str:
        return "application/vnd.oasis.opendocument.spreadsheet"
    
    async def generate(
        self,
        content: DocumentContent,
        output_path: Path,
        style: Optional[StyleConfig] = None
    ) -> Path:
        """Generate an ODS document"""
        # Ensure output directory exists
        ensure_output_dir(output_path.parent)
        
        # Create document
        doc = OpenDocumentSpreadsheet()
        
        # Set metadata
        doc.meta.addElement(doc.meta.createTextNode(content.title))
        if content.author:
            doc.meta.setUserDefinedMetadataValue("author", content.author)
        
        # Get theme
        theme_name = (style.theme if style else None) or "professional"
        theme = get_theme_manager().get(theme_name) or get_theme_manager().get("professional")
        
        # Create styles
        self._create_styles(doc, theme)
        
        # Convert sections to sheets
        if content.sections:
            for i, section in enumerate(content.sections):
                sheet_name = section.title or f"Sheet{i+1}"
                sheet_name = self._sanitize_sheet_name(sheet_name)
                
                if section.table:
                    self._add_sheet(doc, sheet_name, section.table, theme)
        
        # If no sections with tables, create a default sheet
        if not content.sections or not any(s.table for s in content.sections):
            default_table = TableData(headers=["Content"], rows=[[content.title]])
            self._add_sheet(doc, "Sheet1", default_table, theme)
        
        # Save document
        doc.save(str(output_path))
        return output_path
    
    def _sanitize_sheet_name(self, name: str) -> str:
        """Sanitize sheet name"""
        invalid_chars = [':', '\\', '/', '?', '*', '[', ']']
        sanitized = name
        for char in invalid_chars:
            sanitized = sanitized.replace(char, '_')
        
        if len(sanitized) > 31:
            sanitized = sanitized[:31]
        
        return sanitized or "Sheet1"
    
    def _create_styles(self, doc: OpenDocumentSpreadsheet, theme) -> None:
        """Create document styles"""
        if not theme:
            return
        
        # Header cell style
        header_style = Style(name="HeaderCell", family="table-cell")
        cell_props = TableCellProperties(
            backgroundcolor=theme.colors.get("table_header", "#4472C4")
        )
        header_style.addElement(cell_props)
        text_props = TextProperties(
            fontweight="bold",
            color="#FFFFFF"
        )
        header_style.addElement(text_props)
        doc.styles.addElement(header_style)
        
        # Alternate row style
        alternate_style = Style(name="AlternateRow", family="table-cell")
        cell_props = TableCellProperties(
            backgroundcolor=theme.colors.get("table_alternate", "#F2F2F2")
        )
        alternate_style.addElement(cell_props)
        doc.styles.addElement(alternate_style)
    
    def _add_sheet(self, doc: OpenDocumentSpreadsheet, sheet_name: str, table: TableData, theme) -> None:
        """Add a sheet (table) to the spreadsheet"""
        odf_table = OdfTable(name=sheet_name)
        
        if not table.rows:
            doc.spreadsheet.addElement(odf_table)
            return
        
        rows_count = len(table.rows)
        cols_count = len(table.rows[0]) if rows_count > 0 else len(table.headers)
        
        # Add columns
        for _ in range(cols_count):
            odf_table.addElement(TableColumn())
        
        # Add headers
        if table.headers:
            header_row = TableRow()
            for header_text in table.headers:
                cell = TableCell(valuetype="string", stylename="HeaderCell")
                cell.addElement(doc.text.createTextNode(str(header_text)))
                header_row.addElement(cell)
            odf_table.addElement(header_row)
        
        # Add data rows
        for row_idx, row_data in enumerate(table.rows):
            row = TableRow()
            for cell_data in row_data:
                cell = TableCell(valuetype="string")
                
                # Apply alternate row style
                if theme and row_idx % 2 == 1:
                    cell.setAttribute("stylename", "AlternateRow")
                
                # Determine if value is number or text
                try:
                    float(cell_data)
                    cell.setAttribute("valuetype", "float")
                    cell.setAttribute("value", str(cell_data))
                except (ValueError, TypeError):
                    cell.setAttribute("valuetype", "string")
                
                cell.addElement(doc.text.createTextNode(str(cell_data)))
                row.addElement(cell)
            odf_table.addElement(row)
        
        doc.spreadsheet.addElement(odf_table)
    
    async def validate_content(self, content: DocumentContent) -> ValidationResult:
        """Validate content for ODS format"""
        from ..utils.validation import validate_document_content
        return validate_document_content(content)
    
    def get_supported_features(self) -> List[str]:
        """List supported features"""
        return [
            "tables",
            "multiple_sheets",
            "formatting",
            "themes",
        ]

