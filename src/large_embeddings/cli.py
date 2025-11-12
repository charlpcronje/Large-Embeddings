"""Command-line interface for large embeddings tool."""

import os
import sys
import json
import logging
from pathlib import Path
from typing import Optional, List
import click
from dotenv import load_dotenv

from .file_processor import FileProcessor
from .chunker import SmartChunker
from .embeddings_client import EmbeddingsClient
from .cost_calculator import CostCalculator
from .progress_reporter import ProgressReporter, format_report


# Load environment variables
load_dotenv()


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@click.command()
@click.argument('path', type=click.Path(exists=True), default='.')
@click.option(
    '--output', '-o',
    type=click.Path(),
    help='Output file path for embeddings (default: ./embeddings_output/embeddings.jsonl)'
)
@click.option(
    '--model', '-m',
    default='text-embedding-3-large',
    help='OpenAI embedding model (default: text-embedding-3-large)'
)
@click.option(
    '--max-tokens',
    default=8191,
    type=int,
    help='Maximum tokens per chunk (default: 8191)'
)
@click.option(
    '--api-key',
    envvar='OPENAI_API_KEY',
    help='OpenAI API key (or set OPENAI_API_KEY env var)'
)
@click.option(
    '--include-ext',
    multiple=True,
    help='Include only these file extensions (e.g., --include-ext .py --include-ext .js)'
)
@click.option(
    '--exclude-pattern',
    multiple=True,
    help='Exclude paths matching these patterns (e.g., --exclude-pattern node_modules)'
)
@click.option(
    '--format',
    type=click.Choice(['json', 'jsonl']),
    default='jsonl',
    help='Output format (default: jsonl)'
)
@click.option(
    '--save-markdown/--no-save-markdown',
    default=True,
    help='Save combined markdown document (default: True)'
)
@click.option(
    '--auto-confirm', '-y',
    is_flag=True,
    help='Skip confirmation prompt and proceed automatically'
)
@click.option(
    '--rate-limit-rpm',
    default=3000,
    type=int,
    help='Rate limit: requests per minute (default: 3000)'
)
@click.option(
    '--rate-limit-tpm',
    default=1000000,
    type=int,
    help='Rate limit: tokens per minute (default: 1000000)'
)
@click.option(
    '--dry-run',
    is_flag=True,
    help='Perform dry run without generating embeddings'
)
def main(
    path: str,
    output: Optional[str],
    model: str,
    max_tokens: int,
    api_key: Optional[str],
    include_ext: tuple,
    exclude_pattern: tuple,
    format: str,
    save_markdown: bool,
    auto_confirm: bool,
    rate_limit_rpm: int,
    rate_limit_tpm: int,
    dry_run: bool
):
    """
    Generate OpenAI embeddings for large document collections.

    PATH: Directory containing files to process (default: current directory)
    """
    try:
        # Validate API key
        if not dry_run and not api_key:
            click.echo("Error: OpenAI API key required. Set OPENAI_API_KEY env var or use --api-key", err=True)
            sys.exit(1)

        # Convert path to Path object
        root_path = Path(path).absolute()

        click.echo(f"\n{'=' * 80}")
        click.echo("LARGE EMBEDDINGS - Document Processing & Embedding Generation")
        click.echo(f"{'=' * 80}\n")

        # Step 1: Discover files
        click.echo(f"📁 Discovering files in: {root_path}")

        processor = FileProcessor(
            root_path=root_path,
            include_extensions=list(include_ext) if include_ext else None,
            exclude_patterns=list(exclude_pattern) if exclude_pattern else None
        )

        num_files = processor.discover()
        click.echo(f"   Found {num_files} files\n")

        if num_files == 0:
            click.echo("No files found to process. Exiting.")
            sys.exit(0)

        # Step 2: Build combined markdown document
        click.echo("📝 Building combined markdown document...")

        # Prepare output paths
        if output:
            output_path = Path(output)
        else:
            output_path = Path('./embeddings_output/embeddings.jsonl')

        output_dir = output_path.parent
        output_dir.mkdir(parents=True, exist_ok=True)

        markdown_path = output_dir / 'combined_document.md'

        combined_content = processor.build_markdown_document(
            output_path=markdown_path if save_markdown else None
        )

        if save_markdown:
            click.echo(f"   Saved to: {markdown_path}")

        # Step 3: Chunk the document
        click.echo("\n✂️  Chunking document...")

        chunker = SmartChunker(max_tokens=max_tokens, model=model)
        file_boundaries = processor.get_file_boundaries(combined_content)

        chunks = chunker.chunk_document(combined_content, file_boundaries)
        chunk_stats = chunker.get_chunk_statistics(chunks)

        click.echo(f"   Created {chunk_stats['total_chunks']:,} chunks")
        click.echo(f"   Total tokens: {chunk_stats['total_tokens']:,}")
        click.echo(f"   Avg tokens/chunk: {chunk_stats['avg_tokens_per_chunk']:.1f}")
        click.echo(f"   Token range: {chunk_stats['min_tokens']:.0f} - {chunk_stats['max_tokens']:.0f}")

        # Step 4: Calculate cost
        click.echo("\n💰 Cost Estimation")

        calculator = CostCalculator(model=model)
        cost_report = calculator.generate_cost_report(
            total_tokens=chunk_stats['total_tokens'],
            num_chunks=chunk_stats['total_chunks'],
            num_files=num_files
        )

        click.echo(calculator.format_cost_report(cost_report))

        # Save cost report
        cost_report_path = output_dir / 'cost_report.json'
        with open(cost_report_path, 'w') as f:
            json.dump(cost_report, f, indent=2)
        click.echo(f"💾 Cost report saved to: {cost_report_path}\n")

        # Step 5: Confirm before proceeding
        if dry_run:
            click.echo("🔍 Dry run complete. Exiting without generating embeddings.")
            sys.exit(0)

        if not auto_confirm:
            click.echo(f"{'=' * 80}")
            click.echo("Ready to generate embeddings.")
            click.echo(f"Estimated cost: ${cost_report['pricing']['total_cost_usd']:.4f} USD")
            click.echo(f"{'=' * 80}\n")

            if not click.confirm("Do you want to proceed?"):
                click.echo("Aborted.")
                sys.exit(0)

        # Step 6: Generate embeddings
        click.echo("\n🚀 Generating embeddings...\n")

        client = EmbeddingsClient(
            api_key=api_key,
            model=model,
            requests_per_minute=rate_limit_rpm,
            tokens_per_minute=rate_limit_tpm
        )

        progress = ProgressReporter(
            total_chunks=chunk_stats['total_chunks'],
            total_tokens=chunk_stats['total_tokens']
        )

        progress.start()

        def progress_callback(current, total, chunk_info):
            progress.update(chunk_info)

        embeddings = client.embed_chunks(chunks, progress_callback=progress_callback)

        progress_stats = progress.finish()

        # Step 7: Save embeddings
        click.echo(f"\n💾 Saving embeddings to: {output_path}")

        client.save_embeddings(embeddings, output_path, format=format)

        # Step 8: Generate final report
        click.echo("\n📊 Generating final report...")

        client_stats = client.get_statistics()

        # Save detailed report
        report = {
            'summary': {
                'files_processed': num_files,
                'chunks_created': chunk_stats['total_chunks'],
                'embeddings_generated': len(embeddings),
                'total_tokens': chunk_stats['total_tokens'],
                'processing_time_seconds': progress_stats['elapsed_time'],
            },
            'cost': cost_report,
            'performance': {
                'chunks_per_second': progress_stats['chunks_per_second'],
                'tokens_per_second': progress_stats['tokens_per_second'],
                'total_wait_time': client_stats['total_wait_time'],
                'failed_requests': client_stats['failed_requests'],
            },
            'output_files': {
                'embeddings': str(output_path),
                'markdown': str(markdown_path) if save_markdown else None,
                'cost_report': str(cost_report_path),
            }
        }

        report_path = output_dir / 'embedding_report.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)

        # Display final report
        click.echo(format_report(progress_stats, cost_report['pricing']))

        click.echo(f"\n📄 Full report saved to: {report_path}")
        click.echo(f"\n✅ All done! Embeddings saved to: {output_path}\n")

    except KeyboardInterrupt:
        click.echo("\n\n⚠️  Operation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        click.echo(f"\n❌ Error: {e}", err=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
