"""Smart text chunker that respects file boundaries."""

import tiktoken
from typing import List, Tuple, Optional
from .file_processor import FILE_BOUNDARY_MARKER, FILE_SECTION_START, FILE_SECTION_END


class SmartChunker:
    """
    Text chunker that respects file boundaries and token limits.
    """

    def __init__(
        self,
        max_tokens: int = 8191,
        model: str = "text-embedding-3-large",
        overlap_tokens: int = 0
    ):
        """
        Initialize the chunker.

        Args:
            max_tokens: Maximum tokens per chunk
            model: Model name for tokenizer
            overlap_tokens: Number of tokens to overlap between chunks (for context)
        """
        self.max_tokens = max_tokens
        self.model = model
        self.overlap_tokens = overlap_tokens

        try:
            self.encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            # Fallback to cl100k_base encoding (used by gpt-3.5-turbo and gpt-4)
            self.encoding = tiktoken.get_encoding("cl100k_base")

    def count_tokens(self, text: str) -> int:
        """
        Count tokens in text.

        Args:
            text: Input text

        Returns:
            Token count
        """
        return len(self.encoding.encode(text))

    def chunk_document(
        self,
        content: str,
        file_boundaries: List[Tuple[int, int, str]]
    ) -> List[Dict[str, any]]:
        """
        Chunk document while respecting file boundaries.

        Args:
            content: Combined markdown content
            file_boundaries: List of (start_pos, end_pos, file_path) tuples

        Returns:
            List of chunk dictionaries with metadata
        """
        chunks = []
        current_chunk = []
        current_tokens = 0
        chunk_start_pos = 0
        files_in_chunk = []

        lines = content.split('\n')
        position = 0
        current_file_idx = 0
        in_file_section = False
        current_file = None

        for line_idx, line in enumerate(lines):
            line_with_newline = line + '\n'
            line_tokens = self.count_tokens(line_with_newline)

            # Check if we're at a file boundary
            is_file_start = FILE_SECTION_START in line
            is_file_end = FILE_SECTION_END in line

            if is_file_start:
                in_file_section = True
                # Extract file path
                parts = line.split(':')
                if len(parts) >= 3:
                    current_file = ':'.join(parts[2:]).strip()

            # Check if adding this line would exceed max tokens
            would_exceed = (current_tokens + line_tokens) > self.max_tokens

            # If we would exceed AND we have content AND we're at a file boundary, finalize chunk
            if would_exceed and current_chunk:
                # If we're at a file end marker, include it in current chunk
                if is_file_end:
                    current_chunk.append(line_with_newline)
                    current_tokens += line_tokens

                # Finalize current chunk
                chunk_content = ''.join(current_chunk)
                chunks.append({
                    'chunk_id': len(chunks) + 1,
                    'content': chunk_content,
                    'tokens': current_tokens,
                    'start_position': chunk_start_pos,
                    'end_position': position,
                    'files': files_in_chunk.copy(),
                    'start_line': chunk_start_pos,
                    'end_line': line_idx if not is_file_end else line_idx + 1
                })

                # Start new chunk
                current_chunk = []
                current_tokens = 0
                files_in_chunk = []
                chunk_start_pos = position if not is_file_end else position + len(line_with_newline)

                # Don't add the file_end line to the new chunk
                if is_file_end:
                    in_file_section = False
                    current_file = None
                    position += len(line_with_newline)
                    continue

            # Add line to current chunk
            current_chunk.append(line_with_newline)
            current_tokens += line_tokens

            # Track which files are in this chunk
            if current_file and current_file not in files_in_chunk:
                files_in_chunk.append(current_file)

            if is_file_end:
                in_file_section = False
                current_file = None

            position += len(line_with_newline)

        # Add final chunk if there's remaining content
        if current_chunk:
            chunk_content = ''.join(current_chunk)
            chunks.append({
                'chunk_id': len(chunks) + 1,
                'content': chunk_content,
                'tokens': current_tokens,
                'start_position': chunk_start_pos,
                'end_position': position,
                'files': files_in_chunk.copy(),
                'start_line': chunk_start_pos,
                'end_line': len(lines)
            })

        return chunks

    def chunk_simple(self, content: str) -> List[Dict[str, any]]:
        """
        Simple chunking without file boundary awareness (fallback).

        Args:
            content: Text content to chunk

        Returns:
            List of chunk dictionaries
        """
        chunks = []
        lines = content.split('\n')
        current_chunk = []
        current_tokens = 0
        chunk_start_line = 0

        for line_idx, line in enumerate(lines):
            line_with_newline = line + '\n'
            line_tokens = self.count_tokens(line_with_newline)

            # If single line exceeds max tokens, split it further
            if line_tokens > self.max_tokens:
                # Finalize current chunk first
                if current_chunk:
                    chunks.append({
                        'chunk_id': len(chunks) + 1,
                        'content': ''.join(current_chunk),
                        'tokens': current_tokens,
                        'start_line': chunk_start_line,
                        'end_line': line_idx
                    })
                    current_chunk = []
                    current_tokens = 0

                # Split the long line by tokens
                words = line.split()
                sub_chunk = []
                sub_tokens = 0

                for word in words:
                    word_tokens = self.count_tokens(word + ' ')
                    if sub_tokens + word_tokens > self.max_tokens and sub_chunk:
                        chunks.append({
                            'chunk_id': len(chunks) + 1,
                            'content': ' '.join(sub_chunk) + '\n',
                            'tokens': sub_tokens,
                            'start_line': line_idx,
                            'end_line': line_idx
                        })
                        sub_chunk = []
                        sub_tokens = 0

                    sub_chunk.append(word)
                    sub_tokens += word_tokens

                if sub_chunk:
                    chunks.append({
                        'chunk_id': len(chunks) + 1,
                        'content': ' '.join(sub_chunk) + '\n',
                        'tokens': sub_tokens,
                        'start_line': line_idx,
                        'end_line': line_idx
                    })

                chunk_start_line = line_idx + 1
                continue

            # Check if adding line would exceed limit
            if current_tokens + line_tokens > self.max_tokens and current_chunk:
                chunks.append({
                    'chunk_id': len(chunks) + 1,
                    'content': ''.join(current_chunk),
                    'tokens': current_tokens,
                    'start_line': chunk_start_line,
                    'end_line': line_idx
                })
                current_chunk = []
                current_tokens = 0
                chunk_start_line = line_idx

            current_chunk.append(line_with_newline)
            current_tokens += line_tokens

        # Add final chunk
        if current_chunk:
            chunks.append({
                'chunk_id': len(chunks) + 1,
                'content': ''.join(current_chunk),
                'tokens': current_tokens,
                'start_line': chunk_start_line,
                'end_line': len(lines)
            })

        return chunks

    def get_chunk_statistics(self, chunks: List[Dict[str, any]]) -> Dict[str, any]:
        """
        Calculate statistics for a list of chunks.

        Args:
            chunks: List of chunk dictionaries

        Returns:
            Statistics dictionary
        """
        if not chunks:
            return {
                'total_chunks': 0,
                'total_tokens': 0,
                'avg_tokens_per_chunk': 0,
                'min_tokens': 0,
                'max_tokens': 0
            }

        token_counts = [chunk['tokens'] for chunk in chunks]

        return {
            'total_chunks': len(chunks),
            'total_tokens': sum(token_counts),
            'avg_tokens_per_chunk': sum(token_counts) / len(chunks),
            'min_tokens': min(token_counts),
            'max_tokens': max(token_counts),
            'chunks_near_limit': sum(1 for t in token_counts if t > self.max_tokens * 0.9)
        }
