"""Utility functions for file operations and metadata extraction."""

import os
import mimetypes
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import platform


def get_file_metadata(file_path: Path) -> Dict[str, any]:
    """
    Extract comprehensive file metadata.

    Args:
        file_path: Path to the file

    Returns:
        Dictionary containing file metadata
    """
    stat_info = file_path.stat()

    metadata = {
        'file_name': file_path.name,
        'relative_path': None,  # Will be set by caller
        'absolute_path': str(file_path.absolute()),
        'file_size': stat_info.st_size,
        'file_size_human': format_bytes(stat_info.st_size),
        'created_time': datetime.fromtimestamp(stat_info.st_ctime).isoformat(),
        'modified_time': datetime.fromtimestamp(stat_info.st_mtime).isoformat(),
        'accessed_time': datetime.fromtimestamp(stat_info.st_atime).isoformat(),
        'mime_type': mimetypes.guess_type(str(file_path))[0] or 'unknown',
    }

    # Windows-specific attributes (if available)
    if platform.system() == 'Windows':
        try:
            import win32file
            import win32con

            # Get file attributes
            attrs = win32file.GetFileAttributes(str(file_path))
            metadata['hidden'] = bool(attrs & win32con.FILE_ATTRIBUTE_HIDDEN)
            metadata['system'] = bool(attrs & win32con.FILE_ATTRIBUTE_SYSTEM)
            metadata['archive'] = bool(attrs & win32con.FILE_ATTRIBUTE_ARCHIVE)
            metadata['readonly'] = bool(attrs & win32con.FILE_ATTRIBUTE_READONLY)
        except (ImportError, Exception):
            # pywin32 not available or error reading attributes
            pass

    # Unix-specific attributes
    else:
        metadata['permissions'] = oct(stat_info.st_mode)[-3:]
        metadata['owner_uid'] = stat_info.st_uid
        metadata['group_gid'] = stat_info.st_gid

    return metadata


def format_bytes(bytes_size: int) -> str:
    """
    Format bytes to human-readable string.

    Args:
        bytes_size: Size in bytes

    Returns:
        Human-readable size string
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} PB"


def is_text_file(file_path: Path) -> bool:
    """
    Check if a file is likely a text file.

    Args:
        file_path: Path to the file

    Returns:
        True if file is likely text, False otherwise
    """
    # Check by extension first
    text_extensions = {
        '.txt', '.md', '.markdown', '.rst', '.log',
        '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.c', '.cpp', '.h', '.hpp',
        '.cs', '.go', '.rs', '.rb', '.php', '.swift', '.kt', '.scala',
        '.html', '.htm', '.xml', '.css', '.scss', '.sass', '.less',
        '.json', '.jsonl', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.conf',
        '.sh', '.bash', '.zsh', '.fish', '.ps1', '.bat', '.cmd',
        '.sql', '.graphql', '.proto',
        '.vue', '.svelte', '.astro',
        '.r', '.m', '.jl', '.lua', '.pl', '.ex', '.exs',
    }

    if file_path.suffix.lower() in text_extensions:
        return True

    # Check if file has no extension but might be a script
    if not file_path.suffix and file_path.name in {'Makefile', 'Dockerfile', 'Jenkinsfile', 'Vagrantfile'}:
        return True

    # Try to read first few bytes to check if it's text
    try:
        with open(file_path, 'rb') as f:
            chunk = f.read(512)
            if b'\x00' in chunk:  # Binary file indicator
                return False
            # Try to decode as UTF-8
            chunk.decode('utf-8')
            return True
    except (UnicodeDecodeError, PermissionError, OSError):
        return False


def discover_files(
    root_path: Path,
    include_extensions: Optional[List[str]] = None,
    exclude_patterns: Optional[List[str]] = None
) -> List[Tuple[Path, Dict[str, any]]]:
    """
    Discover all processable files in a directory tree.

    Args:
        root_path: Root directory to search
        include_extensions: List of extensions to include (None = all text files)
        exclude_patterns: List of patterns to exclude (e.g., 'node_modules', '.git')

    Returns:
        List of tuples (file_path, metadata) sorted by folder and modified time descending
    """
    if not root_path.exists():
        raise ValueError(f"Path does not exist: {root_path}")

    if not root_path.is_dir():
        raise ValueError(f"Path is not a directory: {root_path}")

    exclude_patterns = exclude_patterns or [
        '.git', '.svn', '.hg',
        'node_modules', '__pycache__', '.pytest_cache',
        'venv', 'env', '.venv',
        'dist', 'build', '.eggs',
    ]

    files_with_metadata = []

    for file_path in root_path.rglob('*'):
        # Skip directories
        if file_path.is_dir():
            continue

        # Check exclusion patterns
        if any(pattern in file_path.parts for pattern in exclude_patterns):
            continue

        # Check if it's a text file
        if include_extensions:
            if file_path.suffix.lower() not in include_extensions:
                continue
        elif not is_text_file(file_path):
            continue

        # Get metadata
        try:
            metadata = get_file_metadata(file_path)
            metadata['relative_path'] = str(file_path.relative_to(root_path))
            files_with_metadata.append((file_path, metadata))
        except (PermissionError, OSError) as e:
            print(f"Warning: Could not process {file_path}: {e}")
            continue

    # Sort by folder (relative path) and then by modified time descending
    files_with_metadata.sort(
        key=lambda x: (
            str(Path(x[1]['relative_path']).parent),
            -datetime.fromisoformat(x[1]['modified_time']).timestamp()
        )
    )

    return files_with_metadata


def read_file_content(file_path: Path, encoding: str = 'utf-8') -> str:
    """
    Read file content with fallback encodings.

    Args:
        file_path: Path to the file
        encoding: Primary encoding to try

    Returns:
        File content as string
    """
    encodings = [encoding, 'utf-8', 'latin-1', 'cp1252']

    for enc in encodings:
        try:
            with open(file_path, 'r', encoding=enc) as f:
                return f.read()
        except (UnicodeDecodeError, LookupError):
            continue

    # Last resort: read as binary and decode with errors='replace'
    with open(file_path, 'rb') as f:
        return f.read().decode('utf-8', errors='replace')
