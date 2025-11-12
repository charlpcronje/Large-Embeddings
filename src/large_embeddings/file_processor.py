"""File processor for combining multiple files into a single markdown document."""

import json
from pathlib import Path
from typing import List, Tuple, Dict, Optional
from .utils import discover_files, read_file_content, get_file_metadata


FILE_BOUNDARY_MARKER = "=" * 80
FILE_SECTION_START = "FILE_START"
FILE_SECTION_END = "FILE_END"


class FileProcessor:
    """Process and combine files into a single markdown document."""

    def __init__(
        self,
        root_path: Path,
        include_extensions: Optional[List[str]] = None,
        exclude_patterns: Optional[List[str]] = None
    ):
        """
        Initialize file processor.

        Args:
            root_path: Root directory to process
            include_extensions: List of file extensions to include
            exclude_patterns: List of patterns to exclude
        """
        self.root_path = Path(root_path)
        self.include_extensions = include_extensions
        self.exclude_patterns = exclude_patterns
        self.files_with_metadata: List[Tuple[Path, Dict]] = []

    def discover(self) -> int:
        """
        Discover all files to process.

        Returns:
            Number of files discovered
        """
        self.files_with_metadata = discover_files(
            self.root_path,
            self.include_extensions,
            self.exclude_patterns
        )
        return len(self.files_with_metadata)

    def build_markdown_document(self, output_path: Optional[Path] = None) -> str:
        """
        Build a single markdown document from all discovered files.

        Args:
            output_path: Optional path to save the markdown document

        Returns:
            Combined markdown content
        """
        if not self.files_with_metadata:
            raise ValueError("No files discovered. Call discover() first.")

        sections = []

        # Add document header
        sections.append(f"# Combined Document - {self.root_path.name}\n")
        sections.append(f"**Root Path:** `{self.root_path.absolute()}`\n")
        sections.append(f"**Total Files:** {len(self.files_with_metadata)}\n")
        sections.append(f"**Generated:** {self._get_timestamp()}\n")
        sections.append("\n" + "=" * 80 + "\n\n")

        # Process each file
        for idx, (file_path, metadata) in enumerate(self.files_with_metadata, 1):
            section = self._build_file_section(file_path, metadata, idx)
            sections.append(section)

        combined_content = "".join(sections)

        # Save to file if output path provided
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(combined_content)

        return combined_content

    def _build_file_section(
        self,
        file_path: Path,
        metadata: Dict,
        file_index: int
    ) -> str:
        """
        Build a markdown section for a single file.

        Args:
            file_path: Path to the file
            metadata: File metadata
            file_index: Index of the file in the collection

        Returns:
            Markdown section content
        """
        sections = []

        # File boundary marker with unique identifier
        sections.append(f"{FILE_BOUNDARY_MARKER}\n")
        sections.append(f"{FILE_SECTION_START}:{file_index}:{metadata['relative_path']}\n")
        sections.append(f"{FILE_BOUNDARY_MARKER}\n\n")

        # File heading
        sections.append(f"## File {file_index}: {metadata['file_name']}\n\n")
        sections.append(f"**Path:** `{metadata['relative_path']}`\n\n")

        # Metadata table
        sections.append("### Metadata\n\n")
        sections.append("| Property | Value |\n")
        sections.append("|----------|-------|\n")
        sections.append(f"| File Size | {metadata['file_size_human']} ({metadata['file_size']:,} bytes) |\n")
        sections.append(f"| Created | {metadata['created_time']} |\n")
        sections.append(f"| Modified | {metadata['modified_time']} |\n")
        sections.append(f"| Accessed | {metadata['accessed_time']} |\n")
        sections.append(f"| MIME Type | {metadata['mime_type']} |\n")

        # Add platform-specific metadata
        if 'permissions' in metadata:
            sections.append(f"| Permissions | {metadata['permissions']} |\n")
        if 'hidden' in metadata:
            sections.append(f"| Hidden | {metadata['hidden']} |\n")
        if 'readonly' in metadata:
            sections.append(f"| Read Only | {metadata['readonly']} |\n")
        if 'archive' in metadata:
            sections.append(f"| Archive | {metadata['archive']} |\n")

        sections.append("\n")

        # File content
        sections.append("### Content\n\n")

        try:
            content = read_file_content(file_path)

            # Detect language for syntax highlighting
            language = self._detect_language(file_path)

            sections.append(f"```{language}\n")
            sections.append(content)
            if not content.endswith('\n'):
                sections.append('\n')
            sections.append("```\n\n")

        except Exception as e:
            sections.append(f"*Error reading file: {e}*\n\n")

        # End marker
        sections.append(f"{FILE_BOUNDARY_MARKER}\n")
        sections.append(f"{FILE_SECTION_END}:{file_index}:{metadata['relative_path']}\n")
        sections.append(f"{FILE_BOUNDARY_MARKER}\n\n")

        return "".join(sections)

    def _detect_language(self, file_path: Path) -> str:
        """
        Detect programming language from file extension.

        Args:
            file_path: Path to the file

        Returns:
            Language identifier for syntax highlighting
        """
        extension_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.jsx': 'jsx',
            '.tsx': 'tsx',
            '.java': 'java',
            '.c': 'c',
            '.cpp': 'cpp',
            '.h': 'c',
            '.hpp': 'cpp',
            '.cs': 'csharp',
            '.go': 'go',
            '.rs': 'rust',
            '.rb': 'ruby',
            '.php': 'php',
            '.swift': 'swift',
            '.kt': 'kotlin',
            '.scala': 'scala',
            '.html': 'html',
            '.htm': 'html',
            '.xml': 'xml',
            '.css': 'css',
            '.scss': 'scss',
            '.sass': 'sass',
            '.json': 'json',
            '.jsonl': 'json',
            '.yaml': 'yaml',
            '.yml': 'yaml',
            '.toml': 'toml',
            '.ini': 'ini',
            '.sql': 'sql',
            '.sh': 'bash',
            '.bash': 'bash',
            '.zsh': 'zsh',
            '.ps1': 'powershell',
            '.bat': 'batch',
            '.md': 'markdown',
            '.markdown': 'markdown',
            '.rst': 'rst',
        }

        return extension_map.get(file_path.suffix.lower(), '')

    def _get_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        from datetime import datetime
        return datetime.now().isoformat()

    def get_file_boundaries(self, content: str) -> List[Tuple[int, int, str]]:
        """
        Extract file boundary positions from combined markdown document.

        Args:
            content: Combined markdown content

        Returns:
            List of tuples (start_pos, end_pos, file_path)
        """
        boundaries = []
        lines = content.split('\n')
        current_start = None
        current_path = None
        position = 0

        for line in lines:
            if FILE_SECTION_START in line:
                current_start = position
                # Extract file path from marker
                parts = line.split(':')
                if len(parts) >= 3:
                    current_path = ':'.join(parts[2:]).strip()

            elif FILE_SECTION_END in line and current_start is not None:
                # End position is after this line
                end_position = position + len(line) + 1
                boundaries.append((current_start, end_position, current_path))
                current_start = None
                current_path = None

            position += len(line) + 1  # +1 for newline

        return boundaries
