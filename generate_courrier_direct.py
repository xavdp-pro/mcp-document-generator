#!/usr/bin/env python3
"""
Génération directe d'un courrier professionnel DOCX à un avocat
En utilisant python-docx directement
"""

import sys
from pathlib import Path
from datetime import datetime

try:
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.style import WD_STYLE_TYPE
except ImportError:
    print("❌ python-docx n'est pas installé")
    print("Installation: pip install python-docx")
    sys.exit(1)


def create_avocat_letter():
    """Create a professional letter to a lawyer"""
    
    # Create document
    doc = Document()
    
    # Set up styles
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    
    # Title
    title = doc.add_heading('Courrier à Maître', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Date and place
    doc.add_paragraph('Paris, le ' + datetime.now().strftime('%d %B %Y'))
    doc.add_paragraph('')
    
    # Greeting
    doc.add_paragraph('Maître,')
    doc.add_paragraph('')
    
    # Object
    obj_para = doc.add_paragraph('Objet : Demande de consultation juridique')
    obj_para.style = 'Heading 1'
    
    # Introduction
    doc.add_paragraph(
        'Je me permets de vous solliciter concernant une question juridique '
        'nécessitant votre expertise professionnelle.'
    )
    doc.add_paragraph('')
    
    # Section: Contexte
    context_title = doc.add_heading('Contexte', level=2)
    doc.add_paragraph(
        'Actuellement confronté à une situation nécessitant des conseils juridiques avisés, '
        'je souhaiterais solliciter votre assistance professionnelle. La présente demande '
        'concerne un dossier relatif aux aspects contractuels et réglementaires d\'un projet d\'envergure.'
    )
    doc.add_paragraph('')
    doc.add_paragraph(
        'Dans ce contexte, votre analyse et vos recommandations seraient particulièrement '
        'précieuses pour m\'accompagner dans les prochaines étapes de ce projet.'
    )
    doc.add_paragraph('')
    
    # Section: Demande
    demande_title = doc.add_heading('Demande', level=2)
    doc.add_paragraph(
        'Je souhaiterais solliciter un rendez-vous à votre convenance afin de discuter de cette '
        'affaire plus en détail. Cette rencontre me permettrait de vous présenter le dossier dans '
        'son ensemble et de bénéficier de vos conseils éclairés.'
    )
    doc.add_paragraph('')
    doc.add_paragraph(
        'Dans l\'attente de votre retour, je reste à votre disposition pour tout complément '
        'd\'information que vous jugeriez nécessaire.'
    )
    doc.add_paragraph('')
    
    # Section: Tableau récapitulatif
    table_title = doc.add_heading('Tableau récapitulatif', level=2)
    
    # Create table
    table = doc.add_table(rows=1, cols=3)
    table.style = 'Light Grid Accent 1'
    
    # Header row
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Élément'
    hdr_cells[1].text = 'Description'
    hdr_cells[2].text = 'Statut'
    
    # Make header bold
    for cell in hdr_cells:
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.font.bold = True
    
    # Data rows
    rows_data = [
        ['Type de consultation', 'Conseil juridique contractuel', 'En attente'],
        ['Urgence', 'Normale', 'Sous 15 jours'],
        ['Documents disponibles', 'Contrats et pièces justificatives', 'Disponibles'],
        ['Budget estimé', 'À discuter', 'À définir']
    ]
    
    for row_data in rows_data:
        row_cells = table.add_row().cells
        row_cells[0].text = row_data[0]
        row_cells[1].text = row_data[1]
        row_cells[2].text = row_data[2]
    
    doc.add_paragraph('')
    
    # Section: Pièces jointes
    pj_title = doc.add_heading('Pièces jointes', level=2)
    doc.add_paragraph('Vous trouverez ci-joint les documents suivants :')
    doc.add_paragraph('')
    
    pieces_jointes = [
        'Contrat initial et avenants',
        'Correspondance échangée',
        'Documents légaux de référence'
    ]
    
    for pj in pieces_jointes:
        p = doc.add_paragraph(pj, style='List Bullet')
    
    doc.add_paragraph('')
    doc.add_paragraph(
        'Ces pièces vous permettront d\'avoir une vision complète de la situation.'
    )
    doc.add_paragraph('')
    
    # Closing
    closing_title = doc.add_heading('Formule de politesse', level=2)
    doc.add_paragraph(
        'Je vous prie d\'agréer, Maître, l\'expression de mes salutations les plus respectueuses.'
    )
    doc.add_paragraph('')
    
    # Signature
    doc.add_paragraph('Xavier de Poorter')
    doc.add_paragraph('Email : xavdp@pm.me')
    doc.add_paragraph('Téléphone : +33 X XX XX XX XX')
    
    # Save document
    output_dir = Path(__file__).parent / "generated_documents"
    output_dir.mkdir(exist_ok=True)
    
    filename = f"courrier_avocat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    output_path = output_dir / filename
    
    doc.save(str(output_path))
    
    return output_path


def main():
    """Main function"""
    print("=" * 80)
    print("📄 Génération d'un courrier professionnel DOCX à un avocat")
    print("=" * 80)
    print()
    
    try:
        print("⚙️  Création du document...")
        output_path = create_avocat_letter()
        
        if output_path.exists():
            file_size = output_path.stat().st_size / 1024  # KB
            
            print()
            print("=" * 80)
            print("✅ Document généré avec succès !")
            print("=" * 80)
            print(f"📁 Fichier: {output_path}")
            print(f"📊 Taille: {file_size:.2f} KB")
            print(f"📄 Format: DOCX (Microsoft Word)")
            print()
            print("📋 Contenu du document:")
            print("   ✅ Titre et date")
            print("   ✅ Objet de la demande")
            print("   ✅ Section Contexte")
            print("   ✅ Section Demande")
            print("   ✅ Tableau récapitulatif (4 lignes)")
            print("   ✅ Pièces jointes listées")
            print("   ✅ Formule de politesse")
            print("   ✅ Signature et coordonnées")
            print()
            print("🎨 Style: Professionnel")
            print("   • Police: Calibri 11pt")
            print("   • Tableaux stylisés")
            print("   • Titres hiérarchiques")
            print("=" * 80)
            
            return True
        else:
            print("❌ Le document n'a pas été créé")
            return False
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

