# Large Embeddings

A powerful CLI tool for generating OpenAI embeddings from large document collections. Process millions of tokens across multiple files while respecting rate limits, tracking costs, and maintaining file boundaries.

## Features

- 🚀 **Process Large Collections**: Handle 100M+ tokens across thousands of files
- 📁 **Smart File Discovery**: Automatically discovers and processes files by type
- ✂️ **Intelligent Chunking**: Respects file boundaries and token limits
- 💰 **Cost Estimation**: Calculates costs before processing
- ⚡ **Rate Limiting**: Built-in rate limiting with automatic backoff
- 📊 **Progress Tracking**: Real-time progress reporting with detailed statistics
- 💾 **Flexible Output**: Save embeddings in JSON or JSONL format
- 🔄 **Retry Logic**: Automatic retry with exponential backoff for failed requests
- 📝 **Comprehensive Metadata**: Includes file metadata, timestamps, and NTFS attributes
- 🎯 **Cross-Platform**: Works on Windows, Linux, and macOS

## Installation

### From Source

```bash
# Clone the repository
git clone https://github.com/yourusername/Large-Embeddings.git
cd Large-Embeddings

# Install with pip
pip install -e .

# Or install dependencies directly
pip install -r requirements.txt
```

### For Windows PATH

To run the `embed` command from anywhere:

1. Install the package:
   ```bash
   pip install -e .
   ```

2. The `embed` command will be automatically added to your PATH

3. Verify installation:
   ```bash
   embed --help
   ```

## Quick Start

### 1. Set up your API key

```bash
# Create a .env file
echo "OPENAI_API_KEY=your_api_key_here" > .env

# Or export as environment variable
export OPENAI_API_KEY=your_api_key_here
```

### 2. Run embeddings

```bash
# Basic usage - process current directory
embed

# Process specific directory
embed /path/to/your/project

# With auto-confirmation (no prompts)
embed /path/to/your/project -y

# Dry run to see cost estimate without processing
embed /path/to/your/project --dry-run
```

## Usage

### Command Line Options

```
Usage: embed [OPTIONS] [PATH]

  Generate OpenAI embeddings for large document collections.

  PATH: Directory containing files to process (default: current directory)

Options:
  -o, --output PATH              Output file path for embeddings
                                 (default: ./embeddings_output/embeddings.jsonl)
  -m, --model TEXT               OpenAI embedding model
                                 (default: text-embedding-3-large)
  --max-tokens INTEGER           Maximum tokens per chunk (default: 8191)
  --api-key TEXT                 OpenAI API key (or set OPENAI_API_KEY env var)
  --include-ext TEXT             Include only these file extensions
                                 (can be used multiple times)
  --exclude-pattern TEXT         Exclude paths matching these patterns
                                 (can be used multiple times)
  --format [json|jsonl]          Output format (default: jsonl)
  --save-markdown / --no-save-markdown
                                 Save combined markdown document (default: True)
  -y, --auto-confirm             Skip confirmation prompt and proceed automatically
  --rate-limit-rpm INTEGER       Rate limit: requests per minute (default: 3000)
  --rate-limit-tpm INTEGER       Rate limit: tokens per minute (default: 1000000)
  --dry-run                      Perform dry run without generating embeddings
  --help                         Show this message and exit.
```

### Examples

#### Process Python files only

```bash
embed ./src --include-ext .py
```

#### Process multiple file types

```bash
embed ./project --include-ext .py --include-ext .js --include-ext .ts
```

#### Exclude directories

```bash
embed ./project --exclude-pattern node_modules --exclude-pattern .git --exclude-pattern dist
```

#### Use smaller embedding model

```bash
embed ./docs --model text-embedding-3-small
```

#### Custom output location

```bash
embed ./project -o ./my_embeddings/output.jsonl
```

#### Process without confirmation

```bash
embed ./project -y
```

#### Dry run to estimate costs

```bash
embed ./large-project --dry-run
```

## Output Files

The tool generates several output files:

1. **embeddings.jsonl** (or .json): The embedding vectors with metadata
2. **combined_document.md**: Combined markdown document with all files
3. **cost_report.json**: Detailed cost breakdown
4. **embedding_report.json**: Complete processing report

### Embedding Format (JSONL)

Each line contains one embedding:

```json
{
  "embedding": [0.123, -0.456, ...],
  "model": "text-embedding-3-large",
  "tokens": 1234,
  "timestamp": "2024-01-15T10:30:00",
  "metadata": {
    "chunk_id": 1,
    "tokens": 1234,
    "files": ["path/to/file.py"],
    "start_line": 0,
    "end_line": 150
  }
}
```

## File Boundary Markers

