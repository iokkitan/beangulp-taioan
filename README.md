# Beangulp Taioan (台灣)

A Beangulp extension providing importers for Taiwanese financial institutions, including banks, credit cards, and securities brokers.

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- 🏦 **Bank Importers**: Support for major Taiwanese banks (Cathay United, First Bank, E.Sun Bank, etc.)
- 💳 **Credit Card Importers**: Import credit card transactions from various issuers
- 📈 **Securities Importers**: Handle stock trading records from Taiwanese brokers
- 🇹🇼 **Taiwan-Specific**: Handles ROC calendar dates, TWD currency, and local CSV formats
- 🔧 **Extensible**: Easy to add new importers or customize existing ones

## Supported Institutions

### Banks
- **Cathay United Bank** (國泰世華銀行)
- **First Commercial Bank** (第一銀行)
- **E.Sun Bank** (玉山銀行)

### Credit Cards
- **Cathay United Bank Credit Card** (國泰世華信用卡)
- **CTBC Bank** (中國信託)

### Securities
- **Fubon Securities** (富邦證券)
- **Cathay Securities** (國泰證券)

## Quick Start (5 Minutes)

### 1. Installation & Setup

```bash
# Clone and enter
git clone https://github.com/yourusername/beangulp-taioan.git
cd beangulp-taioan

# Initialize development environment (creates venv and installs deps)
make init
source .venv/bin/activate
```

### 2. Try the Example

```bash
# Run the included example to extract transactions from sample data
make run-example
```

### 3. Basic Usage in Your Own Script

```python
from beangulp_taioan.banks import CathayBankImporter
from beangulp import extract

# Create an importer
importer = CathayBankImporter('Assets:CathayBank:Checking')

# Extract transactions from CSV files
entries, errors, _ = extract([importer], ['path/to/downloads/'])

# Print extracted transactions
for entry in entries:
    print(entry)
```

## Project Structure

```
beangulp-taioan/
├── src/beangulp_taioan/
│   ├── common.py              # Taiwan-specific utilities (ROC date, TWD amounts)
│   ├── banks/                 # Bank importers (Cathay, First, E.Sun)
│   ├── credit_cards/          # Credit card importers (Cathay, CTBC)
│   └── securities/            # Securities importers (Fubon, Cathay)
├── tests/                     # Complete test suite
├── examples/                  # Usage examples & sample data
├── pyproject.toml            # Project metadata
└── Makefile                  # Development task automation
```

## Development Workflow

We use `make` for all development tasks.

```bash
make help           # Show all available commands
make test           # Run tests
make format         # Format code (black + ruff)
make lint           # Lint code (ruff + mypy)
make check          # Run all checks (format + lint + test)
```

## Adding New Importers

1. **Template**: Copy an existing importer from `src/beangulp_taioan/banks/` or `credit_cards/`.
2. **Inherit**: Ensure your class inherits from `Importer` and `TaiwanImporterMixin`.
3. **Implement**:
   - `identify(self, filepath)`: Return `True` if the file matches this institution.
   - `extract(self, filepath, existing=None)`: Parse the file and return Beancount entries.
4. **Register**: Add your importer to the corresponding `__init__.py`.
5. **Test**: Add a test case in `tests/` and run `make test`.

## Contributing

1. Fork the repository.
2. Create your feature branch (`git checkout -b feature/AmazingFeature`).
3. Run `make check` to ensure everything is correct.
4. Commit your changes (`git commit -m 'Add some AmazingFeature'`).
5. Push to the branch and open a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Made with ❤️ for the Taiwanese Beancount community**
