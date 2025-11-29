#!/usr/bin/env python3
"""
Test script to check MCP Document Generator capabilities
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from document_generator_server import app


async def test_list_formats():
    """Test listing available formats"""
    print("=" * 80)
    print("📋 Test: list_formats")
    print("=" * 80)
    
    from plugins import list_plugins
    
    formats = list_plugins()
    print(f"\n✅ Formats supportés: {', '.join(formats)}")
    print(f"📊 Nombre de formats: {len(formats)}")
    
    return formats


async def test_list_themes():
    """Test listing available themes"""
    print("\n" + "=" * 80)
    print("🎨 Test: list_themes")
    print("=" * 80)
    
    from styles import get_theme_manager
    
    theme_manager = get_theme_manager()
    themes = theme_manager.list()
    print(f"\n✅ Thèmes disponibles: {', '.join(themes)}")
    
    for theme_name in themes:
        theme = theme_manager.get(theme_name)
        print(f"\n📌 {theme_name}:")
        print(f"   - Font family: {theme.font_family}")
        print(f"   - Primary color: {theme.colors.get('primary', 'N/A')}")
    
    return themes


async def test_get_plugin_info():
    """Test getting plugin information"""
    print("\n" + "=" * 80)
    print("🔌 Test: get_plugin_info")
    print("=" * 80)
    
    from plugins import get_plugin
    
    formats = ["docx", "xlsx", "pdf", "markdown"]
    
    for fmt in formats:
        try:
            plugin = get_plugin(fmt)
            if plugin:
                print(f"\n📄 {fmt.upper()}:")
                print(f"   - Classe: {plugin.__class__.__name__}")
                print(f"   - Format supporté: {fmt}")
                if hasattr(plugin, 'capabilities'):
                    print(f"   - Capacités: {plugin.capabilities}")
        except Exception as e:
            print(f"\n❌ {fmt}: Erreur - {e}")


async def test_generate_simple_document():
    """Test generating a simple document"""
    print("\n" + "=" * 80)
    print("📄 Test: generate_document (Markdown)")
    print("=" * 80)
    
    # Import the generate function
    from document_generator_server import _parse_document_content, OUTPUT_DIR
    from plugins import get_plugin
    
    # Create simple document content
    doc_data = {
        "format": "markdown",
        "filename": "test_capabilities",
        "title": "Test Document Generator",
        "author": "AJ8 Test",
        "sections": [
            {
                "title": "Introduction",
                "level": 1,
                "content": "Ceci est un test du générateur de documents MCP."
            },
            {
                "title": "Tableau de test",
                "level": 2,
                "table": {
                    "headers": ["Format", "Supporté"],
                    "rows": [
                        ["DOCX", "✅"],
                        ["XLSX", "✅"],
                        ["PDF", "✅"],
                        ["Markdown", "✅"],
                        ["ODT", "✅"],
                        ["ODS", "✅"]
                    ]
                }
            },
            {
                "title": "Conclusion",
                "level": 1,
                "content": "Le serveur MCP Document Generator fonctionne correctement."
            }
        ],
        "style": {
            "theme": "professional"
        }
    }
    
    try:
        # Parse document content
        doc_content = _parse_document_content(doc_data)
        
        # Get plugin
        plugin = get_plugin("markdown")
        if not plugin:
            print("❌ Plugin markdown non trouvé")
            return False
        
        # Generate document
        output_path = plugin.generate(doc_content, OUTPUT_DIR / "test_capabilities.md")
        
        if output_path and output_path.exists():
            file_size = output_path.stat().st_size
            print(f"\n✅ Document généré avec succès!")
            print(f"   📁 Chemin: {output_path}")
            print(f"   📊 Taille: {file_size} octets")
            
            # Show first few lines
            with open(output_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()[:10]
                print(f"\n📝 Aperçu (10 premières lignes):")
                print("─" * 80)
                for line in lines:
                    print(f"   {line.rstrip()}")
                print("─" * 80)
            
            return True
        else:
            print("❌ Document non généré")
            return False
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_list_tools():
    """Test listing MCP tools"""
    print("\n" + "=" * 80)
    print("🛠️  Test: list_tools (MCP)")
    print("=" * 80)
    
    try:
        tools = await app.list_tools()
        print(f"\n✅ Outils MCP disponibles: {len(tools)}")
        
        for tool in tools:
            print(f"\n📌 {tool.name}:")
            print(f"   - Description: {tool.description[:80]}...")
            if hasattr(tool.inputSchema, 'properties'):
                required = tool.inputSchema.get('required', [])
                if required:
                    print(f"   - Paramètres requis: {', '.join(required)}")
        
        return tools
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return None


async def main():
    """Run all tests"""
    print("=" * 80)
    print("🧪 Test des capacités du serveur MCP Document Generator")
    print("=" * 80)
    print()
    
    results = {}
    
    # Test 1: List formats
    try:
        formats = await test_list_formats()
        results['formats'] = len(formats) > 0
    except Exception as e:
        print(f"❌ Erreur: {e}")
        results['formats'] = False
    
    # Test 2: List themes
    try:
        themes = await test_list_themes()
        results['themes'] = len(themes) > 0
    except Exception as e:
        print(f"❌ Erreur: {e}")
        results['themes'] = False
    
    # Test 3: Get plugin info
    try:
        await test_get_plugin_info()
        results['plugins'] = True
    except Exception as e:
        print(f"❌ Erreur: {e}")
        results['plugins'] = False
    
    # Test 4: List MCP tools
    try:
        tools = await test_list_tools()
        results['mcp_tools'] = tools is not None and len(tools) > 0
    except Exception as e:
        print(f"❌ Erreur: {e}")
        results['mcp_tools'] = False
    
    # Test 5: Generate document
    try:
        doc_ok = await test_generate_simple_document()
        results['generation'] = doc_ok
    except Exception as e:
        print(f"❌ Erreur: {e}")
        results['generation'] = False
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 RÉSUMÉ DES TESTS")
    print("=" * 80)
    
    for test_name, success in results.items():
        status = "✅" if success else "❌"
        print(f"{status} {test_name}")
    
    all_passed = all(results.values())
    print("\n" + "=" * 80)
    if all_passed:
        print("✅ Tous les tests sont passés avec succès!")
    else:
        print("⚠️  Certains tests ont échoué")
    print("=" * 80)
    
    return all_passed


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)

