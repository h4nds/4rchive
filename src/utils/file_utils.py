"""
File Utilities - Helper Functions for File Operations

This module contains utility functions for common file operations:
- File size formatting
- Path validation
- File type detection
- Safe file operations

Why this module?
- Reusable functions across the application
- Centralized file operation logic
- Consistent behavior for common tasks
- Error handling for file operations
"""

import os
import shutil
from pathlib import Path
from typing import Union, Optional, List
import mimetypes

def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string (e.g., "1.5 MB")
        
    Examples:
        >>> format_file_size(1024)
        '1.0 KB'
        >>> format_file_size(1500000)
        '1.4 MB'
        
    Why this function?
    - Converts bytes to human-readable format
    - Makes file sizes easier to understand
    - Used throughout the application for consistency
    """
    if size_bytes == 0:
        return "0 B"
    
    # Define size units and their byte values
    units = [
        ('B', 1),
        ('KB', 1024),
        ('MB', 1024**2),
        ('GB', 1024**3),
        ('TB', 1024**4)
    ]
    
    # Find the appropriate unit
    for unit, divisor in reversed(units):
        if size_bytes >= divisor:
            size = size_bytes / divisor
            # Format with 1 decimal place, but show as integer if whole number
            if size.is_integer():
                return f"{int(size)} {unit}"
            else:
                return f"{size:.1f} {unit}"
    
    return f"{size_bytes} B"

def is_safe_path(path: Union[str, Path], base_path: Union[str, Path] = None) -> bool:
    """
    Check if a path is safe to use (prevents directory traversal attacks)
    
    Args:
        path: Path to check
        base_path: Base directory to restrict paths to (optional)
        
    Returns:
        True if path is safe, False otherwise
        
    Examples:
        >>> is_safe_path("document.txt")
        True
        >>> is_safe_path("../../../etc/passwd")
        False
        
    Why this function?
    - Prevents security vulnerabilities
    - Ensures users can't access files outside intended directories
    - Important for archive extraction safety
    """
    try:
        # Convert to Path object
        path = Path(path).resolve()
        
        # If base path is specified, check if path is within it
        if base_path:
            base_path = Path(base_path).resolve()
            return path.is_relative_to(base_path)
        
        # Check for suspicious patterns
        path_str = str(path)
        
        # Check for directory traversal attempts
        suspicious_patterns = [
            '..',
            '~',
            '/etc/',
            '/var/',
            '/root/',
            '/home/',
            'C:\\Windows\\',
            'C:\\System32\\'
        ]
        
        for pattern in suspicious_patterns:
            if pattern in path_str:
                return False
        
        return True
        
    except Exception:
        return False

def get_file_extension(file_path: Union[str, Path]) -> str:
    """
    Get the file extension from a file path
    
    Args:
        file_path: Path to the file
        
    Returns:
        File extension (including the dot)
        
    Examples:
        >>> get_file_extension("document.zip")
        '.zip'
        >>> get_file_extension("archive.tar.gz")
        '.gz'
        
    Why this function?
    - Extracts file extensions for format detection
    - Handles multi-part extensions like .tar.gz
    - Used for archive format identification
    """
    file_path = Path(file_path)
    name = file_path.name.lower()
    
    # Handle multi-part extensions
    if name.endswith('.tar.gz'):
        return '.tar.gz'
    elif name.endswith('.tar.bz2'):
        return '.tar.bz2'
    else:
        return file_path.suffix.lower()

def create_safe_directory(path: Union[str, Path], exist_ok: bool = True) -> Path:
    """
    Create a directory safely
    
    Args:
        path: Directory path to create
        exist_ok: Whether to allow existing directories
        
    Returns:
        Path object of created directory
        
    Raises:
        OSError: If directory creation fails
        
    Why this function?
    - Safely creates directories for extraction
    - Handles permissions and existing directories
    - Provides consistent behavior across the application
    """
    path = Path(path)
    
    # Check if path is safe
    if not is_safe_path(path):
        raise ValueError(f"Unsafe path: {path}")
    
    # Create directory
    path.mkdir(parents=True, exist_ok=exist_ok)
    return path

def get_unique_filename(base_path: Union[str, Path]) -> Path:
    """
    Get a unique filename by adding a number if the file exists
    
    Args:
        base_path: Base file path
        
    Returns:
        Unique file path
        
    Examples:
        >>> get_unique_filename("document.txt")
        Path('document.txt')
        >>> get_unique_filename("document.txt")  # if document.txt exists
        Path('document_1.txt')
        
    Why this function?
    - Prevents overwriting existing files
    - Useful for extraction when target files exist
    - Provides user-friendly file naming
    """
    base_path = Path(base_path)
    
    if not base_path.exists():
        return base_path
    
    # Split path into directory, name, and extension
    directory = base_path.parent
    name = base_path.stem
    extension = base_path.suffix
    
    # Find a unique name
    counter = 1
    while True:
        new_name = f"{name}_{counter}{extension}"
        new_path = directory / new_name
        
        if not new_path.exists():
            return new_path
        
        counter += 1

def get_directory_size(directory: Union[str, Path]) -> int:
    """
    Calculate the total size of a directory
    
    Args:
        directory: Directory path
        
    Returns:
        Total size in bytes
        
    Why this function?
    - Shows extraction size before extracting
    - Helps users understand space requirements
    - Useful for progress estimation
    """
    directory = Path(directory)
    total_size = 0
    
    try:
        for file_path in directory.rglob('*'):
            if file_path.is_file():
                total_size += file_path.stat().st_size
    except (OSError, PermissionError):
        # Handle permission errors gracefully
        pass
    
    return total_size

def copy_file_safely(source: Union[str, Path], destination: Union[str, Path]) -> bool:
    """
    Copy a file safely with error handling
    
    Args:
        source: Source file path
        destination: Destination file path
        
    Returns:
        True if successful, False otherwise
        
    Why this function?
    - Safe file copying with error handling
    - Used for archive extraction
    - Provides consistent error handling
    """
    try:
        source = Path(source)
        destination = Path(destination)
        
        # Check if source exists
        if not source.exists():
            return False
        
        # Create destination directory if needed
        destination.parent.mkdir(parents=True, exist_ok=True)
        
        # Copy the file
        shutil.copy2(source, destination)
        return True
        
    except Exception:
        return False

def get_file_type(file_path: Union[str, Path]) -> str:
    """
    Get the MIME type of a file
    
    Args:
        file_path: Path to the file
        
    Returns:
        MIME type string
        
    Examples:
        >>> get_file_type("document.txt")
        'text/plain'
        >>> get_file_type("image.jpg")
        'image/jpeg'
        
    Why this function?
    - Identifies file types for display
    - Helps users understand file contents
    - Used in archive content listing
    """
    file_path = Path(file_path)
    
    # Try to get MIME type
    mime_type, _ = mimetypes.guess_type(str(file_path))
    
    if mime_type:
        return mime_type
    
    # Fallback based on extension
    extension = file_path.suffix.lower()
    
    # Common file type mappings
    type_mappings = {
        '.txt': 'text/plain',
        '.py': 'text/x-python',
        '.js': 'text/javascript',
        '.html': 'text/html',
        '.css': 'text/css',
        '.json': 'application/json',
        '.xml': 'application/xml',
        '.pdf': 'application/pdf',
        '.zip': 'application/zip',
        '.rar': 'application/x-rar-compressed',
        '.7z': 'application/x-7z-compressed',
        '.tar': 'application/x-tar',
        '.gz': 'application/gzip',
        '.bz2': 'application/x-bzip2'
    }
    
    return type_mappings.get(extension, 'application/octet-stream')

def is_archive_file(file_path: Union[str, Path]) -> bool:
    """
    Check if a file is an archive based on its extension
    
    Args:
        file_path: Path to the file
        
    Returns:
        True if file is an archive, False otherwise
        
    Examples:
        >>> is_archive_file("document.zip")
        True
        >>> is_archive_file("document.txt")
        False
        
    Why this function?
    - Quick check for archive files
    - Used for file filtering
    - Helps identify supported formats
    """
    archive_extensions = {
        '.zip', '.rar', '.7z', '.tar', '.tar.gz', '.tar.bz2',
        '.tgz', '.tbz2', '.gz', '.bz2', '.xz'
    }
    
    extension = get_file_extension(file_path)
    return extension in archive_extensions

def get_readable_file_count(directory: Union[str, Path]) -> int:
    """
    Count readable files in a directory
    
    Args:
        directory: Directory path
        
    Returns:
        Number of readable files
        
    Why this function?
    - Counts files that can be accessed
    - Handles permission errors gracefully
    - Used for progress estimation
    """
    directory = Path(directory)
    count = 0
    
    try:
        for file_path in directory.rglob('*'):
            if file_path.is_file():
                try:
                    # Try to access the file
                    file_path.stat()
                    count += 1
                except (OSError, PermissionError):
                    # Skip files we can't access
                    continue
    except (OSError, PermissionError):
        # Handle permission errors for directory access
        pass
    
    return count
