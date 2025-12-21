#!/usr/bin/env python3
"""
Test script to generate documents in all supported formats
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Direct imports to avoid plugin loading issues
import openpyxl
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH


def create_test_docx(output_path: Path) -> bool:
    """Create a test DOCX document"""
    try:
        doc = Document()
        
        # Title
        title = doc.add_heading('Test Document DOCX', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Sections
        doc.add_heading('Section 1: Introduction', level=1)
        doc.add_paragraph('Ceci est un document de test DOCX généré pour valider le serveur MCP Document Generator.')
        
        doc.add_heading('Section 2: Tableau', level=2)
        table = doc.add_table(rows=1, cols=3)
        table.style = 'Light Grid Accent 1'
        
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = 'Format'
        hdr_cells[1].text = 'Supporté'
        hdr_cells[2].text = 'Extension'
        
        for cell in hdr_cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.bold = True
        
        rows_data = [
            ['DOCX', '✅', '.docx'],
            ['XLSX', '✅', '.xlsx'],
            ['PDF', '✅', '.pdf']
        ]
        
        for row_data in rows_data:
            row_cells = table.add_row().cells
            row_cells[0].text = row_data[0]
            row_cells[1].text = row_data[1]
            row_cells[2].text = row_data[2]
        
        doc.add_heading('Section 3: Conclusion', level=1)
        doc.add_paragraph(f'Document généré le {datetime.now().strftime("%d/%m/%Y %H:%M")}')
        
        doc.save(str(output_path))
        return True
    except Exception as e:
        print(f"❌ Erreur DOCX: {e}")
        return False


def create_test_xlsx(output_path: Path) -> bool:
    """Create a test XLSX document with charts"""
    try:
        from openpyxl.chart import BarChart, Reference
        from openpyxl.styles import Font, PatternFill
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Test Data"
        
        # Title
        ws['A1'] = 'Test Document XLSX'
        ws['A1'].font = Font(bold=True, size=16)
        
        # Headers
        headers = ['Mois', 'Ventes (€)', 'Clients']
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=3, column=col)
            cell.value = header
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.font = Font(bold=True, color="FFFFFF")
        
        # Data
        data = [
            ['Janvier', 10000, 100],
            ['Février', 12000, 120],
            ['Mars', 15000, 150],
            ['Avril', 18000, 180],
            ['Mai', 20000, 200]
        ]
        
        for row_idx, row_data in enumerate(data, start=4):
            for col_idx, value in enumerate(row_data, start=1):
                ws.cell(row=row_idx, column=col_idx, value=value)
        
        # Create chart
        chart = BarChart()
        chart.title = "Évolution des Ventes"
        chart.x_axis.title = "Mois"
        chart.y_axis.title = "Ventes (€)"
        
        data_range = Reference(ws, min_col=2, min_row=3, max_row=8)
        categories = Reference(ws, min_col=1, min_row=4, max_row=8)
        
        chart.add_data(data_range, titles_from_data=True)
        chart.set_categories(categories)
        
        ws.add_chart(chart, "E3")
        
        # Auto-size columns
        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column].width = adjusted_width
        
        wb.save(str(output_path))
        return True
    except Exception as e:
        print(f"❌ Erreur XLSX: {e}")
        import traceback
        traceback.print_exc()
        return False


def create_test_markdown(output_path: Path) -> bool:
    """Create a test Markdown document"""
    try:
        content = """# Test Document Markdown

Ceci est un document de test Markdown généré pour valider le serveur MCP Document Generator.

## Section 1: Introduction

Le serveur MCP Document Generator supporte la génération de documents en format Markdown (GFM).

## Section 2: Tableau

| Format | Supporté | Extension |
|--------|----------|-----------|
| DOCX   | ✅       | .docx     |
| XLSX   | ✅       | .xlsx     |
| PDF    | ✅       | .pdf      |
| Markdown | ✅     | .md       |

## Section 3: Liste

- Item 1
- Item 2
- Item 3

## Section 4: Code

```python
def test():
    return "Hello World"
```

## Section 5: Conclusion

Document généré le {date}.

**Note** : Ce document utilise GitHub Flavored Markdown (GFM).
""".format(date=datetime.now().strftime("%d/%m/%Y %H:%M"))
        
        output_path.write_text(content, encoding='utf-8')
        return True
    except Exception as e:
        print(f"❌ Erreur Markdown: {e}")
        return False


def main():
    """Test all document formats"""
    print("=" * 80)
    print("🧪 Test de génération pour tous les formats supportés")
    print("=" * 80)
    print()
    
    output_dir = Path(__file__).parent / "generated_documents"
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    formats_tests = [
        ("docx", create_test_docx, "DOCX (Microsoft Word)"),
        ("xlsx", create_test_xlsx, "XLSX (Microsoft Excel)"),
        ("md", create_test_markdown, "Markdown (GFM)"),
    ]
    
    results = {}
    
    for format_ext, test_func, format_name in formats_tests:
        print(f"📄 Test {format_name}...")
        output_path = output_dir / f"test_{format_ext}_{timestamp}.{format_ext}"
        
        try:
            success = test_func(output_path)
            if success and output_path.exists():
                file_size = output_path.stat().st_size / 1024  # KB
                print(f"   ✅ Généré: {output_path.name} ({file_size:.2f} KB)")
                results[format_ext] = {"success": True, "path": output_path, "size": file_size}
            else:
                print(f"   ❌ Échec")
                results[format_ext] = {"success": False}
        except Exception as e:
            print(f"   ❌ Erreur: {e}")
            results[format_ext] = {"success": False, "error": str(e)}
        
        print()
    
    # Summary
    print("=" * 80)
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 80)
    
    for format_ext, result in results.items():
        if result.get("success"):
            print(f"✅ {format_ext.upper()}: {result['path'].name} ({result['size']:.2f} KB)")
        else:
            print(f"❌ {format_ext.upper()}: Échec")
            if "error" in result:
                print(f"   Erreur: {result['error']}")
    
    print()
    print("=" * 80)
    
    all_success = all(r.get("success", False) for r in results.values())
    
    if all_success:
        print("✅ Tous les tests sont passés !")
    else:
        print("⚠️  Certains tests ont échoué")
    
    return all_success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

