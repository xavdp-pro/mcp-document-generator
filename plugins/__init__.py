"""
Document Generator Plugins
Automatic plugin discovery and registration system.
"""

import importlib
import pkgutil
from pathlib import Path
from typing import Dict, Type, List
import logging

from .base import DocumentPlugin

logger = logging.getLogger(__name__)

# Registry of all available plugins
_plugins: Dict[str, Type[DocumentPlugin]] = {}


def discover_plugins() -> Dict[str, Type[DocumentPlugin]]:
    """
    Automatically discover and register all plugins in this package.
    
    Returns:
        Dictionary mapping format names to plugin classes
    """
    if _plugins:
        return _plugins
    
    # Get the directory containing this __init__.py
    plugins_dir = Path(__file__).parent
    
    # Import all modules in this package
    for importer, modname, ispkg in pkgutil.iter_modules([str(plugins_dir)]):
        if modname.startswith('_') or modname == 'base':
            continue
        
        try:
            module = importlib.import_module(f'.{modname}', __name__)
            
            # Look for classes that inherit from DocumentPlugin
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (isinstance(attr, type) and 
                    issubclass(attr, DocumentPlugin) and 
                    attr != DocumentPlugin):
                    plugin_instance = attr()
                    format_name = plugin_instance.format_name
                    _plugins[format_name] = attr
                    logger.info(f"Registered plugin: {format_name} ({modname})")
        except Exception as e:
            logger.warning(f"Failed to load plugin {modname}: {e}")
    
    return _plugins


def get_plugin(format_name: str) -> DocumentPlugin:
    """
    Get a plugin instance by format name.
    
    Args:
        format_name: Format identifier (e.g., 'docx', 'xlsx')
        
    Returns:
        Plugin instance
        
    Raises:
        ValueError: If format is not supported
    """
    plugins = discover_plugins()
    if format_name not in plugins:
        raise ValueError(f"Unsupported format: {format_name}. Available: {list(plugins.keys())}")
    
    return plugins[format_name]()


def list_plugins() -> List[str]:
    """
    List all available plugin format names.
    
    Returns:
        List of format names
    """
    return list(discover_plugins().keys())


# Auto-discover on import
discover_plugins()

