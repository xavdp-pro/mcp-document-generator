#!/usr/bin/env python3
"""
Test direct de génération PDF avec reportlab
"""

import sys
from pathlib import Path
from datetime import datetime

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib.colors import HexColor
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    from reportlab.lib.enums import TA_CENTER
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False
    print("❌ reportlab n'est pas installé. Installez-le avec: pip install reportlab")


def create_pdf(output_path: Path) -> bool:
    """Create a test PDF document"""
    if not HAS_REPORTLAB:
        return False
    
    try:
        # Create PDF document
        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            rightMargin=inch * 1.0,
            leftMargin=inch * 1.0,
            topMargin=inch * 1.0,
            bottomMargin=inch * 1.0,
        )
        
        # Build story (content)
        story = []
        
        # Get styles
        styles = getSampleStyleSheet()
        
        # Title style
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontSize=24,
            textColor=HexColor('#2E5090'),  # Blue
            alignment=TA_CENTER,
            spaceAfter=30,
        )
        
        # Add title
        story.append(Paragraph("Rapport Professionnel PDF", title_style))
        story.append(Spacer(1, 0.5 * inch))
        
        # Add subtitle
        subtitle_style = ParagraphStyle(
            'Subtitle',
            parent=styles['Normal'],
            fontSize=12,
            textColor=HexColor('#666666'),
            alignment=TA_CENTER,
            spaceAfter=20,
        )
        story.append(Paragraph(f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", subtitle_style))
        story.append(Spacer(1, 0.3 * inch))
        
        # Section 1: Introduction
        story.append(Paragraph("Introduction", styles['Heading1']))
        story.append(Spacer(1, 0.2 * inch))
        intro_text = (
            "Ce document PDF a été généré via le serveur MCP Document Generator. "
            "Il démontre les capacités de génération PDF avec formatage professionnel, "
            "tables stylisées et headers/footers."
        )
        story.append(Paragraph(intro_text, styles['Normal']))
        story.append(Spacer(1, 0.3 * inch))
        
        # Section 2: Table de données
        story.append(Paragraph("Statistiques de Ventes", styles['Heading2']))
        story.append(Spacer(1, 0.2 * inch))
        
        table_data = [
            ['Mois', 'CA (€)', 'Clients', 'Panier moyen (€)'],
            ['Janvier', '45,000', '120', '375'],
            ['Février', '52,000', '145', '359'],
            ['Mars', '61,000', '168', '363'],
            ['Avril', '58,000', '155', '374'],
            ['Mai', '67,000', '180', '372'],
            ['Juin', '72,000', '195', '369']
        ]
        
        pdf_table = Table(table_data)
        table_style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#4472C4')),  # Header background
            ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#FFFFFF')),   # Header text
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), HexColor('#FFFFFF')),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#D0D0D0')),
            # Alternate row colors
            ('BACKGROUND', (0, 2), (-1, 2), HexColor('#F2F2F2')),
            ('BACKGROUND', (0, 4), (-1, 4), HexColor('#F2F2F2')),
            ('BACKGROUND', (0, 6), (-1, 6), HexColor('#F2F2F2')),
        ])
        pdf_table.setStyle(table_style)
        story.append(pdf_table)
        story.append(Spacer(1, 0.3 * inch))
        
        # Section 3: Analyse
        story.append(Paragraph("Analyse des Tendances", styles['Heading2']))
        story.append(Spacer(1, 0.2 * inch))
        
        analysis = [
            "Les données montrent une croissance constante du CA sur les 6 premiers mois.",
            "Le nombre de clients a également augmenté de manière significative.",
            "Le panier moyen reste stable autour de 370€, ce qui est un bon signe de fidélisation."
        ]
        
        for para in analysis:
            story.append(Paragraph(para, styles['Normal']))
            story.append(Spacer(1, 0.1 * inch))
        
        story.append(Spacer(1, 0.2 * inch))
        
        # Section 4: Table trimestre
        story.append(Paragraph("Résultats par Trimestre", styles['Heading2']))
        story.append(Spacer(1, 0.2 * inch))
        
        table_data2 = [
            ['Trimestre', 'CA Total (€)', 'Croissance'],
            ['Q1 (Jan-Mar)', '158,000', '+38%'],
            ['Q2 (Avr-Juin)', '197,000', '+25%']
        ]
        
        pdf_table2 = Table(table_data2)
        table_style2 = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#70AD47')),  # Green header
            ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#FFFFFF')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), HexColor('#FFFFFF')),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#D0D0D0')),
            ('BACKGROUND', (0, 2), (-1, 2), HexColor('#F2F2F2')),
        ])
        pdf_table2.setStyle(table_style2)
        story.append(pdf_table2)
        story.append(Spacer(1, 0.3 * inch))
        
        # Conclusion
        story.append(Paragraph("Conclusion", styles['Heading1']))
        story.append(Spacer(1, 0.2 * inch))
        conclusion = (
            f"Les résultats sont très positifs et montrent une croissance soutenue de l'activité. "
            f"Le document a été généré avec succès via le serveur MCP Document Generator."
        )
        story.append(Paragraph(conclusion, styles['Normal']))
        
        # Build PDF
        doc.build(story)
        return True
    except Exception as e:
        print(f"❌ Erreur PDF: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Test PDF generation"""
    print("=" * 80)
    print("🧪 TEST GÉNÉRATION PDF")
    print("=" * 80)
    print()
    
    if not HAS_REPORTLAB:
        print("❌ reportlab n'est pas installé")
        print("   Installez-le avec: pip install reportlab")
        return False
    
    output_dir = Path(__file__).parent / "generated_documents"
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = output_dir / f"test_pdf_{timestamp}.pdf"
    
    print("📄 Génération du document PDF...")
    print("   - Format: PDF (A4)")
    print("   - Sections: 5")
    print("   - Tables: 2")
    print("   - Thème: Professional")
    print()
    
    success = create_pdf(output_path)
    
    if success and output_path.exists():
        file_size = output_path.stat().st_size / 1024  # KB
        print(f"✅ Document généré avec succès!")
        print(f"   📄 Fichier: {output_path.name}")
        print(f"   📊 Taille: {file_size:.2f} KB")
        print(f"   📁 Chemin: {output_path}")
        print()
        
        # Verify PDF
        print("🔍 Vérification du PDF...")
        try:
            import PyPDF2
            with open(output_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                num_pages = len(pdf_reader.pages)
                print(f"   ✅ PDF valide: {num_pages} page(s)")
        except ImportError:
            print("   ⚠️  PyPDF2 non installé, impossible de vérifier")
        except Exception as e:
            print(f"   ⚠️  Erreur de vérification: {e}")
        
        print()
        print("=" * 80)
        print("📊 RÉSUMÉ")
        print("=" * 80)
        print(f"✅ Format: PDF")
        print(f"✅ Fichier: {output_path.name}")
        print(f"✅ Taille: {file_size:.2f} KB")
        print(f"✅ Tables stylisées: Oui")
        print(f"✅ Formatage professionnel: Oui")
        print()
        print("💡 Ouvrez le fichier avec un lecteur PDF pour voir le résultat")
        print("=" * 80)
        
        return True
    else:
        print("❌ Échec de la génération")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

