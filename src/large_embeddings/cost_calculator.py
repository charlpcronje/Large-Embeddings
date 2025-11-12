"""Cost calculator for OpenAI embeddings."""

from typing import Dict, List


class CostCalculator:
    """Calculate costs for OpenAI embedding operations."""

    # Pricing as of Jan 2024 (dollars per 1M tokens)
    PRICING = {
        'text-embedding-3-small': 0.02,
        'text-embedding-3-large': 0.13,
        'text-embedding-ada-002': 0.10,
    }

    # Model dimensions
    DIMENSIONS = {
        'text-embedding-3-small': 1536,
        'text-embedding-3-large': 3072,
        'text-embedding-ada-002': 1536,
    }

    def __init__(self, model: str = "text-embedding-3-large"):
        """
        Initialize cost calculator.

        Args:
            model: Embedding model name
        """
        self.model = model
        self.price_per_million = self.PRICING.get(model, 0.13)
        self.dimensions = self.DIMENSIONS.get(model, 3072)

    def calculate_cost(self, total_tokens: int) -> float:
        """
        Calculate cost for given token count.

        Args:
            total_tokens: Total number of tokens

        Returns:
            Cost in dollars
        """
        return (total_tokens / 1_000_000) * self.price_per_million

    def estimate_storage_size(self, num_embeddings: int) -> Dict[str, any]:
        """
        Estimate storage size for embeddings.

        Args:
            num_embeddings: Number of embedding vectors

        Returns:
            Dictionary with storage estimates
        """
        # Each embedding is a float32 array
        bytes_per_embedding = self.dimensions * 4  # 4 bytes per float32
        total_bytes = num_embeddings * bytes_per_embedding

        return {
            'num_embeddings': num_embeddings,
            'dimensions': self.dimensions,
            'bytes_per_embedding': bytes_per_embedding,
            'total_bytes': total_bytes,
            'total_mb': total_bytes / (1024 ** 2),
            'total_gb': total_bytes / (1024 ** 3),
        }

    def generate_cost_report(
        self,
        total_tokens: int,
        num_chunks: int,
        num_files: int
    ) -> Dict[str, any]:
        """
        Generate comprehensive cost report.

        Args:
            total_tokens: Total token count
            num_chunks: Number of chunks
            num_files: Number of files

        Returns:
            Cost report dictionary
        """
        cost = self.calculate_cost(total_tokens)
        storage = self.estimate_storage_size(num_chunks)

        return {
            'model': self.model,
            'pricing': {
                'price_per_million_tokens': self.price_per_million,
                'total_tokens': total_tokens,
                'total_cost_usd': cost,
            },
            'statistics': {
                'num_files': num_files,
                'num_chunks': num_chunks,
                'avg_tokens_per_chunk': total_tokens / num_chunks if num_chunks > 0 else 0,
            },
            'storage': storage,
        }

    def format_cost_report(self, report: Dict[str, any]) -> str:
        """
        Format cost report as readable string.

        Args:
            report: Cost report dictionary

        Returns:
            Formatted report string
        """
        lines = []
        lines.append("=" * 80)
        lines.append("EMBEDDING COST ESTIMATE")
        lines.append("=" * 80)
        lines.append("")

        lines.append(f"Model: {report['model']}")
        lines.append("")

        lines.append("Input Statistics:")
        lines.append(f"  • Files to process: {report['statistics']['num_files']:,}")
        lines.append(f"  • Total chunks: {report['statistics']['num_chunks']:,}")
        lines.append(f"  • Total tokens: {report['pricing']['total_tokens']:,}")
        lines.append(f"  • Avg tokens/chunk: {report['statistics']['avg_tokens_per_chunk']:.1f}")
        lines.append("")

        lines.append("Cost Breakdown:")
        lines.append(f"  • Price: ${report['pricing']['price_per_million_tokens']:.2f} per 1M tokens")
        lines.append(f"  • Total cost: ${report['pricing']['total_cost_usd']:.4f} USD")
        lines.append("")

        lines.append("Storage Estimates:")
        lines.append(f"  • Embedding dimensions: {report['storage']['dimensions']}")
        lines.append(f"  • Size per embedding: {report['storage']['bytes_per_embedding']:,} bytes")
        lines.append(f"  • Total storage: {report['storage']['total_mb']:.2f} MB ({report['storage']['total_gb']:.4f} GB)")
        lines.append("")

        lines.append("=" * 80)

        return "\n".join(lines)
