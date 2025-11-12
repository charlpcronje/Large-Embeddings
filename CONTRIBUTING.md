# Contributing to Large Embeddings

Thank you for your interest in contributing to Large Embeddings! This document provides guidelines and instructions for contributing.

## Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/yourusername/Large-Embeddings.git
   cd Large-Embeddings
   ```

3. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. Install development dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

## Development Workflow

### Making Changes

1. Create a new branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes

3. Test your changes:
   ```bash
   # Run with test data
   embed examples/sample_project --dry-run
   ```

4. Format code:
   ```bash
   black src/
   flake8 src/
   ```

### Code Style

- Follow PEP 8 guidelines
- Use type hints where appropriate
- Add docstrings to all functions and classes
- Keep functions focused and concise

Example:

```python
def process_file(file_path: Path, encoding: str = 'utf-8') -> str:
    """
    Process a single file.

    Args:
        file_path: Path to the file
        encoding: File encoding (default: utf-8)

    Returns:
        Processed file content

    Raises:
        FileNotFoundError: If file doesn't exist
    """
    # Implementation
    pass
```

### Testing

Currently, the project uses manual testing. Automated tests are welcome contributions!

To test:

1. Run with sample project:
   ```bash
   embed examples/sample_project --dry-run
   ```

2. Test specific features:
   ```bash
   # Test file discovery
   embed . --include-ext .py --dry-run

   # Test exclusion patterns
   embed . --exclude-pattern __pycache__ --dry-run

   # Test different models
   embed examples/sample_project --model text-embedding-3-small --dry-run
   ```

## Areas for Contribution

### High Priority

- [ ] Automated test suite with pytest
- [ ] Support for more embedding providers (Azure OpenAI, Cohere, etc.)
- [ ] Batch processing optimization
- [ ] Resume capability for interrupted runs
- [ ] Parallel processing for file reading

### Medium Priority

- [ ] Web interface for visualization
- [ ] Support for additional file formats (PDF, DOCX, etc.)
- [ ] Embedding quality metrics
- [ ] Compression options for output files
- [ ] Configuration file support (.embedrc)

### Low Priority

- [ ] Integration with vector databases
- [ ] Semantic search demo
- [ ] Docker container
- [ ] CI/CD pipeline
- [ ] Performance benchmarks

## Submitting Changes

1. Commit your changes:
   ```bash
   git add .
   git commit -m "Description of changes"
   ```

2. Push to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

3. Create a Pull Request:
   - Go to the original repository
   - Click "New Pull Request"
   - Select your branch
   - Describe your changes
   - Submit!

## Pull Request Guidelines

### PR Title

Use clear, descriptive titles:

- ✅ "Add support for Azure OpenAI"
- ✅ "Fix: Handle file encoding errors gracefully"
- ✅ "Docs: Update installation instructions"
- ❌ "Update code"
- ❌ "Fix bug"

### PR Description

Include:

1. **What**: What changes did you make?
2. **Why**: Why are these changes needed?
3. **How**: How do the changes work?
4. **Testing**: How did you test the changes?

Example:

```markdown
## What
Add support for Azure OpenAI embedding endpoints

## Why
Many users prefer Azure OpenAI over direct OpenAI API

## How
- Add `--azure-endpoint` CLI option
- Update EmbeddingsClient to support Azure configuration
- Add Azure-specific authentication

## Testing
Tested with Azure OpenAI endpoint:
- [x] Successfully generated embeddings
- [x] Rate limiting works correctly
- [x] Cost calculation updated
```

## Code Review Process

1. Maintainers will review your PR
2. Address any feedback or requested changes
3. Once approved, your PR will be merged!

## Bug Reports

### Before Reporting

1. Search existing issues
2. Try with the latest version
3. Test with `--dry-run` to isolate the issue

### Report Template

```markdown
**Description**
A clear description of the bug

**To Reproduce**
Steps to reproduce:
1. Run command: `embed ...`
2. See error

**Expected Behavior**
What you expected to happen

**Actual Behavior**
What actually happened

**Environment**
- OS: [e.g., Windows 11, Ubuntu 22.04]
- Python version: [e.g., 3.10.5]
- Package version: [e.g., 1.0.0]

**Additional Context**
- Error messages
- Relevant logs
- Screenshots
```

## Feature Requests

We welcome feature requests! Please include:

1. **Use Case**: Why do you need this feature?
2. **Proposed Solution**: How would it work?
3. **Alternatives**: What alternatives have you considered?

## Questions?

- Open an issue with the "question" label
- Check existing documentation
- Review closed issues

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Thank You!

Every contribution helps make Large Embeddings better for everyone. We appreciate your time and effort! 🙏
