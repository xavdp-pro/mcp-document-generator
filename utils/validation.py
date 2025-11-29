"""
Validation utilities for document content.
"""

import os
from pathlib import Path
from typing import List
from plugins.base import DocumentContent, ValidationResult


def validate_document_content(content: DocumentContent) -> ValidationResult:
    """
    Basic validation of document content.
    
    Args:
        content: Document content to validate
        
    Returns:
        ValidationResult
    """
    errors = []
    warnings = []
    
    if not content.title or not content.title.strip():
        errors.append("Document title is required")
    
    if content.sections:
        for i, section in enumerate(content.sections):
            if section.level < 1 or section.level > 6:
                errors.append(f"Section {i+1}: level must be between 1 and 6")
            
            if section.table:
                if section.table.headers and section.table.rows:
                    # Check that all rows have same length as headers
                    header_count = len(section.table.headers)
                    for j, row in enumerate(section.table.rows):
                        if len(row) != header_count:
                            warnings.append(
                                f"Section {i+1}, table row {j+1}: "
                                f"length mismatch with headers ({len(row)} vs {header_count})"
                            )
            
            if section.image:
                image_path = Path(section.image.path)
                if not image_path.exists():
                    errors.append(f"Section {i+1}: image not found at {section.image.path}")
    
    return ValidationResult(
        is_valid=len(errors) == 0,
        errors=errors,
        warnings=warnings
    )


def validate_file_path(file_path: Path, must_exist: bool = False) -> ValidationResult:
    """
    Validate file path.
    
    Args:
        file_path: Path to validate
        must_exist: Whether file must exist
        
    Returns:
        ValidationResult
    """
    errors = []
    
    if must_exist and not file_path.exists():
        errors.append(f"File does not exist: {file_path}")
    
    # Check if parent directory is writable (if file doesn't exist)
    if not file_path.exists():
        parent = file_path.parent
        if not parent.exists():
            try:
                parent.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                errors.append(f"Cannot create directory {parent}: {e}")
        elif not os.access(parent, os.W_OK):
            errors.append(f"Directory is not writable: {parent}")
    
    return ValidationResult(is_valid=len(errors) == 0, errors=errors)

