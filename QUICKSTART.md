# Quick Start Guide

Get up and running with beangulp-taioan in 5 minutes!

## Step 1: Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/beangulp-taioan.git
cd beangulp-taioan

# Initialize development environment (creates venv and installs deps)
make init

# Or manually:
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

## Step 2: Try the Example

```bash
# Run the included example
python examples/import_example.py
```

This will process the sample CSV files in `examples/sample_data/` and create an `output.beancount` file.

## Step 3: Test with Your Own Data

### Export your data from your bank/card/broker

Each institution has different export options. Look for:
- CSV format
- Transaction history
- Account statements

### Identify which importer to use

```python
from beangulp_taioan.banks import CathaybankImporter

importer = CathaybankImporter('Assets:MyBank:Checking')

# Check if your file matches
if importer.identify('path/to/your/file.csv'):
    print("This importer works for your file!")
```

### Create your import config

Create a file called `my_import_config.py`:

```python
from beangulp_taioan.banks import CathaybankImporter
from beangulp_taioan.credit_cards import CathayCardImporter

CONFIG = [
    CathaybankImporter('Assets:TW:CathayBank:Checking'),
    CathayCardImporter(
        account='Liabilities:TW:CathayCard',
        expenses_account='Expenses:Unknown'
    ),
]
```

### Run the import

```bash
# Using beangulp CLI
bean-extract my_import_config.py ~/Downloads/

# Or using Python
python -c "
from beangulp import extract
from my_import_config import CONFIG
entries, errors, _ = extract(CONFIG, ['~/Downloads/'])
for entry in entries:
    print(entry)
"
```

## Step 4: Develop and Iterate

### Make changes to importers

Edit files in `src/beangulp_taioan/`

### Test your changes

```bash
# Run tests
make test

# Or use the quick check (format + lint + test)
./dev.sh check
```

### Add a new importer

1. Copy an existing importer as a template:
   ```bash
   cp src/beangulp_taioan/banks/cathay.py src/beangulp_taioan/banks/mybank.py
   ```

2. Modify the class and methods

3. Add it to the `__init__.py`:
   ```python
   from beangulp_taioan.banks.mybank import MyBankImporter
   ```

4. Test it:
   ```bash
   pytest tests/test_banks.py -v
   ```

## Step 5: Iterate with LLM

This project is designed for easy LLM collaboration:

### Tell the LLM what you want

Examples:
- "Add support for XYZ Bank with CSV format: 日期,說明,金額"
- "Fix the date parser to handle format DD/MM/YYYY"
- "Add tests for the new importer"

### Quick validation cycle

```bash
# After LLM makes changes:
./dev.sh check

# Or step by step:
make format   # Format the code
make lint     # Check for issues
make test     # Run tests
```

### Test with real data

```bash
python examples/import_example.py
# Check the output.beancount file
```

## Common Commands Reference

```bash
# Development
make help           # Show all commands
make init           # Initialize environment
make install-dev    # Install with dev dependencies

# Testing
make test          # Run tests
make test-cov      # Run tests with coverage

# Code quality
make format        # Format code
make lint          # Lint code
./dev.sh check     # Format + lint + test

# Building
make clean         # Clean build artifacts
make build         # Build distribution packages

# Running examples
make run-example   # Run example import script
```

## Next Steps

- Read the [README.md](README.md) for more details
- Check [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines
- Explore the code in `src/beangulp_taioan/`
- Look at tests in `tests/` for usage examples

## Getting Help

- Open an issue on GitHub
- Check the examples in `examples/`
- Read the source code - it's well-documented!

Happy importing! 🎉
