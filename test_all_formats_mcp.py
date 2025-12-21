#!/usr/bin/env python3
"""
Test complet de tous les formats via le serveur MCP
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from document_generator_server import _parse_document_content, OUTPUT_DIR
from plugins import get_plugin
from styles import get_theme_manager
from utils.helpers import sanitize_filename

OUTPUT_DIR.mkdir(exist_ok=True)


async def test_format(format_name: str, document_data: dict) -> dict:
    """Test a specific format"""
    print(f"\n📄 Test {format_name.upper()}...")
    
    try:
        # Parse document content
        content = _parse_document_content(document_data)
        
        # Get plugin
        plugin = get_plugin(format_name)
        if not plugin:
            return {"success": False, "error": f"Plugin {format_name} non trouvé"}
        
        # Prepare output path
        filename = sanitize_filename(document_data["filename"])
        output_path = OUTPUT_DIR / f"{filename}.{format_name}"
        
        # Get style if provided
        style = content.styles if hasattr(content, 'styles') else None
        
        # Generate document (async if plugin supports it)
        if asyncio.iscoroutinefunction(plugin.generate):
            result_path = await plugin.generate(content, output_path, style)
        else:
            result_path = plugin.generate(content, output_path, style)
        
        if result_path and result_path.exists():
            file_size = result_path.stat().st_size / 1024  # KB
            print(f"   ✅ Succès: {result_path.name} ({file_size:.2f} KB)")
            return {"success": True, "path": result_path, "size": file_size}
        else:
            print(f"   ❌ Fichier non généré")
            return {"success": False, "error": "Fichier non créé"}
            
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return {"success": False, "error": str(e)}


async def main():
    """Test all document formats via MCP"""
    print("=" * 80)
    print("🧪 TEST COMPLET - Tous les formats via serveur MCP")
    print("=" * 80)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Test DOCX
    docx_data = {
        "format": "docx",
        "filename": f"test_mcp_docx_{timestamp}",
        "title": "Test Document DOCX via MCP",
        "author": "Test MCP",
        "sections": [
            {
                "title": "Introduction",
                "level": 1,
                "content": "Ce document teste la génération DOCX via le serveur MCP Document Generator."
            },
            {
                "title": "Tableau de données",
                "level": 2,
                "table": {
                    "headers": ["Format", "Supporté", "Extension"],
                    "rows": [
                        ["DOCX", "✅", ".docx"],
                        ["XLSX", "✅", ".xlsx"],
                        ["PDF", "✅", ".pdf"]
                    ]
                }
            },
            {
                "title": "Conclusion",
                "level": 1,
                "content": f"Document généré le {datetime.now().strftime('%d/%m/%Y %H:%M')}"
            }
        ],
        "style": {
            "theme": "professional"
        }
    }
    
    # Test XLSX
    xlsx_data = {
        "format": "xlsx",
        "filename": f"test_mcp_xlsx_{timestamp}",
        "title": "Test Document XLSX via MCP",
        "sections": [
            {
                "title": "Données Mensuelles",
                "table": {
                    "headers": ["Mois", "Ventes (€)", "Clients"],
                    "rows": [
                        ["Janvier", 10000, 100],
                        ["Février", 12000, 120],
                        ["Mars", 15000, 150]
                    ]
                },
                "chart": {
                    "chart_type": "bar",
                    "title": "Évolution des Ventes",
                    "x_axis": "Mois",
                    "y_axis": "Ventes (€)",
                    "data": [
                        ["Mois", "Ventes (€)"],
                        ["Janvier", 10000],
                        ["Février", 12000],
                        ["Mars", 15000]
                    ]
                }
            }
        ]
    }
    
    # Test ODT
    odt_data = {
        "format": "odt",
        "filename": f"test_mcp_odt_{timestamp}",
        "title": "Test Document ODT via MCP",
        "sections": [
            {
                "title": "Introduction",
                "level": 1,
                "content": "Ce document teste la génération ODT via le serveur MCP."
            },
            {
                "title": "Tableau",
                "level": 2,
                "table": {
                    "headers": ["Format", "Supporté"],
                    "rows": [
                        ["ODT", "✅"],
                        ["ODS", "✅"]
                    ]
                }
            }
        ]
    }
    
    # Test ODS
    ods_data = {
        "format": "ods",
        "filename": f"test_mcp_ods_{timestamp}",
        "title": "Test Document ODS via MCP",
        "sections": [
            {
                "title": "Données",
                "table": {
                    "headers": ["Mois", "CA"],
                    "rows": [
                        ["Janvier", 10000],
                        ["Février", 12000],
                        ["Mars", 15000]
                    ]
                }
            }
        ]
    }
    
    # Test PDF
    pdf_data = {
        "format": "pdf",
        "filename": f"test_mcp_pdf_{timestamp}",
        "title": "Test Document PDF via MCP",
        "sections": [
            {
                "title": "Introduction",
                "level": 1,
                "content": "Ce document teste la génération PDF via le serveur MCP."
            },
            {
                "title": "Tableau",
                "level": 2,
                "table": {
                    "headers": ["Format", "Supporté"],
                    "rows": [
                        ["PDF", "✅"],
                        ["Native", "✅"]
                    ]
                }
            }
        ]
    }
    
    # Test Markdown
    md_data = {
        "format": "markdown",
        "filename": f"test_mcp_md_{timestamp}",
        "title": "Test Document Markdown via MCP",
        "sections": [
            {
                "title": "Introduction",
                "level": 1,
                "content": "Ce document teste la génération Markdown via le serveur MCP."
            },
            {
                "title": "Tableau",
                "level": 2,
                "table": {
                    "headers": ["Format", "Supporté"],
                    "rows": [
                        ["Markdown", "✅"],
                        ["GFM", "✅"]
                    ]
                }
            },
            {
                "title": "Code",
                "level": 2,
                "content": "```python\nprint('Hello World')\n```"
            }
        ]
    }
    
    # Run all tests
    results = {}
    
    formats_to_test = [
        ("docx", docx_data),
        ("xlsx", xlsx_data),
        ("odt", odt_data),
        ("ods", ods_data),
        ("pdf", pdf_data),
        ("markdown", md_data),
    ]
    
    for format_name, data in formats_to_test:
        result = await test_format(format_name, data)
        results[format_name] = result
        await asyncio.sleep(0.5)  # Small delay between tests
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 RÉSUMÉ DES TESTS MCP")
    print("=" * 80)
    
    for format_name, result in results.items():
        if result.get("success"):
            if result.get("path"):
                print(f"✅ {format_name.upper()}: {result['path'].name} ({result['size']:.2f} KB)")
            else:
                print(f"✅ {format_name.upper()}: Généré (fichier non localisé)")
        else:
            print(f"❌ {format_name.upper()}: Échec")
            if "error" in result:
                print(f"   Erreur: {result['error'][:100]}")
    
    print("\n" + "=" * 80)
    
    all_success = all(r.get("success", False) for r in results.values())
    success_count = sum(1 for r in results.values() if r.get("success"))
    
    print(f"📈 Résultat: {success_count}/{len(results)} formats testés avec succès")
    
    if all_success:
        print("✅ Tous les tests sont passés !")
    else:
        print("⚠️  Certains tests ont échoué")
    
    return all_success


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)

