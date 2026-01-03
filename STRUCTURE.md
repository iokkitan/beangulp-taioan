# Project Structure

```
beangulp-taioan/
├── .github/
│   └── workflows/
│       └── ci.yml                 # GitHub Actions CI/CD
├── src/
│   └── beangulp_taioan/
│       ├── __init__.py            # Package exports
│       ├── common.py              # Shared utilities (date/amount parsing)
│       ├── banks/                 # Bank importers
│       │   ├── __init__.py
│       │   ├── cathay.py          # Cathay United Bank
│       │   ├── firstbank.py       # First Commercial Bank
│       │   └── esun.py            # E.Sun Bank
│       ├── credit_cards/          # Credit card importers
│       │   ├── __init__.py
│       │   ├── cathay.py          # Cathay United Card
│       │   └── cub.py             # CTBC Bank Card
│       └── securities/            # Securities/broker importers
│           ├── __init__.py
│           ├── fubon.py           # Fubon Securities
│           └── cathay.py          # Cathay Securities
├── tests/                         # Test suite
│   ├── __init__.py
│   ├── conftest.py               # pytest configuration
│   ├── test_common.py            # Tests for common utilities
│   ├── test_banks.py             # Tests for bank importers
│   ├── test_credit_cards.py      # Tests for credit card importers
│   └── test_securities.py        # Tests for securities importers
├── examples/                      # Usage examples
│   ├── import_example.py         # Example script
│   ├── import_config.py          # Example configuration
│   └── sample_data/              # Sample CSV files
│       ├── README.md
│       ├── cathay_bank_sample.csv
│       ├── cathay_card_sample.csv
│       └── fubon_securities_sample.csv
├── pyproject.toml                # Project metadata and configuration
├── setup.py                      # Setup script
├── requirements.txt              # Core dependencies
├── requirements-dev.txt          # Development dependencies
├── Makefile                      # Development task automation
├── dev.sh                        # Development helper script
├── .gitignore                    # Git ignore rules
├── LICENSE                       # MIT License
├── README.md                     # Main documentation
├── QUICKSTART.md                 # Quick start guide
├── CONTRIBUTING.md               # Contribution guidelines
└── CHANGELOG.md                  # Version history
```

## Key Files

### Source Code
- **src/beangulp_taioan/common.py**: Taiwan-specific utilities (ROC date parsing, TWD amounts)
- **src/beangulp_taioan/banks/**: Individual bank importer implementations
- **src/beangulp_taioan/credit_cards/**: Credit card importer implementations
- **src/beangulp_taioan/securities/**: Securities broker importer implementations

### Configuration
- **pyproject.toml**: Modern Python project configuration (PEP 518)
- **setup.py**: Package setup and installation
- **requirements.txt**: Production dependencies (beancount, beangulp)
- **requirements-dev.txt**: Development dependencies (pytest, black, ruff, mypy)

### Development Tools
- **Makefile**: Common commands (test, format, lint, build)
- **dev.sh**: Quick development workflow script
- **.github/workflows/ci.yml**: Automated testing on GitHub

### Documentation
- **README.md**: Comprehensive project documentation
- **QUICKSTART.md**: 5-minute getting started guide
- **CONTRIBUTING.md**: How to contribute to the project
- **CHANGELOG.md**: Version history and changes

### Testing
- **tests/**: Complete test suite with pytest
- Sample CSV files for integration testing
- Fixtures and test utilities

### Examples
- Working example scripts showing how to use importers
- Sample configuration file for beangulp CLI
- Real-world sample data files
