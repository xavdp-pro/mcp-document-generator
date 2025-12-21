#!/usr/bin/env python3
"""
Test corrigé de génération XLSX avec graphiques correctement positionnés
"""

import sys
from pathlib import Path
from datetime import datetime

import openpyxl
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment
import openpyxl.utils


def create_xlsx_with_charts(output_path: Path) -> bool:
    """Create a test XLSX document with multiple chart types, correctly positioned"""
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
        header_row = row
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=row, column=col)
            cell.value = header
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            cell.alignment = Alignment(horizontal='center')
        
        # Data
        row += 1
        data_start_row = row
        data = [
            ['Janvier', 45000, 120, 375],
            ['Février', 52000, 145, 359],
            ['Mars', 61000, 168, 363],
            ['Avril', 58000, 155, 374],
            ['Mai', 67000, 180, 372],
            ['Juin', 72000, 195, 369]
        ]
        
        for row_data in data:
            for col_idx, value in enumerate(row_data, start=1):
                cell = ws.cell(row=row, column=col_idx, value=value)
                if col_idx > 1:  # Numbers
                    cell.number_format = '#,##0'
            row += 1
        data_end_row = row - 1
        
        # Bar Chart - Positionné à droite de la table
        chart_bar = BarChart()
        chart_bar.type = "col"
        chart_bar.style = 10
        chart_bar.title = "Évolution du CA Mensuel"
        chart_bar.y_axis.title = "CA (€)"
        chart_bar.x_axis.title = "Mois"
        
        # Utiliser les données du tableau réel
        data_range = Reference(ws, min_col=2, min_row=header_row, max_row=data_end_row)
        categories = Reference(ws, min_col=1, min_row=data_start_row, max_row=data_end_row)
        
        chart_bar.add_data(data_range, titles_from_data=True)
        chart_bar.set_categories(categories)
        chart_bar.height = 10
        chart_bar.width = 15
        
        # Positionner le graphique à droite (colonne F, après les données)
        ws.add_chart(chart_bar, "F4")
        
        # Section 2: Evolution Clients - Line Chart
        row += 2  # Espacement
        section2_start = row
        ws[f'A{row}'] = 'Évolution des Clients'
        ws[f'A{row}'].font = Font(bold=True, size=14)
        
        row += 1
        headers2 = ['Mois', 'Nombre de Clients']
        header_row2 = row
        for col, header in enumerate(headers2, start=1):
            cell = ws.cell(row=row, column=col)
            cell.value = header
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
            cell.alignment = Alignment(horizontal='center')
        
        row += 1
        data_start_row2 = row
        data2 = [
            ['Janvier', 120],
            ['Février', 145],
            ['Mars', 168],
            ['Avril', 155],
            ['Mai', 180],
            ['Juin', 195]
        ]
        
        for row_data in data2:
            for col_idx, value in enumerate(row_data, start=1):
                ws.cell(row=row, column=col_idx, value=value)
            row += 1
        data_end_row2 = row - 1
        
        # Line Chart
        chart_line = LineChart()
        chart_line.title = "Nombre de Clients par Mois"
        chart_line.y_axis.title = "Nombre de Clients"
        chart_line.x_axis.title = "Mois"
        chart_line.style = 13
        chart_line.y_axis.majorGridlines = None
        
        data_range2 = Reference(ws, min_col=2, min_row=header_row2, max_row=data_end_row2)
        categories2 = Reference(ws, min_col=1, min_row=data_start_row2, max_row=data_end_row2)
        
        chart_line.add_data(data_range2, titles_from_data=True)
        chart_line.set_categories(categories2)
        chart_line.height = 10
        chart_line.width = 15
        
        # Positionner à droite (colonne D)
        ws.add_chart(chart_line, f"D{section2_start + 1}")
        
        # Section 3: Répartition Trimestre - Pie Chart
        row += 2  # Espacement
        section3_start = row
        ws[f'A{row}'] = 'Répartition par Trimestre'
        ws[f'A{row}'].font = Font(bold=True, size=14)
        
        row += 1
        headers3 = ['Trimestre', 'CA (€)']
        header_row3 = row
        for col, header in enumerate(headers3, start=1):
            cell = ws.cell(row=row, column=col)
            cell.value = header
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
            cell.alignment = Alignment(horizontal='center')
        
        row += 1
        data_start_row3 = row
        data3 = [
            ['Q1 (Jan-Mar)', 158000],
            ['Q2 (Avr-Juin)', 197000]
        ]
        
        for row_data in data3:
            for col_idx, value in enumerate(row_data, start=1):
                cell = ws.cell(row=row, column=col_idx, value=value)
                if col_idx == 2:
                    cell.number_format = '#,##0'
            row += 1
        data_end_row3 = row - 1
        
        # Pie Chart
        chart_pie = PieChart()
        chart_pie.title = "CA par Trimestre"
        
        data_range3 = Reference(ws, min_col=2, min_row=header_row3, max_row=data_end_row3)
        labels = Reference(ws, min_col=1, min_row=data_start_row3, max_row=data_end_row3)
        
        chart_pie.add_data(data_range3, titles_from_data=True)
        chart_pie.set_categories(labels)
        chart_pie.height = 10
        chart_pie.width = 15
        
        # Positionner à droite (colonne D)
        ws.add_chart(chart_pie, f"D{section3_start + 1}")
        
        # Auto-size columns (en évitant les cellules fusionnées)
        for col_idx in range(1, ws.max_column + 1):
            max_length = 0
            column_letter = openpyxl.utils.get_column_letter(col_idx)
            
            # Parcourir toutes les lignes
            for row_idx in range(1, ws.max_row + 1):
                cell = ws.cell(row=row_idx, column=col_idx)
                # Ignorer les cellules fusionnées
                if cell.value and not isinstance(cell, openpyxl.cell.cell.MergedCell):
                    try:
                        length = len(str(cell.value))
                        if length > max_length:
                            max_length = length
                    except:
                        pass
            
            adjusted_width = min(max_length + 2, 50)
            if adjusted_width > 0:
                ws.column_dimensions[column_letter].width = adjusted_width
        
        wb.save(str(output_path))
        
        # Vérifier que les graphiques sont bien dans le fichier
        wb_check = openpyxl.load_workbook(output_path, data_only=False)
        ws_check = wb_check.active
        print(f"✅ Graphiques dans le fichier: {len(ws_check._charts)}")
        for i, chart in enumerate(ws_check._charts):
            print(f"   Graphique {i+1}: {type(chart).__name__} - {chart.title.text if hasattr(chart.title, 'text') else 'Titre'}")
        
        return True
    except Exception as e:
        print(f"❌ Erreur XLSX: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Test XLSX generation with charts"""
    print("=" * 80)
    print("🧪 TEST XLSX AVEC GRAPHIQUES (CORRIGÉ)")
    print("=" * 80)
    print()
    
    output_dir = Path(__file__).parent / "generated_documents"
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = output_dir / f"test_xlsx_charts_corrected_{timestamp}.xlsx"
    
    print("📊 Génération du document XLSX avec 3 types de graphiques...")
    print("   - Graphique Barres (Bar Chart) - Positionné colonne F")
    print("   - Graphique Linéaire (Line Chart) - Positionné colonne D")
    print("   - Graphique Circulaire (Pie Chart) - Positionné colonne D")
    print()
    
    success = create_xlsx_with_charts(output_path)
    
    if success and output_path.exists():
        file_size = output_path.stat().st_size / 1024  # KB
        print()
        print("=" * 80)
        print("📊 RÉSUMÉ")
        print("=" * 80)
        print(f"✅ Format: XLSX")
        print(f"✅ Fichier généré: {output_path.name}")
        print(f"✅ Taille: {file_size:.2f} KB")
        print(f"✅ Chemin: {output_path}")
        print()
        print("💡 Les graphiques sont positionnés à droite des tableaux de données")
        print("   Ouvrez le fichier dans Excel/LibreOffice pour les voir")
        print("=" * 80)
        
        return True
    else:
        print("❌ Échec de la génération")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

