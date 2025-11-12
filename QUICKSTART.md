# Quick Start Guide

Get started with Large Embeddings in 5 minutes!

## 1. Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/Large-Embeddings.git
cd Large-Embeddings

# Install the package
pip install -e .
```

## 2. Set Up API Key

Create a `.env` file in your project root:

```bash
echo "OPENAI_API_KEY=your_api_key_here" > .env
```

Or set it as an environment variable:

**Linux/Mac:**
```bash
export OPENAI_API_KEY=your_api_key_here
```

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="your_api_key_here"
```

**Windows (CMD):**
```cmd
set OPENAI_API_KEY=your_api_key_here
```

## 3. Run Your First Embedding

### Try with the sample project:

```bash
# Dry run to see the cost estimate
embed examples/sample_project --dry-run

# Generate embeddings (with confirmation)
embed examples/sample_project

# Or skip confirmation
embed examples/sample_project -y
```

### Process your own files:

```bash
# Process current directory
embed

# Process a specific directory
embed /path/to/your/project

# Process only Python files
embed /path/to/your/project --include-ext .py

# Process multiple file types
embed /path/to/your/project --include-ext .py --include-ext .js --include-ext .md
```

## 4. Check the Output

By default, output files are saved to `./embeddings_output/`:

- `embeddings.jsonl` - Your embedding vectors
- `combined_document.md` - Combined markdown of all files
- `cost_report.json` - Detailed cost breakdown
- `embedding_report.json` - Processing statistics

## 5. Common Commands

### Cost Estimation (Dry Run)
```bash
embed /path/to/project --dry-run
```

### Auto-confirm (No Prompts)
```bash
embed /path/to/project -y
```

### Custom Output Location
```bash
embed /path/to/project -o ./my_embeddings/output.jsonl
```

### Exclude Directories
```bash
embed /path/to/project --exclude-pattern node_modules --exclude-pattern .git
```

### Use Smaller Model (Cheaper)
```bash
embed /path/to/project --model text-embedding-3-small
```

## 6. Reading the Output

### JSONL Format (Default)

Each line is a JSON object:

```json
{
  "embedding": [0.123, -0.456, ...],
  "model": "text-embedding-3-large",
  "tokens": 1234,
  "timestamp": "2024-01-15T10:30:00",
  "metadata": {
    "chunk_id": 1,
    "files": ["path/to/file.py"]
  }
}
```

### Reading in Python

```python
import json

# Read embeddings
embeddings = []
with open('embeddings_output/embeddings.jsonl', 'r') as f:
    for line in f:
        embeddings.append(json.loads(line))

# Access embedding vectors
first_embedding = embeddings[0]['embedding']
print(f"Embedding dimension: {len(first_embedding)}")
```

## 7. Troubleshooting

### "No module named 'large_embeddings'"

Run: `pip install -e .` in the project root

### "OpenAI API key required"

Set the OPENAI_API_KEY environment variable or create a .env file

### Rate limit errors

Reduce the rate limits:
```bash
embed /path/to/project --rate-limit-rpm 1000 --rate-limit-tpm 500000
```

## Next Steps

- Read the full [README.md](README.md) for advanced usage
- Check [examples/sample_project](examples/sample_project) for sample code
- Review the cost report to optimize your usage

## Tips for Large Projects

1. **Always start with a dry run**
   ```bash
   embed ./large-project --dry-run
   ```

2. **Exclude unnecessary files**
   ```bash
   embed . --exclude-pattern node_modules --exclude-pattern .git --exclude-pattern dist
   ```

3. **Use auto-confirm for unattended processing**
   ```bash
   embed . -y > processing.log 2>&1
   ```

4. **Monitor costs with smaller chunks first**
   ```bash
   embed ./src --max-tokens 4000
   ```

Happy embedding! 🚀
