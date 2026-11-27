# 📄 MCP Document Generator

**Serveur MCP pour génération de documents professionnels avec architecture plugin modulaire**

## 📋 Description

Serveur MCP permettant la génération automatique de documents professionnels dans multiples formats (DOCX, XLSX, ODT, ODS, PDF, Markdown) avec une architecture plugin modulaire permettant l'ajout facile de nouveaux formats.

## 🎯 Fonctionnalités

- ✅ Architecture plugin modulaire (facile d'ajouter de nouveaux formats)
- ✅ Génération DOCX avec formatage professionnel
- ✅ Génération XLSX avec graphiques et formules
- ✅ Génération ODT/ODS (OpenDocument, compatible LibreOffice)
- ✅ Génération PDF haute qualité
- ✅ Génération Markdown (GFM)
- ✅ Système de thèmes (Professional, Modern, Minimal)
- ✅ Tables, images, graphiques
- ✅ Headers/Footers avec numérotation
- ✅ Conversion entre formats (via LibreOffice)
- ✅ Rendu optimal pour chaque format

## 🏗️ Architecture

Le serveur utilise une architecture plugin modulaire :

```
mcp-document-generator/
├── plugins/              # Plugins pour chaque format
│   ├── base.py           # Classe de base DocumentPlugin
│   ├── docx_plugin.py   # Plugin DOCX
│   ├── xlsx_plugin.py    # Plugin XLSX
│   ├── odt_plugin.py     # Plugin ODT
│   ├── ods_plugin.py     # Plugin ODS
│   ├── pdf_plugin.py     # Plugin PDF
│   └── markdown_plugin.py # Plugin Markdown
├── styles/               # Système de thèmes
│   ├── theme_manager.py
│   └── themes/
├── utils/                # Utilitaires
└── document_generator_server.py  # Serveur MCP principal
```

Chaque format est implémenté comme un plugin indépendant, facilitant l'ajout de nouveaux formats.

## 🛠️ Installation

### Prérequis

- Python 3.8+
- LibreOffice (pour conversions PDF/ODT/ODS)
- Environnement virtuel Python partagé dans `/venv`

### Installation des dépendances

```bash
cd /apps/aj7/app/mcp-document-generator
source /venv/bin/activate
pip install -r requirements.txt
```

### Configuration

Créez un fichier `.env` dans le répertoire du projet avec la configuration suivante :

```env
VENV_PATH=/venv
OUTPUT_DIR=/apps/aj7/app/mcp-document-generator/generated_documents
TEMPLATES_DIR=/apps/aj7/app/mcp-document-generator/templates
```

**Note :** Le fichier `.env` doit être créé manuellement. Le serveur utilisera les valeurs par défaut si le fichier n'existe pas.

## 🚀 Utilisation

### Démarrer le serveur

```bash
cd /apps/aj7/app/mcp-document-generator
source /venv/bin/activate
python document_generator_server.py
```

### Outils MCP disponibles

1. **generate_document** - Générer un document dans le format spécifié
2. **list_formats** - Lister tous les formats supportés avec leurs capacités
3. **convert_document** - Convertir un document d'un format à un autre
4. **get_plugin_info** - Obtenir des informations détaillées sur un plugin (pour agents IA)
5. **list_themes** - Lister tous les thèmes disponibles
6. **list_generated_documents** - Lister les documents générés

## 📝 Formats Supportés

### DOCX (Microsoft Word)
- Tables avec en-têtes stylisés
- Images avec légendes
- Headers/Footers
- Numérotation automatique
- Thèmes professionnels

### XLSX (Microsoft Excel)
- Feuilles multiples
- Graphiques (bar, line, pie)
- Formules Excel
- Formatage automatique
- Colonnes auto-ajustées

### ODT/ODS (OpenDocument)
- Compatible LibreOffice
- Formatage professionnel
- Tables et images
- Standards ODF

### PDF
- Génération native haute qualité
- Tables stylisées
- Images vectorielles
- Headers/Footers
- Numérotation pages

### Markdown
- GitHub Flavored Markdown (GFM)
- Tables
- Images avec alt text
- Code blocks
- Liens

## 🎨 Thèmes Disponibles

- **Professional** : Style corporate, couleurs sobres, typographie classique
- **Modern** : Design contemporain, couleurs vives, espacement généreux
- **Minimal** : Style épuré, maximum de blanc, typographie simple

## 💡 Exemple d'utilisation

### Générer un document DOCX

```json
{
  "format": "docx",
  "filename": "rapport",
  "title": "Rapport Mensuel",
  "author": "John Doe",
  "sections": [
    {
      "title": "Introduction",
      "level": 1,
      "content": "Ce rapport présente les résultats du mois."
    },
    {
      "title": "Statistiques",
      "level": 1,
      "table": {
        "headers": ["Métrique", "Valeur"],
        "rows": [
          ["Ventes", "1000€"],
          ["Clients", "50"]
        ]
      }
    }
  ],
  "style": {
    "theme": "professional"
  }
}
```

### Générer un document XLSX

#### XLSX avec tableaux uniquement

```json
{
  "format": "xlsx",
  "filename": "ventes",
  "title": "Rapport de Ventes",
  "sections": [
    {
      "title": "Ventes Mensuelles",
      "table": {
        "headers": ["Mois", "CA", "Clients"],
        "rows": [
          ["Janvier", 10000, 100],
          ["Février", 12000, 120]
        ]
      }
    }
  ]
}
```

#### XLSX avec graphiques (bar, line, pie)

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

**Types de graphiques disponibles :**
- `bar` : Graphique en barres (BarChart)
- `line` : Graphique linéaire (LineChart)  
- `pie` : Graphique circulaire (PieChart)

## 🔌 Ajouter un Nouveau Format (pour Agents IA)

Pour ajouter un nouveau format, créez un plugin :

1. Créez `plugins/{format}_plugin.py`
2. Héritez de `DocumentPlugin`
3. Implémentez les méthodes requises
4. Le plugin sera automatiquement découvert

Voir `PLUGIN_DEVELOPMENT_GUIDE.md` pour le guide complet.

## 📚 Documentation

- **📖 Documentation complète** : `DOCUMENTATION_COMPLETE.md` (tous les formats, exemples, tests)
- **Guide de développement de plugins** : `PLUGIN_DEVELOPMENT_GUIDE.md`
- **Workflow d'utilisation** : `EXPLICATION_WORKFLOW.md` (comment l'agent IA utilise le serveur MCP)
- **Exemple XLSX avec graphiques** : `example_xlsx_with_charts.json`
- **Architecture** : Voir le plan dans `.plan.md`

