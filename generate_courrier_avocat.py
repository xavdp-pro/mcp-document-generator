#!/usr/bin/env python3
"""
Génération d'un courrier professionnel à un avocat
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Import necessary modules
from document_generator_server import _parse_document_content, OUTPUT_DIR
from plugins import get_plugin
from styles import get_theme_manager


async def main():
    """Generate professional letter to a lawyer"""
    
    print("=" * 80)
    print("📄 Génération d'un courrier professionnel à un avocat")
    print("=" * 80)
    print()
    
    # Document content for a professional letter to a lawyer
    doc_data = {
        "format": "docx",
        "filename": f"courrier_avocat_{datetime.now().strftime('%Y%m%d')}",
        "title": "Courrier à Maître",
        "author": "Xavier de Poorter",
        "sections": [
            {
                "title": "Objet : Demande de consultation juridique",
                "level": 1,
                "content": [
                    "Paris, le " + datetime.now().strftime("%d %B %Y"),
                    "",
                    "Maître,",
                    "",
                    "Je me permets de vous solliciter concernant une question juridique nécessitant votre expertise professionnelle."
                ]
            },
            {
                "title": "Contexte",
                "level": 2,
                "content": [
                    "Actuellement confronté à une situation nécessitant des conseils juridiques avisés, je souhaiterais solliciter votre assistance professionnelle. La présente demande concerne un dossier relatif aux aspects contractuels et réglementaires d'un projet d'envergure.",
                    "",
                    "Dans ce contexte, votre analyse et vos recommandations seraient particulièrement précieuses pour m'accompagner dans les prochaines étapes de ce projet."
                ]
            },
            {
                "title": "Demande",
                "level": 2,
                "content": [
                    "Je souhaiterais solliciter un rendez-vous à votre convenance afin de discuter de cette affaire plus en détail. Cette rencontre me permettrait de vous présenter le dossier dans son ensemble et de bénéficier de vos conseils éclairés.",
                    "",
                    "Dans l'attente de votre retour, je reste à votre disposition pour tout complément d'information que vous jugeriez nécessaire."
                ]
            },
            {
                "title": "Tableau récapitulatif",
                "level": 2,
                "table": {
                    "headers": ["Élément", "Description", "Statut"],
                    "rows": [
                        ["Type de consultation", "Conseil juridique contractuel", "En attente"],
                        ["Urgence", "Normale", "Sous 15 jours"],
                        ["Documents disponibles", "Contrats et pièces justificatives", "Disponibles"],
                        ["Budget estimé", "À discuter", "À définir"]
                    ]
                }
            },
            {
                "title": "Pièces jointes",
                "level": 2,
                "content": [
                    "Vous trouverez ci-joint les documents suivants :",
                    "",
                    "• Contrat initial et avenants",
                    "• Correspondance échangée",
                    "• Documents légaux de référence",
                    "",
                    "Ces pièces vous permettront d'avoir une vision complète de la situation."
                ]
            },
            {
                "title": "Formule de politesse",
                "level": 2,
                "content": [
                    "Je vous prie d'agréer, Maître, l'expression de mes salutations les plus respectueuses.",
                    "",
                    "Xavier de Poorter",
                    "Email : xavdp@pm.me",
                    "Téléphone : +33 X XX XX XX XX"
                ]
            }
        ],
        "style": {
            "theme": "professional",
            "header": {
                "left": "Courrier professionnel",
                "right": datetime.now().strftime("%d/%m/%Y"),
                "include_page_number": True
            },
            "footer": {
                "center": "Document confidentiel - Usage professionnel",
                "include_page_number": False
            }
        }
    }
    
    try:
        print("🔍 Vérification du plugin DOCX...")
        
        # Try to get plugin
        plugin = get_plugin("docx")
        if not plugin:
            print("❌ Plugin DOCX non disponible")
            print("⚠️  Les plugins nécessitent d'être exécutés via le serveur MCP")
            print()
            print("Alternative : génération via le serveur MCP directement")
            return False
        
        print("✅ Plugin DOCX trouvé")
        print()
        
        # Parse document content
        print("📝 Parsing du contenu du document...")
        doc_content = _parse_document_content(doc_data)
        print("✅ Contenu parsé")
        print()
        
        # Validate content
        print("✔️  Validation du contenu...")
        validation = await plugin.validate_content(doc_content)
        if not validation.is_valid:
            print("❌ Erreurs de validation:")
            for error in validation.errors:
                print(f"   - {error}")
            return False
        print("✅ Validation réussie")
        print()
        
        # Generate document
        print("⚙️  Génération du document DOCX...")
        output_path = OUTPUT_DIR / f"{doc_data['filename']}.docx"
        
        style = doc_content.styles
        result_path = await plugin.generate(doc_content, output_path, style)
        
        if result_path and result_path.exists():
            file_size = result_path.stat().st_size / 1024  # KB
            print()
            print("=" * 80)
            print("✅ Document généré avec succès !")
            print("=" * 80)
            print(f"📁 Fichier: {result_path}")
            print(f"📊 Taille: {file_size:.2f} KB")
            print(f"📄 Format: DOCX")
            print(f"🎨 Thème: Professional")
            print()
            print("📋 Contenu du document:")
            print("   • En-tête avec numérotation")
            print("   • Courrier professionnel complet")
            print("   • Tableau récapitulatif")
            print("   • Pièces jointes listées")
            print("   • Formule de politesse")
            print("=" * 80)
            
            return True
        else:
            print("❌ Le document n'a pas été généré")
            return False
            
    except ValueError as e:
        if "Unsupported format" in str(e):
            print("❌ Plugin DOCX non chargé")
            print()
            print("💡 Solution : Le serveur doit être exécuté comme serveur MCP")
            print("   Les plugins utilisent des imports relatifs qui nécessitent")
            print("   l'exécution via le protocole MCP standard.")
            print()
            print("📝 Pour tester, utilisez directement l'outil MCP :")
            print("   generate_document avec format='docx'")
            return False
        else:
            raise
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)

