#!/usr/bin/env python3
"""
MCP Server for Document Generation
Allows AI agents to generate documents in multiple formats: DOCX, XLSX, ODT, ODS, PDF, Markdown.
Uses a plugin-based architecture for easy extension.
"""

import asyncio
import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime
from dotenv import load_dotenv

from mcp.server import Server
from mcp.types import Tool, TextContent

# Load environment variables
env_path = Path(__file__).parent / '.env'
if env_path.exists():
    load_dotenv(env_path)

# Import plugins and utilities
from plugins import get_plugin, list_plugins
from plugins.base import DocumentContent, Section, Table, Image, StyleConfig, HeaderFooter
from styles import get_theme_manager
from utils.helpers import ensure_output_dir, sanitize_filename, get_file_size
from utils.conversion import convert_with_libreoffice

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("document-generator-mcp")

# Initialize MCP server
app = Server("document-generator")

# Configuration from environment
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "/apps/aj7/app/mcp-document-generator/generated_documents"))
TEMPLATES_DIR = Path(os.getenv("TEMPLATES_DIR", "/apps/aj7/app/mcp-document-generator/templates"))

# Ensure directories exist
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================================
# Helper Functions
# ============================================================================

def _parse_document_content(data: Dict[str, Any]) -> DocumentContent:
    """Parse document content from MCP tool arguments"""
    sections = []
    for section_data in data.get("sections", []):
        section = Section(
            title=section_data.get("title"),
            level=section_data.get("level", 1),
            content=section_data.get("content", ""),
            page_break=section_data.get("page_break", False)
        )
        
        # Parse table
        if "table" in section_data:
            table_data = section_data["table"]
            section.table = Table(
                headers=table_data.get("headers", []),
                rows=table_data.get("rows", [])
            )
        
        # Parse image
        if "image" in section_data:
            img_data = section_data["image"]
            section.image = Image(
                path=img_data.get("path", ""),
                width=img_data.get("width"),
                height=img_data.get("height"),
                alt_text=img_data.get("alt_text"),
                caption=img_data.get("caption")
            )
        
        # Parse chart
        if "chart" in section_data:
            chart_data = section_data["chart"]
            from plugins.base import Chart
            section.chart = Chart(
                chart_type=chart_data.get("chart_type", "bar"),
                data=chart_data.get("data", []),
                title=chart_data.get("title"),
                x_axis=chart_data.get("x_axis"),
                y_axis=chart_data.get("y_axis")
            )
        
        sections.append(section)
    
    # Parse style config
    style = None
    if "style" in data:
        style_data = data["style"]
        header = None
        footer = None
        
        if "header" in style_data:
            h_data = style_data["header"]
            header = HeaderFooter(
                left=h_data.get("left"),
                center=h_data.get("center"),
                right=h_data.get("right"),
                include_page_number=h_data.get("include_page_number", False)
            )
        
        if "footer" in style_data:
            f_data = style_data["footer"]
            footer = HeaderFooter(
                left=f_data.get("left"),
                center=f_data.get("center"),
                right=f_data.get("right"),
                include_page_number=f_data.get("include_page_number", False)
            )
        
        style = StyleConfig(
            theme=style_data.get("theme", "professional"),
            font_family=style_data.get("font_family"),
            font_size=style_data.get("font_size"),
            colors=style_data.get("colors", {}),
            margins=style_data.get("margins", {}),
            header=header,
            footer=footer
        )
    
    return DocumentContent(
        title=data["title"],
        author=data.get("author"),
        metadata=data.get("metadata", {}),
        sections=sections,
        styles=style
    )


# ============================================================================
# MCP Tools
# ============================================================================

