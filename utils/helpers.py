"""
Helper utility functions.
"""

import os
from pathlib import Path
from typing import Optional


def ensure_output_dir(directory: Path) -> Path:
    """
    Ensure output directory exists, create if necessary.
    
    Args:
        directory: Path to directory
        
    Returns:
        Path to directory
    """
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to remove invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove invalid characters for filenames
    invalid_chars = '<>:"/\\|?*'
    sanitized = filename
    for char in invalid_chars:
        sanitized = sanitized.replace(char, '_')
    
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip(' .')
    
    # Limit length
    if len(sanitized) > 200:
        sanitized = sanitized[:200]
    
    return sanitized or 'document'


def get_file_size(file_path: Path) -> float:
    """
    Get file size in KB.
    
    Args:
        file_path: Path to file
        
    Returns:
        File size in KB
    """
    if not file_path.exists():
        return 0.0
    
    return file_path.stat().st_size / 1024.0


def get_venv_path() -> Optional[Path]:
    """
    Get the path to the shared virtual environment from .env file.
    
    Returns:
        Path to venv or None if not configured
    """
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
        venv_path = os.getenv('VENV_PATH', '/venv')
        return Path(venv_path)
    return Path('/venv')  # Default fallback

