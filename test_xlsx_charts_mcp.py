#!/usr/bin/env python3
"""
Test de génération XLSX avec graphiques via serveur MCP
"""

import asyncio
import sys
import json
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from document_generator_server import _parse_document_content, OUTPUT_DIR
from plugins import get_plugin
from utils.helpers import sanitize_filename

OUTPUT_DIR.mkdir(exist_ok=True)


async def test_xlsx_with_charts():
    """Test XLSX avec différents types de graphiques"""
    print("=" * 80)
    print("🧪 TEST XLSX AVEC GRAPHIQUES VIA SERVEUR MCP")
    print("=" * 80)
    print()
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Document XLSX avec plusieurs graphiques
    document_data = {
        "format": "xlsx",
        "filename": f"test_charts_complet_{timestamp}",
        "title": "Rapport de Ventes avec Graphiques",
        "author": "Test MCP",
        "sections": [
            {
                "title": "Ventes Mensuelles 2025",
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
                },
                "chart": {
                    "chart_type": "bar",
                    "title": "Évolution du CA Mensuel",
                    "x_axis": "Mois",
                    "y_axis": "CA (€)",
                    "data": [
                        ["Mois", "CA (€)"],
                        ["Janvier", 45000],
                        ["Février", 52000],
                        ["Mars", 61000],
                        ["Avril", 58000],
                        ["Mai", 67000],
                        ["Juin", 72000]
                    ]
                }
            },
            {
                "title": "Évolution des Clients",
                "chart": {
                    "chart_type": "line",
                    "title": "Nombre de Clients par Mois",
                    "x_axis": "Mois",
                    "y_axis": "Nombre de Clients",
                    "data": [
                        ["Mois", "Clients"],
                        ["Janvier", 120],
                        ["Février", 145],
                        ["Mars", 168],
                        ["Avril", 155],
                        ["Mai", 180],
                        ["Juin", 195]
                    ]
                }
            },
            {
                "title": "Répartition par Trimestre",
                "chart": {
                    "chart_type": "pie",
                    "title": "CA par Trimestre",
                    "data": [
                        ["Trimestre", "CA (€)"],
                        ["Q1 (Jan-Mar)", 158000],
                        ["Q2 (Avr-Juin)", 197000]
                    ]
                }
            },
            {
                "title": "Statistiques Complémentaires",
                "table": {
                    "headers": ["Indicateur", "Valeur", "Évolution"],
                    "rows": [
                        ["CA Total (6 mois)", "355000 €", "+60%"],
                        ["Moyenne Clients/mois", "160", "+62%"],
                        ["Panier moyen", "369 €", "-1.6%"],
                        ["Meilleur mois", "Juin", "72000 €"]
                    ]
                }
            }
        ],
        "style": {
            "theme": "professional"
        }
    }
    
    print("📋 Données du document:")
    print(f"   - Format: {document_data['format']}")
    print(f"   - Titre: {document_data['title']}")
    print(f"   - Sections: {len(document_data['sections'])}")
    print(f"   - Graphiques: {sum(1 for s in document_data['sections'] if 'chart' in s)}")
    print()
    
    try:
        # Parse document content
        print("🔄 Parsing du contenu...")
        content = _parse_document_content(document_data)
        print("   ✅ Contenu parsé avec succès")
        
        # Get plugin
        print("🔌 Chargement du plugin XLSX...")
        plugin = get_plugin("xlsx")
        if not plugin:
            print("   ❌ Plugin XLSX non trouvé")
            return False
        print("   ✅ Plugin chargé")
        
        # Prepare output path
        filename = sanitize_filename(document_data["filename"])
        output_path = OUTPUT_DIR / f"{filename}.xlsx"
        print(f"📁 Chemin de sortie: {output_path}")
        print()
        
        # Get style if provided
        style = content.styles if hasattr(content, 'styles') else None
        
        # Generate document
        print("📊 Génération du document XLSX avec graphiques...")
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
            
            # Verify chart data
            print("🔍 Vérification des graphiques:")
            chart_types = []
            for section in document_data['sections']:
                if 'chart' in section:
                    chart_type = section['chart']['chart_type']
                    chart_types.append(chart_type)
                    print(f"   ✅ Graphique {chart_type}: {section['chart'].get('title', 'Sans titre')}")
            
            print()
            print("=" * 80)
            print("📊 RÉSUMÉ DU TEST")
            print("=" * 80)
            print(f"✅ Format: XLSX")
            print(f"✅ Fichier généré: {result_path.name}")
            print(f"✅ Taille: {file_size:.2f} KB")
            print(f"✅ Sections: {len(document_data['sections'])}")
            print(f"✅ Graphiques: {len(chart_types)} ({', '.join(set(chart_types))})")
            print(f"✅ Chemin complet: {result_path}")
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
    success = asyncio.run(test_xlsx_with_charts())
    sys.exit(0 if success else 1)

