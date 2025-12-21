#!/usr/bin/env python3
"""
Test direct de génération XLSX avec graphiques (bar, line, pie)
"""

import sys
from pathlib import Path
from datetime import datetime

# Direct imports to avoid plugin loading issues
import openpyxl
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.chart.series import DataPoint
import openpyxl.utils

def create_xlsx_with_charts(output_path: Path) -> bool:
    """Create a test XLSX document with multiple chart types"""
    try:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Rapport Ventes"
        
        # Title
        ws['A1'] = 'Rapport de Ventes avec Graphiques'
        ws['A1'].font = Font(bold=True, size=16, color="FFFFFF")
        ws['A1'].fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
        ws.merge_cells('A1:D1')
        
        # Section 1: Ventes Mensuelles - Table + Bar Chart
        row = 3
        ws[f'A{row}'] = 'Ventes Mensuelles 2025'
        ws[f'A{row}'].font = Font(bold=True, size=14)
        
        row += 1
        headers = ['Mois', 'CA (€)', 'Clients', 'Panier moyen (€)']
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=row, column=col)
            cell.value = header
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            cell.alignment = Alignment(horizontal='center')
        
        # Data
        data = [
            ['Janvier', 45000, 120, 375],
            ['Février', 52000, 145, 359],
            ['Mars', 61000, 168, 363],
            ['Avril', 58000, 155, 374],
            ['Mai', 67000, 180, 372],
            ['Juin', 72000, 195, 369]
        ]
        
        row += 1
        for row_data in data:
            for col_idx, value in enumerate(row_data, start=1):
                cell = ws.cell(row=row, column=col_idx, value=value)
                if col_idx > 1:  # Numbers
                    cell.number_format = '#,##0'
            row += 1
        
        # Bar Chart
        chart_bar = BarChart()
        chart_bar.type = "col"
        chart_bar.style = 10
        chart_bar.title = "Évolution du CA Mensuel"
        chart_bar.y_axis.title = "CA (€)"
        chart_bar.x_axis.title = "Mois"
        
        data_range = Reference(ws, min_col=2, min_row=4, max_row=row-1)
        categories = Reference(ws, min_col=1, min_row=5, max_row=row-1)
        
        chart_bar.add_data(data_range, titles_from_data=True)
        chart_bar.set_categories(categories)
        chart_bar.height = 10
        chart_bar.width = 15
        
        ws.add_chart(chart_bar, "F4")
        
        # Section 2: Evolution Clients - Line Chart
        row += 3
        ws[f'A{row}'] = 'Évolution des Clients'
        ws[f'A{row}'].font = Font(bold=True, size=14)
        
        row += 1
        headers2 = ['Mois', 'Nombre de Clients']
        for col, header in enumerate(headers2, start=1):
            cell = ws.cell(row=row, column=col)
            cell.value = header
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
            cell.alignment = Alignment(horizontal='center')
        
        row += 1
        data2 = [
            ['Janvier', 120],
            ['Février', 145],
            ['Mars', 168],
            ['Avril', 155],
            ['Mai', 180],
            ['Juin', 195]
        ]
        
        start_row_clients = row
        for row_data in data2:
            for col_idx, value in enumerate(row_data, start=1):
                ws.cell(row=row, column=col_idx, value=value)
            row += 1
        
        # Line Chart
        chart_line = LineChart()
        chart_line.title = "Nombre de Clients par Mois"
        chart_line.y_axis.title = "Nombre de Clients"
        chart_line.x_axis.title = "Mois"
        chart_line.style = 13
        chart_line.y_axis.majorGridlines = None
        
        data_range2 = Reference(ws, min_col=2, min_row=start_row_clients-1, max_row=row-1)
        categories2 = Reference(ws, min_col=1, min_row=start_row_clients, max_row=row-1)
        
        chart_line.add_data(data_range2, titles_from_data=True)
        chart_line.set_categories(categories2)
        chart_line.height = 10
        chart_line.width = 15
        
        ws.add_chart(chart_line, "D" + str(start_row_clients))
        
        # Section 3: Répartition Trimestre - Pie Chart
        row += 3
        ws[f'A{row}'] = 'Répartition par Trimestre'
        ws[f'A{row}'].font = Font(bold=True, size=14)
        
        row += 1
        headers3 = ['Trimestre', 'CA (€)']
        for col, header in enumerate(headers3, start=1):
            cell = ws.cell(row=row, column=col)
            cell.value = header
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
            cell.alignment = Alignment(horizontal='center')
        
        row += 1
        data3 = [
            ['Q1 (Jan-Mar)', 158000],
            ['Q2 (Avr-Juin)', 197000]
        ]
        
        start_row_pie = row
        for row_data in data3:
            for col_idx, value in enumerate(row_data, start=1):
                cell = ws.cell(row=row, column=col_idx, value=value)
                if col_idx == 2:
                    cell.number_format = '#,##0'
            row += 1
        
        # Pie Chart
        chart_pie = PieChart()
        chart_pie.title = "CA par Trimestre"
        
        data_range3 = Reference(ws, min_col=2, min_row=start_row_pie-1, max_row=row-1)
        labels = Reference(ws, min_col=1, min_row=start_row_pie, max_row=row-1)
        
        chart_pie.add_data(data_range3, titles_from_data=True)
        chart_pie.set_categories(labels)
        chart_pie.height = 10
        chart_pie.width = 15
        
        ws.add_chart(chart_pie, "D" + str(start_row_pie))
        
        # Auto-size columns
        for col_idx, col in enumerate(ws.columns, start=1):
            max_length = 0
            column_letter = openpyxl.utils.get_column_letter(col_idx)
            for cell in col:
                try:
                    # Skip merged cells
                    if hasattr(cell, 'value') and cell.value:
                        length = len(str(cell.value))
                        if length > max_length:
                            max_length = length
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        wb.save(str(output_path))
        return True
    except Exception as e:
        print(f"❌ Erreur XLSX: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Test XLSX generation with charts"""
    print("=" * 80)
    print("🧪 TEST XLSX AVEC GRAPHIQUES (BAR, LINE, PIE)")
    print("=" * 80)
    print()
    
    output_dir = Path(__file__).parent / "generated_documents"
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = output_dir / f"test_xlsx_charts_{timestamp}.xlsx"
    
    print("📊 Génération du document XLSX avec 3 types de graphiques...")
    print("   - Graphique Barres (Bar Chart)")
    print("   - Graphique Linéaire (Line Chart)")
    print("   - Graphique Circulaire (Pie Chart)")
    print()
    
    success = create_xlsx_with_charts(output_path)
    
    if success and output_path.exists():
        file_size = output_path.stat().st_size / 1024  # KB
        print(f"✅ Document généré avec succès!")
        print(f"   📄 Fichier: {output_path.name}")
        print(f"   📊 Taille: {file_size:.2f} KB")
        print(f"   📁 Chemin: {output_path}")
        print()
        
        print("=" * 80)
        print("📊 DÉTAILS DU DOCUMENT")
        print("=" * 80)
        print("✅ Format: XLSX")
        print("✅ Graphiques inclus:")
        print("   1. Graphique Barres - Évolution du CA Mensuel")
        print("   2. Graphique Linéaire - Nombre de Clients par Mois")
        print("   3. Graphique Circulaire - CA par Trimestre")
        print("✅ Tables de données incluses")
        print("✅ Formatage automatique des colonnes")
        print("=" * 80)
        
        return True
    else:
        print("❌ Échec de la génération")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

