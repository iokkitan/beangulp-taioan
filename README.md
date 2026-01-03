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

## Installation

### From PyPI (when published)
```bash
pip install beangulp-taioan
```

### For Development
```bash
# Clone the repository
git clone https://github.com/yourusername/beangulp-taioan.git
cd beangulp-taioan

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"
```

## Quick Start

### 1. Basic Usage

```python
from beangulp_taioan.banks import CathaybankImporter
from beangulp import extract

# Create an importer
importer = CathaybankImporter('Assets:CathayBank:Checking')

# Extract transactions from CSV files
entries, errors, _ = extract([importer], ['path/to/downloads/'])

# Print extracted transactions
for entry in entries:
    print(entry)
```

### 2. Configuration File

Create an `import_config.py` file:

```python
import beangulp
from beangulp_taioan.banks import CathaybankImporter, ESunBankImporter
from beangulp_taioan.credit_cards import CathayCardImporter

IMPORTERS = [
    CathaybankImporter('Assets:TW:CathayBank:Checking'),
    ESunBankImporter('Assets:TW:ESun:Checking'),
    CathayCardImporter(
        account='Liabilities:TW:CathayCard',
        expenses_account='Expenses:Unknown'
    ),
]

if __name__ == '__main__':
    ingest = beangulp.Ingest(IMPORTERS)
    ingest()
```

Then run it directly to extract transactions:

```bash
python import_config.py extract path/to/downloads/
```

### 3. Run Example

```bash
# Try the included example
python examples/import_example.py extract examples/sample_data/
```

## CSV Format Examples

### Bank Statement (Cathay United Bank)
```csv
交易日期,摘要說明,支出,收入,餘額
2024/01/05,ATM提款,5000,,45000
2024/01/08,薪資轉帳,,50000,95000
```

### Credit Card (Cathay Card)
```csv
交易日期,記帳日期,消費地點,消費金額,交易幣別
2024/01/03,2024/01/05,全家便利商店,120,TWD
2024/01/07,2024/01/09,誠品書店,850,TWD
```

### Securities (Fubon Securities)
```csv
交易日期,股票代號,股票名稱,買賣別,成交價,成交股數,成交金額,手續費,交易稅,淨收付金額
2024/01/08,2330,台積電,買進,580,1000,580000,823,0,580823
```

## Development

### Setup Development Environment

```bash
# Quick setup
make init

# Or manually
python -m venv .venv
source .venv/bin/activate
make install-dev
```

### Running Tests

```bash
# Run all tests
make test

# Run with coverage
make test-cov

# Or use pytest directly
pytest -v
```

### Code Quality

```bash
# Format code
make format

# Lint code
make lint

# Quick check (format + lint + test)
./dev.sh check
```

### Development Scripts

The repository includes helpful scripts:

- **Makefile**: Common development tasks
  - `make help` - Show all available commands
  - `make test` - Run tests
  - `make format` - Format code
  - `make lint` - Lint code

- **dev.sh**: Quick development workflow
  - `./dev.sh setup` - Set up environment
  - `./dev.sh test` - Run tests
  - `./dev.sh check` - Full check (format, lint, test)

## Project Structure

```
beangulp-taioan/
├── src/beangulp_taioan/
│   ├── __init__.py
│   ├── common.py              # Shared utilities
│   ├── banks/                 # Bank importers
│   │   ├── cathay.py
│   │   ├── firstbank.py
│   │   └── esun.py
│   ├── credit_cards/          # Credit card importers
│   │   ├── cathay.py
│   │   └── cub.py
│   └── securities/            # Securities importers
│       ├── fubon.py
│       └── cathay.py
├── tests/                     # Test suite
├── examples/                  # Usage examples
│   ├── import_example.py
│   ├── import_config.py
│   └── sample_data/          # Sample CSV files
├── pyproject.toml            # Project configuration
├── Makefile                  # Development tasks
└── dev.sh                    # Development helper script
```

## Adding New Importers

To add a new importer:

1. Create a new file in the appropriate directory (banks/credit_cards/securities)
2. Inherit from `Importer` and `TaiwanImporterMixin`
3. Implement the required methods: `identify()` and `extract()`
4. Add tests in the `tests/` directory
5. Update the `__init__.py` to export your importer

Example:

```python
from beangulp import Importer
from beangulp_taioan.common import TaiwanImporterMixin

class MyBankImporter(Importer, TaiwanImporterMixin):
    def __init__(self, account: str):
        self.account = account
        self.currency = "TWD"
    
    def identify(self, filepath) -> bool:
        # Identify if file matches this importer
        pass
    
    def extract(self, filepath, existing=None):
        # Extract transactions from file
        pass
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## Iterating with LLMs

This project is designed to be LLM-friendly for easy iteration:

- **Clear Structure**: Modular design with separate files for each importer
- **Comprehensive Tests**: Test suite to verify changes
- **Examples**: Working examples to test against
- **Documentation**: Inline comments and docstrings
- **Dev Scripts**: Quick commands for testing and validation

### Tips for LLM Collaboration

1. **Test Changes**: Always run `make test` after making changes
2. **Use Examples**: Test with `python examples/import_example.py`
3. **Check Format**: Run `make format` before committing
4. **Add Tests**: Add tests for new features in `tests/`

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built on top of [Beangulp](https://github.com/beancount/beangulp)
- Inspired by the Beancount community
- Designed for the Taiwanese accounting ecosystem

## Support

- 📫 Open an issue on GitHub
- 💬 Discussions and questions welcome
- 🐛 Bug reports appreciated

---

**Made with ❤️ for the Taiwanese Beancount community**
