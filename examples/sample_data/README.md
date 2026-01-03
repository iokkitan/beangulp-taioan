# Sample Data Directory

This directory contains sample CSV files that demonstrate the expected format for each importer.

## Files

- `cathay_bank_sample.csv` - Cathay United Bank checking account
- `cathay_card_sample.csv` - Cathay United Bank credit card
- `fubon_securities_sample.csv` - Fubon Securities trading records

## Usage

These sample files can be used to test the importers:

```bash
python examples/import_example.py extract examples/sample_data/
```

Or with the configuration script:

```bash
python examples/import_config.py extract examples/sample_data/
```

## Notes

- All amounts are in TWD (New Taiwan Dollar)
- Dates are in Taiwan format (YYYY/MM/DD)
- Sample data is for demonstration purposes only