@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available document generation tools"""
    available_formats = list_plugins()
    
    return [
        Tool(
            name="generate_document",
            description="Generate a document in the specified format (docx, xlsx, odt, ods, pdf, markdown)",
            inputSchema={
                "type": "object",
                "properties": {
                    "format": {
                        "type": "string",
                        "enum": available_formats,
                        "description": "Document format"
                    },
                    "filename": {
                        "type": "string",
                        "description": "Output filename (without extension)"
                    },
                    "title": {
                        "type": "string",
                        "description": "Document title"
                    },
                    "author": {
                        "type": "string",
                        "description": "Document author"
                    },
                    "sections": {
                        "type": "array",
                        "description": "List of document sections",
                        "items": {
                            "type": "object",
                            "properties": {
                                "title": {"type": "string"},
                                "level": {"type": "integer", "default": 1},
                                "content": {"type": ["string", "array"]},
                                "table": {
                                    "type": "object",
                                    "properties": {
                                        "headers": {"type": "array"},
                                        "rows": {"type": "array"}
                                    }
                                },
                                "image": {
                                    "type": "object",
                                    "properties": {
                                        "path": {"type": "string"},
                                        "width": {"type": "number"},
                                        "height": {"type": "number"},
                                        "alt_text": {"type": "string"},
                                        "caption": {"type": "string"}
                                    }
                                },
                                "chart": {
                                    "type": "object",
                                    "description": "Chart data for XLSX documents (bar, line, pie)",
                                    "properties": {
                                        "chart_type": {
                                            "type": "string",
                                            "enum": ["bar", "line", "pie"],
                                            "description": "Type of chart"
                                        },
                                        "title": {"type": "string", "description": "Chart title"},
                                        "x_axis": {"type": "string", "description": "X-axis label"},
                                        "y_axis": {"type": "string", "description": "Y-axis label"},
                                        "data": {
                                            "type": "array",
                                            "description": "Chart data (first row = headers, rest = values)",
                                            "items": {"type": "array"}
                                        }
                                    },
                                    "required": ["chart_type", "data"]
                                },
                                "page_break": {"type": "boolean", "default": False}
                            }
                        }
                    },
                    "style": {
                        "type": "object",
                        "properties": {
                            "theme": {
                                "type": "string",
                                "enum": get_theme_manager().list(),
                                "default": "professional"
                            },
                            "font_family": {"type": "string"},
                            "font_size": {"type": "integer"},
                            "colors": {"type": "object"},
                            "margins": {"type": "object"},
                            "header": {
                                "type": "object",
                                "properties": {
                                    "left": {"type": "string"},
                                    "center": {"type": "string"},
                                    "right": {"type": "string"},
                                    "include_page_number": {"type": "boolean"}
                                }
                            },
                            "footer": {
                                "type": "object",
                                "properties": {
                                    "left": {"type": "string"},
                                    "center": {"type": "string"},
                                    "right": {"type": "string"},
                                    "include_page_number": {"type": "boolean"}
                                }
                            }
                        }
                    }
                },
                "required": ["format", "filename", "title", "sections"]
            }
        ),
        Tool(
            name="list_formats",
            description="List all supported document formats with their capabilities",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="convert_document",
            description="Convert a document from one format to another",
            inputSchema={
                "type": "object",
                "properties": {
                    "source_path": {
                        "type": "string",
                        "description": "Path to source document"
                    },
                    "target_format": {
                        "type": "string",
                        "enum": ["pdf", "odt", "docx"],
                        "description": "Target format (conversion via LibreOffice)"
                    },
                    "output_filename": {
                        "type": "string",
                        "description": "Optional output filename (without extension)"
                    }
                },
                "required": ["source_path", "target_format"]
            }
        ),
        Tool(
            name="get_plugin_info",
            description="Get detailed information about a plugin (useful for AI agents implementing new formats)",
            inputSchema={
                "type": "object",
                "properties": {
                    "format": {
                        "type": "string",
                        "description": "Format name"
                    }
                },
                "required": ["format"]
            }
        ),
        Tool(
            name="list_themes",
            description="List all available themes",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="apply_template",
            description="Generate a document using a saved template",
            inputSchema={
                "type": "object",
                "properties": {
                    "template_name": {
                        "type": "string",
                        "description": "Name of the template to use"
                    },
                    "filename": {
                        "type": "string",
                        "description": "Output filename (without extension)"
                    },
                    "data": {
                        "type": "object",
                        "description": "Data to fill in the template"
                    }
                },
                "required": ["template_name", "filename"]
            }
        ),
        Tool(
            name="preview_style",
            description="Generate a preview document with a specific style/theme",
            inputSchema={
                "type": "object",
                "properties": {
                    "format": {
                        "type": "string",
                        "enum": available_formats,
                        "description": "Document format"
                    },
                    "theme": {
                        "type": "string",
                        "enum": get_theme_manager().list(),
                        "description": "Theme to preview"
                    },
                    "output_filename": {
                        "type": "string",
                        "description": "Output filename (without extension)",
                        "default": "style_preview"
                    }
                },
                "required": ["format", "theme"]
            }
        ),
        Tool(
            name="list_generated_documents",
            description="List all generated documents",
            inputSchema={
                "type": "object",
                "properties": {
                    "format": {
                        "type": "string",
                        "description": "Filter by format",
                        "enum": list_plugins() + ["all"]
                    }
                }
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Execute document generation tools"""
    
    try:
        if name == "generate_document":
            format_name = arguments["format"]
            filename = sanitize_filename(arguments["filename"])
            output_path = OUTPUT_DIR / f"{filename}.{format_name}"
            
            # Parse content
            content = _parse_document_content(arguments)
            
            # Get plugin
            plugin = get_plugin(format_name)
            
            # Validate content
            validation = await plugin.validate_content(content)
            if not validation.is_valid:
                return [TextContent(
                    type="text",
                    text=f"❌ Validation errors:\n" + "\n".join(f"- {e}" for e in validation.errors)
                )]
            
            # Generate document
            style = content.styles
            result_path = await plugin.generate(content, output_path, style)
            
            file_size = get_file_size(result_path)
            
            return [TextContent(
                type="text",
                text=f"✅ Document generated: {result_path}\n\n"
                     f"Format: {format_name.upper()}\n"
                     f"Filename: {result_path.name}\n"
                     f"Size: {file_size:.2f} KB"
            )]
        
        elif name == "list_formats":
            formats_info = []
            for format_name in list_plugins():
                plugin = get_plugin(format_name)
                features = plugin.get_supported_features()
                formats_info.append(
                    f"**{format_name.upper()}** ({plugin.file_extension})\n"
                    f"  Features: {', '.join(features)}\n"
                    f"  MIME: {plugin.mime_type}"
                )
            
            return [TextContent(
                type="text",
                text="📋 Supported Formats:\n\n" + "\n\n".join(formats_info)
            )]
        
        elif name == "convert_document":
            source_path = Path(arguments["source_path"])
            target_format = arguments["target_format"]
            output_filename = arguments.get("output_filename")
            
            if not source_path.exists():
                return [TextContent(
                    type="text",
                    text=f"❌ Source file not found: {source_path}"
                )]
            
            result_path = convert_with_libreoffice(
                source_path,
                OUTPUT_DIR,
                target_format
            )
            
            if result_path:
                if output_filename:
                    new_path = OUTPUT_DIR / f"{output_filename}.{target_format}"
                    result_path.rename(new_path)
                    result_path = new_path
                
                file_size = get_file_size(result_path)
                return [TextContent(
                    type="text",
                    text=f"✅ Document converted: {result_path}\n\n"
                         f"Format: {target_format.upper()}\n"
                         f"Size: {file_size:.2f} KB"
                )]
            else:
                return [TextContent(
                    type="text",
                    text="❌ Conversion failed. Check logs for details."
                )]
        
        elif name == "get_plugin_info":
            format_name = arguments["format"]
            try:
                plugin = get_plugin(format_name)
                features = plugin.get_supported_features()
                
                # Get plugin class docstring
                plugin_class = plugin.__class__
                docstring = plugin_class.__doc__ or "No documentation available"
                
                info = f"📦 Plugin Information: {format_name.upper()}\n\n"
                info += f"**Format:** {format_name}\n"
                info += f"**Extension:** .{plugin.file_extension}\n"
                info += f"**MIME Type:** {plugin.mime_type}\n\n"
                info += f"**Features:**\n"
                for feature in features:
                    info += f"  - {feature}\n"
                info += f"\n**Description:**\n{docstring}\n\n"
                info += "**Implementation Guide:**\n"
                info += "To create a new plugin, inherit from DocumentPlugin and implement:\n"
                info += "  - format_name (property)\n"
                info += "  - file_extension (property)\n"
                info += "  - mime_type (property)\n"
                info += "  - generate() (async method)\n"
                info += "  - validate_content() (async method)\n"
                info += "  - get_supported_features() (method)\n"
                info += "\nSee plugins/base.py for the base class interface."
                
                return [TextContent(type="text", text=info)]
            except ValueError as e:
                return [TextContent(type="text", text=f"❌ {str(e)}")]
        
        elif name == "list_themes":
            themes = get_theme_manager().list()
            theme_info = []
            for theme_name in themes:
                theme = get_theme_manager().get(theme_name)
                if theme:
                    theme_info.append(
                        f"**{theme_name}**\n"
                        f"  Font: {theme.font_family} ({theme.font_size}pt)\n"
                        f"  Primary Color: {theme.colors.get('primary', 'N/A')}"
                    )
            
            return [TextContent(
                type="text",
                text="🎨 Available Themes:\n\n" + "\n\n".join(theme_info)
            )]
        
        elif name == "apply_template":
            template_name = arguments["template_name"]
            filename = sanitize_filename(arguments["filename"])
            template_data = arguments.get("data", {})
            
            # Load template
            template_path = TEMPLATES_DIR / f"{template_name}.json"
            if not template_path.exists():
                return [TextContent(
                    type="text",
                    text=f"❌ Template not found: {template_name}"
                )]
            
            try:
                with open(template_path, 'r', encoding='utf-8') as f:
                    template_config = json.load(f)
                
                # Merge template with provided data
                format_name = template_config.get("format", "docx")
                content_data = template_config.get("content", {})
                
                # Replace placeholders in content with data
                def replace_placeholders(obj, data):
                    if isinstance(obj, dict):
                        return {k: replace_placeholders(v, data) for k, v in obj.items()}
                    elif isinstance(obj, list):
                        return [replace_placeholders(item, data) for item in obj]
                    elif isinstance(obj, str):
                        for key, value in data.items():
                            obj = obj.replace(f"{{{{{key}}}}}", str(value))
                        return obj
                    return obj
                
                content_data = replace_placeholders(content_data, template_data)
                content_data["title"] = content_data.get("title", filename)
                
                # Generate document
                content = _parse_document_content(content_data)
                plugin = get_plugin(format_name)
                output_path = OUTPUT_DIR / f"{filename}.{format_name}"
                
                validation = await plugin.validate_content(content)
                if not validation.is_valid:
                    return [TextContent(
                        type="text",
                        text=f"❌ Validation errors:\n" + "\n".join(f"- {e}" for e in validation.errors)
                    )]
                
                result_path = await plugin.generate(content, output_path, content.styles)
                file_size = get_file_size(result_path)
                
                return [TextContent(
                    type="text",
                    text=f"✅ Document generated from template: {result_path}\n\n"
                         f"Template: {template_name}\n"
                         f"Format: {format_name.upper()}\n"
                         f"Size: {file_size:.2f} KB"
                )]
            except Exception as e:
                logger.error(f"Template application failed: {e}", exc_info=True)
                return [TextContent(
                    type="text",
                    text=f"❌ Error applying template: {str(e)}"
                )]
        
        elif name == "preview_style":
            format_name = arguments["format"]
            theme_name = arguments["theme"]
            output_filename = arguments.get("output_filename", "style_preview")
            filename = sanitize_filename(output_filename)
            output_path = OUTPUT_DIR / f"{filename}.{format_name}"
            
            # Create preview content
            preview_content = DocumentContent(
                title=f"Style Preview - {theme_name.title()} Theme",
                author="Document Generator",
                sections=[
                    Section(
                        title="Heading 1 Example",
                        level=1,
                        content="This is a sample heading at level 1."
                    ),
                    Section(
                        title="Heading 2 Example",
                        level=2,
                        content="This is a sample heading at level 2 with some content to demonstrate the theme styling."
                    ),
                    Section(
                        title="Table Example",
                        level=2,
                        table=Table(
                            headers=["Column 1", "Column 2", "Column 3"],
                            rows=[
                                ["Row 1, Col 1", "Row 1, Col 2", "Row 1, Col 3"],
                                ["Row 2, Col 1", "Row 2, Col 2", "Row 2, Col 3"],
                                ["Row 3, Col 1", "Row 3, Col 2", "Row 3, Col 3"]
                            ]
                        )
                    ),
                    Section(
                        title="Text Content",
                        level=2,
                        content=[
                            "This is the first paragraph demonstrating the theme's text styling.",
                            "This is the second paragraph showing how multiple paragraphs are rendered.",
                            "The theme includes optimized fonts, colors, and spacing for professional documents."
                        ]
                    )
                ],
                styles=StyleConfig(theme=theme_name)
            )
            
            # Generate preview
            plugin = get_plugin(format_name)
            result_path = await plugin.generate(preview_content, output_path, preview_content.styles)
            file_size = get_file_size(result_path)
            
            return [TextContent(
                type="text",
                text=f"✅ Style preview generated: {result_path}\n\n"
                     f"Theme: {theme_name}\n"
                     f"Format: {format_name.upper()}\n"
                     f"Size: {file_size:.2f} KB\n\n"
                     f"This preview document demonstrates the {theme_name} theme styling."
            )]
        
        elif name == "list_generated_documents":
            format_filter = arguments.get("format", "all")
            
            if format_filter == "all":
                patterns = [f"*.{ext}" for ext in list_plugins()]
            else:
                patterns = [f"*.{format_filter}"]
            
            files = []
            for pattern in patterns:
                files.extend(OUTPUT_DIR.glob(pattern))
            
            files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
            
            result = f"📁 Generated Documents ({len(files)}):\n\n"
            for f in files[:50]:  # Limit to 50 most recent
                size = get_file_size(f)
                mtime = datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
                result += f"- {f.name} ({size:.2f} KB) - {mtime}\n"
            
            if len(files) > 50:
                result += f"\n... and {len(files) - 50} more files"
            
            return [TextContent(type="text", text=result)]
        
        else:
            return [TextContent(
                type="text",
                text=f"❌ Unknown tool: {name}"
            )]
    
    except Exception as e:
        logger.error(f"Tool execution failed: {e}", exc_info=True)
        return [TextContent(
            type="text",
            text=f"❌ Error: {str(e)}"
        )]


# ============================================================================
# Main
# ============================================================================

async def main():
    """Run the MCP server"""
    from mcp.server.stdio import stdio_server
    
    async with stdio_server() as (read_stream, write_stream):
        logger.info("Document Generator MCP Server starting...")
        logger.info(f"Available formats: {', '.join(list_plugins())}")
        logger.info(f"Available themes: {', '.join(get_theme_manager().list())}")
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