Files in the combined document are delimited with clear boundary markers:

```markdown
================================================================================
FILE_START:1:src/example.py
================================================================================

## File 1: example.py

**Path:** `src/example.py`

### Metadata

| Property | Value |
|----------|-------|
| File Size | 1.23 KB (1234 bytes) |
| Created | 2024-01-15T10:00:00 |
| Modified | 2024-01-15T10:30:00 |
...

### Content

\```python
# File content here
\```

================================================================================
FILE_END:1:src/example.py
================================================================================
```

## Supported File Types

The tool automatically detects and processes text files, including:

- **Programming Languages**: .py, .js, .ts, .java, .c, .cpp, .go, .rs, .rb, .php, etc.
- **Web**: .html, .css, .jsx, .tsx, .vue, .svelte
- **Data**: .json, .jsonl, .yaml, .yml, .toml, .xml
- **Documentation**: .md, .rst, .txt
- **Scripts**: .sh, .bash, .ps1, .bat
- **Configuration**: .ini, .cfg, .conf

## Rate Limiting

The tool includes intelligent rate limiting to stay within OpenAI's API limits:

- Default: 3,000 requests/minute and 1,000,000 tokens/minute
- Automatic backoff when limits are reached
- Exponential retry for failed requests
- Configurable limits via command-line options

## Cost Estimation

Before processing, the tool provides:

- Total token count
- Number of chunks
- Estimated cost in USD
- Storage size estimates

Example output:

```
================================================================================
EMBEDDING COST ESTIMATE
================================================================================

Model: text-embedding-3-large

Input Statistics:
  • Files to process: 150
  • Total chunks: 1,234
  • Total tokens: 1,234,567
  • Avg tokens/chunk: 1000.5

Cost Breakdown:
  • Price: $0.13 per 1M tokens
  • Total cost: $0.1605 USD

Storage Estimates:
  • Embedding dimensions: 3072
  • Size per embedding: 12,288 bytes
  • Total storage: 14.85 MB (0.0145 GB)

================================================================================
```

## Progress Reporting

During processing, you'll see:

```
Generating embeddings: 100%|██████████| 1234/1234 [02:15<00:00, 9.12chunk/s]
  tokens=1234567/1234567  tok/s=9123
```

## Final Report

After completion:

```
================================================================================
EMBEDDING GENERATION COMPLETE
================================================================================

Processing Summary:
  • Total chunks processed: 1,234 / 1,234
  • Total tokens processed: 1,234,567 / 1,234,567
  • Elapsed time: 2m 15s
  • Processing speed: 9.12 chunks/sec, 9123 tokens/sec

Cost Information:
  • Total cost: $0.1605 USD
  • Cost per chunk: $0.000130 USD

================================================================================
```

## Best Practices

### For Large Collections (100M+ tokens)

1. **Start with a dry run**:
   ```bash
   embed ./large-project --dry-run
   ```

2. **Use auto-confirm for unattended processing**:
   ```bash
   embed ./large-project -y
   ```

3. **Adjust rate limits if needed**:
   ```bash
   embed ./large-project --rate-limit-rpm 2000 --rate-limit-tpm 500000
   ```

4. **Monitor the combined markdown file** to ensure proper file boundaries

### For Production Use

1. Always use environment variables for API keys
2. Save the cost report for accounting
3. Keep the embedding report for audit trails
4. Use JSONL format for large outputs (more memory efficient)
5. Exclude unnecessary directories (node_modules, .git, etc.)

## Troubleshooting

### Rate Limit Errors

If you encounter rate limit errors despite built-in limiting:

- Reduce `--rate-limit-rpm` and `--rate-limit-tpm`
- Check your OpenAI account tier limits
- Use smaller batches by processing subdirectories separately

### Memory Issues

For very large collections:

- Use JSONL format instead of JSON
- Process in smaller batches
- Increase system swap space

### File Encoding Issues

The tool automatically handles multiple encodings (UTF-8, Latin-1, CP1252) with fallback to binary reading with error replacement.

## Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `EMBEDDING_MODEL`: Default embedding model (optional)
- `MAX_TOKENS_PER_CHUNK`: Default max tokens (optional)
- `RATE_LIMIT_REQUESTS_PER_MINUTE`: Default RPM limit (optional)
- `RATE_LIMIT_TOKENS_PER_MINUTE`: Default TPM limit (optional)

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues, questions, or suggestions, please open an issue on GitHub.

## Changelog

### Version 1.0.0

- Initial release
- Support for all major programming languages
- Intelligent chunking with file boundary respect
- Rate limiting and retry logic
- Cost estimation and reporting
- Progress tracking
- Cross-platform support
