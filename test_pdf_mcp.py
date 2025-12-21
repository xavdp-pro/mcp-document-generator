#!/usr/bin/env python3
"""
Test de génération PDF via serveur MCP
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from document_generator_server import _parse_document_content, OUTPUT_DIR
from plugins import get_plugin
from utils.helpers import sanitize_filename

OUTPUT_DIR.mkdir(exist_ok=True)


async def test_pdf_generation():
    """Test PDF generation via MCP"""
    print("=" * 80)
    print("🧪 TEST GÉNÉRATION PDF VIA SERVEUR MCP")
    print("=" * 80)
    print()
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Document PDF avec tables, sections, headers/footers
    document_data = {
        "format": "pdf",
        "filename": f"test_pdf_complet_{timestamp}",
        "title": "Rapport Professionnel PDF",
        "author": "Serveur MCP Document Generator",
        "sections": [
            {
                "title": "Introduction",
                "level": 1,
                "content": "Ce document PDF a été généré via le serveur MCP Document Generator. Il démontre les capacités de génération PDF avec formatage professionnel, tables stylisées et headers/footers."
            },
            {
                "title": "Statistiques de Ventes",
                "level": 2,
                "content": "Le tableau suivant présente les statistiques de ventes pour le premier semestre 2025.",
                "table": {
                    "headers": ["Mois", "CA (€)", "Clients", "Panier moyen (€)"],
                    "rows": [
                        ["Janvier", 45000, 120, 375],
                        ["Février", 52000, 145, 359],
                        ["Mars", 61000, 168, 363],
                        ["Avril", 58000, 155, 374],
                        ["Mai", 67000, 180, 372],
                        ["Juin", 72000, 195, 369]
                    ]
                }
            },
            {
                "title": "Analyse des Tendances",
                "level": 2,
                "content": [
                    "Les données montrent une croissance constante du CA sur les 6 premiers mois.",
                    "Le nombre de clients a également augmenté de manière significative.",
                    "Le panier moyen reste stable autour de 370€, ce qui est un bon signe de fidélisation."
                ]
            },
            {
                "title": "Résultats par Trimestre",
                "level": 2,
                "table": {
                    "headers": ["Trimestre", "CA Total (€)", "Croissance"],
                    "rows": [
                        ["Q1 (Jan-Mar)", 158000, "+38%"],
                        ["Q2 (Avr-Juin)", 197000, "+25%"]
                    ]
                }
            },
            {
                "title": "Conclusion",
                "level": 1,
                "content": f"Rapport généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}. Les résultats sont très positifs et montrent une croissance soutenue de l'activité."
            }
        ],
        "style": {
            "theme": "professional",
            "header": {
                "center": "Rapport Professionnel PDF",
                "include_page_number": False
            },
            "footer": {
                "center": "Confidentiel",
                "include_page_number": True
            }
        }
    }
    
    print("📋 Données du document:")
    print(f"   - Format: {document_data['format']}")
    print(f"   - Titre: {document_data['title']}")
    print(f"   - Auteur: {document_data['author']}")
    print(f"   - Sections: {len(document_data['sections'])}")
    print(f"   - Tables: {sum(1 for s in document_data['sections'] if 'table' in s)}")
    print(f"   - Thème: {document_data['style']['theme']}")
    print()
    
    try:
        # Parse document content
        print("🔄 Parsing du contenu...")
        content = _parse_document_content(document_data)
        print("   ✅ Contenu parsé avec succès")
        
        # Get plugin
        print("🔌 Chargement du plugin PDF...")
        try:
            plugin = get_plugin("pdf")
            if not plugin:
                print("   ❌ Plugin PDF non trouvé")
                return False
            print("   ✅ Plugin chargé")
        except Exception as e:
            print(f"   ❌ Erreur lors du chargement du plugin: {e}")
            print("   💡 Vérifiez que reportlab est installé: pip install reportlab")
            return False
        
        # Prepare output path
        filename = sanitize_filename(document_data["filename"])
        output_path = OUTPUT_DIR / f"{filename}.pdf"
        print(f"📁 Chemin de sortie: {output_path}")
        print()
        
        # Get style if provided
        style = content.styles if hasattr(content, 'styles') else None
        
        # Generate document
        print("📄 Génération du document PDF...")
        if asyncio.iscoroutinefunction(plugin.generate):
            result_path = await plugin.generate(content, output_path, style)
        else:
            result_path = plugin.generate(content, output_path, style)
        
        if result_path and result_path.exists():
            file_size = result_path.stat().st_size / 1024  # KB
            print(f"   ✅ Document généré avec succès!")
            print(f"   📄 Fichier: {result_path.name}")
            print(f"   📊 Taille: {file_size:.2f} KB")
            print()
            
            # Verify PDF
            print("🔍 Vérification du PDF...")
            try:
                # Try to read PDF metadata
                import PyPDF2
                with open(result_path, 'rb') as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    num_pages = len(pdf_reader.pages)
                    print(f"   ✅ PDF valide: {num_pages} page(s)")
                    if pdf_reader.metadata:
                        print(f"   📌 Titre: {pdf_reader.metadata.get('/Title', 'N/A')}")
                        print(f"   👤 Auteur: {pdf_reader.metadata.get('/Author', 'N/A')}")
            except ImportError:
                print("   ⚠️  PyPDF2 non installé, impossible de vérifier les métadonnées")
            except Exception as e:
                print(f"   ⚠️  Erreur de vérification: {e}")
            
            print()
            print("=" * 80)
            print("📊 RÉSUMÉ DU TEST")
            print("=" * 80)
            print(f"✅ Format: PDF")
            print(f"✅ Fichier généré: {result_path.name}")
            print(f"✅ Taille: {file_size:.2f} KB")
            print(f"✅ Sections: {len(document_data['sections'])}")
            print(f"✅ Tables: {sum(1 for s in document_data['sections'] if 'table' in s)}")
            print(f"✅ Headers/Footers: {'Oui' if style else 'Non'}")
            print(f"✅ Chemin complet: {result_path}")
            print()
            print("💡 Ouvrez le fichier avec un lecteur PDF pour voir le résultat")
            print("=" * 80)
            
            return True
        else:
            print("   ❌ Fichier non généré")
            return False
            
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(test_pdf_generation())
    sys.exit(0 if success else 1)

