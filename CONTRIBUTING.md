# CONTRIBUTING.md

Thank you for considering contributing to beangulp-taioan! This document provides guidelines and instructions for contributing.

## Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/your-username/beangulp-taioan.git
   cd beangulp-taioan
   ```
3. Set up the development environment:
   ```bash
   make init
   # or
   ./dev.sh setup
   ```

## Development Workflow

### Making Changes

1. Create a new branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes

3. Run tests and checks:
   ```bash
   make test        # Run tests
   make format      # Format code
   make lint        # Check code quality
   # or use the quick check
   ./dev.sh check
   ```

4. Commit your changes:
   ```bash
   git add .
   git commit -m "Description of your changes"
   ```

5. Push to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

6. Open a Pull Request

## Code Standards

- Follow PEP 8 style guide
- Use type hints where appropriate
- Write docstrings for all public functions and classes
- Keep line length to 100 characters
- Add tests for new features

## Adding a New Importer

1. Create a new file in the appropriate directory:
   - Banks: `src/beangulp_taioan/banks/your_bank.py`
   - Credit Cards: `src/beangulp_taioan/credit_cards/your_card.py`
   - Securities: `src/beangulp_taioan/securities/your_broker.py`

2. Implement the importer:
   ```python
   from beangulp import Importer
   from beangulp_taioan.common import TaiwanImporterMixin
   
   class YourBankImporter(Importer, TaiwanImporterMixin):
       def identify(self, filepath) -> bool:
           # Identify if file matches this importer
           pass
       
       def extract(self, filepath, existing=None):
           # Extract transactions
           pass
   ```

3. Add tests in `tests/`

4. Update the `__init__.py` to export your importer

5. Add sample data in `examples/sample_data/`

6. Update documentation

## Testing

### Running Tests

```bash
# All tests
pytest

# Specific test file
pytest tests/test_banks.py

# With coverage
pytest --cov=beangulp_taioan
```

### Writing Tests

- Use pytest fixtures for test data
- Test both success and failure cases
- Include edge cases
- Use descriptive test names

Example:
```python
def test_parse_amount_with_comma():
    """Test parsing amount with comma separators."""
    assert parse_taiwan_amount("1,234,567") == Decimal("1234567")
```

## Documentation

- Update README.md if adding new features
- Add docstrings to all functions and classes
- Include examples in docstrings
- Update CHANGELOG.md

## Questions?

Feel free to open an issue for any questions or discussions!
