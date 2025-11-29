"""
Document format conversion utilities.
"""

import subprocess
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def convert_with_libreoffice(
    source_path: Path,
    output_dir: Path,
    output_format: str,
    timeout: int = 30
) -> Optional[Path]:
    """
    Convert document using LibreOffice headless.
    
    Args:
        source_path: Path to source document
        output_dir: Directory for output
        output_format: Target format (pdf, odt, docx, etc.)
        timeout: Conversion timeout in seconds
        
    Returns:
        Path to converted file or None if conversion failed
    """
    if not source_path.exists():
        logger.error(f"Source file not found: {source_path}")
        return None
    
    try:
        subprocess.run([
            "libreoffice",
            "--headless",
            "--convert-to", output_format,
            "--outdir", str(output_dir),
            str(source_path)
        ], check=True, capture_output=True, timeout=timeout)
        
        # LibreOffice creates file with same name but different extension
        output_path = output_dir / f"{source_path.stem}.{output_format}"
        
        if output_path.exists():
            logger.info(f"Converted {source_path} to {output_path}")
            return output_path
        else:
            logger.error(f"Conversion completed but output file not found: {output_path}")
            return None
            
    except subprocess.CalledProcessError as e:
        logger.error(f"LibreOffice conversion failed: {e.stderr.decode() if e.stderr else str(e)}")
        return None
    except subprocess.TimeoutExpired:
        logger.error(f"LibreOffice conversion timed out after {timeout}s")
        return None
    except FileNotFoundError:
        logger.error("LibreOffice not found. Please install LibreOffice.")
        return None

