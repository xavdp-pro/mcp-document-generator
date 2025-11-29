#!/usr/bin/env python3
"""
Test script using MCP protocol to generate document
"""

import asyncio
import json
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Simulate MCP call structure
async def test_generate_document():
    """Test document generation via MCP tool structure"""
    
    print("=" * 80)
    print("📄 Test génération DOCX via structure MCP")
    print("=" * 80)
    print()
    
    # Document content matching MCP tool structure
    arguments = {
        "format": "docx",
        "filename": f"courrier_avocat_{Path(__file__).parent.name}",
        "title": "Courrier à Maître",
        "author": "Xavier de Poorter",
        "sections": [
            {
                "title": "Objet : Demande de consultation juridique",
                "level": 1,
                "content": [
                    f"Paris, le {Path(__file__).parent.stat().st_mtime}",
                    "",
                    "Maître,",
                    "",
                    "Je me permets de vous solliciter concernant une question juridique nécessitant votre expertise professionnelle."
                ]
            },
            {
                "title": "Contexte",
                "level": 2,
                "content": "Actuellement confronté à une situation nécessitant des conseils juridiques avisés, je souhaiterais solliciter votre assistance professionnelle. La présente demande concerne un dossier relatif aux aspects contractuels et réglementaires d'un projet d'envergure."
            },
            {
                "title": "Demande",
                "level": 2,
                "content": "Je souhaiterais solliciter un rendez-vous à votre convenance afin de discuter de cette affaire plus en détail."
            },
            {
                "title": "Tableau récapitulatif",
                "level": 2,
                "table": {
                    "headers": ["Élément", "Description", "Statut"],
                    "rows": [
                        ["Type de consultation", "Conseil juridique contractuel", "En attente"],
                        ["Urgence", "Normale", "Sous 15 jours"],
                        ["Documents disponibles", "Contrats et pièces justificatives", "Disponibles"]
                    ]
                }
            },
            {
                "title": "Formule de politesse",
                "level": 2,
                "content": "Je vous prie d'agréer, Maître, l'expression de mes salutations les plus respectueuses.\n\nXavier de Poorter"
            }
        ],
        "style": {
            "theme": "professional",
            "header": {
                "left": "Courrier professionnel",
                "include_page_number": True
            }
        }
    }
    
    print("📋 Structure du document:")
    print(json.dumps({
        "format": arguments["format"],
        "filename": arguments["filename"],
        "title": arguments["title"],
        "sections_count": len(arguments["sections"]),
        "theme": arguments["style"]["theme"]
    }, indent=2, ensure_ascii=False))
    print()
    
    print("⚠️  Note: Pour générer le document, utilisez l'outil MCP:")
    print(f"   generate_document({json.dumps(arguments, indent=2, ensure_ascii=False)})")
    print()
    
    return True


if __name__ == "__main__":
    success = asyncio.run(test_generate_document())
    sys.exit(0 if success else 1)

