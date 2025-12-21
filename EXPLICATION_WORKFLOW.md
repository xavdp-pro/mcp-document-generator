# 📖 Explication : Comment utiliser le serveur MCP Document Generator

## 🎯 Vue d'ensemble

Le serveur MCP Document Generator est un **serveur MCP** qui permet aux agents IA de générer des documents professionnels (DOCX, XLSX, PDF, etc.) via le protocole MCP.

## 🔄 Workflow complet

### 1️⃣ **Ce que fait le serveur MCP**

Le serveur MCP document-generator :
- ✅ Expose des **outils MCP** (`generate_document`, `list_formats`, etc.)
- ✅ Reçoit une **requête JSON** avec les données du document
- ✅ **Parse et valide** les données
- ✅ Utilise le **plugin approprié** (docx, xlsx, pdf, etc.)
- ✅ **Génère le fichier** et retourne le chemin

### 2️⃣ **Ce que l'agent IA doit faire en amont**

Avant d'appeler le serveur MCP, l'agent doit :

1. **Préparer les données** au format JSON attendu
2. **Structurer** les sections, tables, graphiques
3. **Appeler l'outil MCP** `generate_document` via MCPService

### 3️⃣ **Comment l'agent appelle le serveur**

#### Via MCPService (méthode générique)

L'agent utilise `MCPService._call_mcp_server()` :

```python
# Dans MCPService
mcp_request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
        "name": "generate_document",
        "arguments": {
            "format": "xlsx",
            "filename": "rapport_ventes",
            "title": "Rapport de Ventes",
            "sections": [
                {
                    "title": "Ventes Mensuelles",
                    "table": {
                        "headers": ["Mois", "Ventes"],
                        "rows": [["Janvier", 10000], ["Février", 12000]]
                    },
                    "chart": {
                        "chart_type": "bar",
                        "title": "Évolution des Ventes",
                        "data": [["Mois", "Ventes"], ["Janvier", 10000], ["Février", 12000]]
                    }
                }
            ],
            "style": {"theme": "professional"}
        }
    }
}

result = await mcp_service._call_mcp_server(
    command=server.command,
    args=server.args,
    request=mcp_request,
    env=env,
    timeout=60
)
```

### 4️⃣ **Exemple concret : XLSX avec graphiques**

#### Structure JSON pour un XLSX avec graphiques :

```json
{
  "format": "xlsx",
  "filename": "rapport_ventes_avec_graphiques",
  "title": "Rapport de Ventes Mensuel",
  "author": "Xavier de Poorter",
  "sections": [
    {
      "title": "Ventes Mensuelles",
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
        "title": "Évolution des Ventes Mensuelles",
        "x_axis": "Mois",
        "y_axis": "Ventes (€)",
        "data": [
          ["Mois", "Ventes (€)"],
          ["Janvier", 10000],
          ["Février", 12000],
          ["Mars", 15000]
        ]
      }
    },
    {
      "title": "Répartition par Trimestre",
      "chart": {
        "chart_type": "pie",
        "title": "CA par Trimestre",
        "data": [
          ["Trimestre", "CA"],
          ["Q1", 37000],
          ["Q2", 60000]
        ]
      }
    }
  ],
  "style": {
    "theme": "professional"
  }
}
```

### 5️⃣ **Ce que le serveur fait avec ces données**

1. **Parse** : `_parse_document_content(arguments)` transforme le JSON en objets Python (`DocumentContent`, `Section`, `Table`, `Chart`)
2. **Valide** : `plugin.validate_content(content)` vérifie que les données sont correctes
3. **Génère** : `plugin.generate(content, output_path, style)` crée le fichier
4. **Retourne** : Le chemin du fichier généré

### 6️⃣ **Types de graphiques supportés**

- **`bar`** : Graphique en barres (BarChart)
- **`line`** : Graphique linéaire (LineChart)
- **`pie`** : Graphique circulaire (PieChart)

### 7️⃣ **Enregistrement dans le registry**

Le serveur doit être enregistré dans `/apps/aj8/app/aj8-backend/mcp_servers/registry.py` :

```python
MCPServer(
    id="document-generator",
    name="Document Generator",
    description="Génération de documents professionnels (DOCX, XLSX, PDF, etc.)",
    command=settings.VENV_PYTHON,
    args=[str(APP_DIR / "mcp-document-generator" / "document_generator_server.py")],
    env={},
    category="productivity"
)
```

### 8️⃣ **Méthode MCPService dédiée (à créer)**

Pour faciliter l'utilisation, créer une méthode dans `MCPService` :

```python
async def generate_document(
    self,
    format: str,
    filename: str,
    title: str,
    sections: List[Dict],
    author: Optional[str] = None,
    style: Optional[Dict] = None,
    agent_config_json: Optional[Dict] = None
) -> Optional[Dict[str, Any]]:
    """Generate a document using document-generator MCP server"""
    # Check permissions
    # Get server from registry
    # Prepare MCP request
    # Call server
    # Return result
```

## 📝 Résumé

**Le serveur MCP** :
- Reçoit les données structurées en JSON
- Génère le document via le plugin approprié
- Retourne le chemin du fichier

**L'agent IA** :
- Structure les données (sections, tables, charts) en JSON
- Appelle l'outil MCP `generate_document` avec ces données
- Reçoit le chemin du fichier généré

**Pas besoin** :
- L'agent n'a pas besoin de connaître les détails techniques (openpyxl, python-docx, etc.)
- Le serveur MCP s'occupe de tout le rendu et formatage