### Tests disponibles

```bash
# Test de génération pour tous les formats supportés
python3 test_all_formats.py

# Test des capacités du serveur MCP
python3 test_capabilities.py
```

## 🔧 Configuration Avancée

### Personnaliser les thèmes

Les thèmes sont définis dans `styles/themes/`. Vous pouvez créer de nouveaux thèmes en héritant de la classe `Theme`.

### Personnaliser les répertoires

Modifiez le fichier `.env` pour changer les répertoires de sortie et de templates.

## 📊 Structure des Données

Tous les plugins utilisent la même structure `DocumentContent` :

- `title` : Titre du document
- `author` : Auteur (optionnel)
- `sections` : Liste de sections
  - `title` : Titre de section
  - `level` : Niveau de titre (1-6)
  - `content` : Contenu texte
  - `table` : Données de tableau (headers, rows)
  - `chart` : Graphique (pour XLSX uniquement)
    - `chart_type` : Type de graphique (`bar`, `line`, `pie`)
    - `title` : Titre du graphique
    - `x_axis` : Label de l'axe X (optionnel)
    - `y_axis` : Label de l'axe Y (optionnel)
    - `data` : Données du graphique (première ligne = headers, suivantes = valeurs)
  - `image` : Image
  - `page_break` : Saut de page

## 🎯 Rendu Optimal

Chaque plugin est optimisé pour produire le meilleur rendu possible :

- Polices système optimisées
- Espacements calculés automatiquement
- Couleurs harmonieuses selon le thème
- Graphiques haute qualité
- Images redimensionnées intelligemment
- Tableaux avec bordures et alternance de couleurs

## 📦 Dépendances

Voir `requirements.txt` pour la liste complète des dépendances.

## 🔄 Conversion de Formats

Le serveur supporte la conversion entre formats via LibreOffice :

- DOCX → PDF
- DOCX → ODT
- ODT → DOCX
- XLSX → ODS
- ODS → XLSX

## 📝 Notes

- Le serveur utilise l'environnement virtuel partagé dans `/venv`
- Les documents sont générés dans `OUTPUT_DIR` (configurable)
- LibreOffice doit être installé pour les conversions

---

**Version :** 2.0.0  
**Date :** Novembre 2025  
**Architecture :** Plugin modulaire  
**License :** Propriétaire

---

## Support

If you find this project useful and would like to support its development, you can buy me a coffee:

[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-support-FFDD00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://buymeacoffee.com/xavdp)
