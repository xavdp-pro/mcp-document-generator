"""
XLSX document plugin using openpyxl.
Provides high-quality Excel spreadsheet generation with charts and formatting.
"""

from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime

import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.utils import get_column_letter

from .base import (
    DocumentPlugin, DocumentContent, ValidationResult,
    StyleConfig, Section, Table, Chart
)
from ..styles.theme_manager import get_theme_manager
from ..utils.helpers import ensure_output_dir


class XlsxPlugin(DocumentPlugin):
    """
    Plugin for generating XLSX (Microsoft Excel) documents.
    
    Features:
    - Multiple sheets
    - Styled headers and data
    - Charts (bar, line, pie)
    - Formulas
    - Auto-sized columns
    - Professional formatting
    """
    
    @property
    def format_name(self) -> str:
        return "xlsx"
    
    @property
    def file_extension(self) -> str:
        return "xlsx"
    
    @property
    def mime_type(self) -> str:
        return "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    
    async def generate(
        self,
        content: DocumentContent,
        output_path: Path,
        style: Optional[StyleConfig] = None
    ) -> Path:
        """Generate an XLSX document"""
        # Ensure output directory exists
        ensure_output_dir(output_path.parent)
        
        # Create workbook
        wb = openpyxl.Workbook()
        wb.properties.creator = content.author or "Document Generator"
        wb.properties.created = datetime.now()
        wb.properties.title = content.title
        
        # Remove default sheet
        if "Sheet" in wb.sheetnames:
            wb.remove(wb["Sheet"])
        
        # Get theme
        theme_name = (style.theme if style else None) or "professional"
        theme = get_theme_manager().get(theme_name) or get_theme_manager().get("professional")
        
        # Convert sections to sheets
        # If sections have table data, create sheets from them
        if content.sections:
            for i, section in enumerate(content.sections):
                sheet_name = section.title or f"Sheet{i+1}"
                sheet_name = self._sanitize_sheet_name(sheet_name)
                
                ws = wb.create_sheet(title=sheet_name)
                
                # Add section title as header
                if section.title:
                    ws['A1'] = section.title
                    title_cell = ws['A1']
                    title_cell.font = Font(bold=True, size=14)
                    if theme:
                        title_cell.font.color = openpyxl.styles.colors.Color(
                            rgb=theme.colors.get("primary", "000000").replace("#", "00")
                        )
                    ws.merge_cells(f'A1:{get_column_letter(max(1, len(section.table.headers) if section.table else 1))}1')
                    start_row = 3
                else:
                    start_row = 1
                
                # Add table if present
                if section.table:
                    self._add_table(ws, section.table, start_row, theme)
                
                # Add chart if present
                if section.chart:
                    self._add_chart(ws, section.chart, start_row, theme)
        
        # If no sections with tables, create a default sheet
        if not wb.sheetnames:
            ws = wb.create_sheet(title="Sheet1")
            ws['A1'] = content.title
            ws['A1'].font = Font(bold=True, size=16)
        
        # Save workbook
        wb.save(str(output_path))
        return output_path
    
    def _sanitize_sheet_name(self, name: str) -> str:
        """Sanitize sheet name (Excel has restrictions)"""
        # Excel sheet names: max 31 chars, no : \ / ? * [ ]
        invalid_chars = [':', '\\', '/', '?', '*', '[', ']']
        sanitized = name
        for char in invalid_chars:
            sanitized = sanitized.replace(char, '_')
        
        if len(sanitized) > 31:
            sanitized = sanitized[:31]
        
        return sanitized or "Sheet1"
    
    def _add_table(self, ws, table: Table, start_row: int, theme) -> None:
        """Add a styled table to worksheet"""
        current_row = start_row
        
        # Add headers
        if table.headers:
            for col_idx, header in enumerate(table.headers, start=1):
                cell = ws.cell(row=current_row, column=col_idx, value=str(header))
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill(
                    start_color=theme.colors.get("table_header", "4472C4").replace("#", "") if theme else "4472C4",
                    end_color=theme.colors.get("table_header", "4472C4").replace("#", "") if theme else "4472C4",
                    fill_type="solid"
                )
                cell.alignment = Alignment(horizontal="center", vertical="center")
                # Add border
                thin_border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
                cell.border = thin_border
            current_row += 1
        
        # Add data rows
        for row_idx, row_data in enumerate(table.rows):
            for col_idx, value in enumerate(row_data, start=1):
                cell = ws.cell(row=current_row, column=col_idx, value=value)
                
                # Alternate row colors
                if theme and row_idx % 2 == 1:
                    cell.fill = PatternFill(
                        start_color=theme.colors.get("table_alternate", "F2F2F2").replace("#", ""),
                        end_color=theme.colors.get("table_alternate", "F2F2F2").replace("#", ""),
                        fill_type="solid"
                    )
                
                # Add border
                thin_border = Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
                cell.border = thin_border
            
            current_row += 1
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = get_column_letter(column[0].column)
            for cell in column:
                try:
                    if cell.value:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def _add_chart(self, ws, chart: Chart, data_start_row: int, theme) -> None:
        """Add a chart to the worksheet"""
        # Determine chart type
        if chart.chart_type.lower() == "bar":
            chart_obj = BarChart()
        elif chart.chart_type.lower() == "line":
            chart_obj = LineChart()
        elif chart.chart_type.lower() == "pie":
            chart_obj = PieChart()
        else:
            chart_obj = BarChart()
        
        chart_obj.title = chart.title or "Chart"
        if hasattr(chart_obj, 'x_axis') and chart.x_axis:
            chart_obj.x_axis.title = chart.x_axis
        if hasattr(chart_obj, 'y_axis') and chart.y_axis:
            chart_obj.y_axis.title = chart.y_axis
        
        # Add data (assuming first column is categories, rest are values)
        if chart.data and len(chart.data) > 0:
            num_cols = len(chart.data[0])
            if num_cols > 1:
                data_range = Reference(
                    ws,
                    min_col=2,
                    min_row=data_start_row,
                    max_row=data_start_row + len(chart.data)
                )
                categories = Reference(
                    ws,
                    min_col=1,
                    min_row=data_start_row + 1,
                    max_row=data_start_row + len(chart.data)
                )
                
                chart_obj.add_data(data_range, titles_from_data=True)
                chart_obj.set_categories(categories)
        
        # Add chart to worksheet
        ws.add_chart(chart_obj, "E2")
    
    async def validate_content(self, content: DocumentContent) -> ValidationResult:
        """Validate content for XLSX format"""
        from ..utils.validation import validate_document_content
        return validate_document_content(content)
    
    def get_supported_features(self) -> List[str]:
        """List supported features"""
        return [
            "tables",
            "charts",
            "formulas",
            "multiple_sheets",
            "formatting",
            "auto_sizing",
            "themes",
        ]

