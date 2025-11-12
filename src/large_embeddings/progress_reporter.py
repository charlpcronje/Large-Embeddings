"""Progress reporting utilities."""

import time
from typing import Dict, Optional
from tqdm import tqdm


class ProgressReporter:
    """Report progress for embedding generation."""

    def __init__(self, total_chunks: int, total_tokens: int):
        """
        Initialize progress reporter.

        Args:
            total_chunks: Total number of chunks to process
            total_tokens: Total number of tokens
        """
        self.total_chunks = total_chunks
        self.total_tokens = total_tokens
        self.processed_chunks = 0
        self.processed_tokens = 0
        self.start_time = time.time()
        self.pbar: Optional[tqdm] = None

    def start(self):
        """Start progress tracking."""
        self.start_time = time.time()
        self.pbar = tqdm(
            total=self.total_chunks,
            desc="Generating embeddings",
            unit="chunk",
            bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]'
        )

    def update(self, chunk_info: Dict[str, any]):
        """
        Update progress.

        Args:
            chunk_info: Dictionary with chunk information
        """
        self.processed_chunks += 1
        self.processed_tokens += chunk_info.get('tokens', 0)

        if self.pbar:
            # Calculate progress percentage
            progress_pct = (self.processed_chunks / self.total_chunks) * 100

            # Calculate tokens per second
            elapsed = time.time() - self.start_time
            tokens_per_sec = self.processed_tokens / elapsed if elapsed > 0 else 0

            # Update progress bar with additional info
            self.pbar.set_postfix({
                'tokens': f"{self.processed_tokens:,}/{self.total_tokens:,}",
                'tok/s': f"{tokens_per_sec:.0f}",
            })
            self.pbar.update(1)

    def finish(self):
        """Finish progress tracking."""
        if self.pbar:
            self.pbar.close()

        elapsed = time.time() - self.start_time
        return {
            'total_chunks': self.total_chunks,
            'processed_chunks': self.processed_chunks,
            'total_tokens': self.total_tokens,
            'processed_tokens': self.processed_tokens,
            'elapsed_time': elapsed,
            'chunks_per_second': self.processed_chunks / elapsed if elapsed > 0 else 0,
            'tokens_per_second': self.processed_tokens / elapsed if elapsed > 0 else 0,
        }

    def format_time(self, seconds: float) -> str:
        """
        Format time duration.

        Args:
            seconds: Time in seconds

        Returns:
            Formatted time string
        """
        if seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.1f}m"
        else:
            hours = seconds / 3600
            return f"{hours:.1f}h"


def format_report(stats: Dict[str, any], cost_info: Optional[Dict] = None) -> str:
    """
    Format final report.

    Args:
        stats: Statistics dictionary
        cost_info: Optional cost information

    Returns:
        Formatted report string
    """
    lines = []
    lines.append("\n" + "=" * 80)
    lines.append("EMBEDDING GENERATION COMPLETE")
    lines.append("=" * 80)
    lines.append("")

    lines.append("Processing Summary:")
    lines.append(f"  • Total chunks processed: {stats['processed_chunks']:,} / {stats['total_chunks']:,}")
    lines.append(f"  • Total tokens processed: {stats['processed_tokens']:,} / {stats['total_tokens']:,}")
    lines.append(f"  • Elapsed time: {format_duration(stats['elapsed_time'])}")
    lines.append(f"  • Processing speed: {stats['chunks_per_second']:.2f} chunks/sec, {stats['tokens_per_second']:.0f} tokens/sec")
    lines.append("")

    if cost_info:
        lines.append("Cost Information:")
        lines.append(f"  • Total cost: ${cost_info.get('total_cost_usd', 0):.4f} USD")
        lines.append(f"  • Cost per chunk: ${cost_info.get('total_cost_usd', 0) / stats['processed_chunks']:.6f} USD")
        lines.append("")

    lines.append("=" * 80)

    return "\n".join(lines)


def format_duration(seconds: float) -> str:
    """Format duration in human-readable format."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    parts = []
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0 or hours > 0:
        parts.append(f"{minutes}m")
    parts.append(f"{secs}s")

    return " ".join(parts)
