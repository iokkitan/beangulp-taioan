"""Example usage of beangulp-taioan importers.

This script demonstrates how to use the importers to extract transactions
from CSV files exported by Taiwanese financial institutions.
"""

import sys
from pathlib import Path

from beangulp import extract
from beangulp_taioan.banks import CathaybankImporter, FirstBankImporter, ESunBankImporter
from beangulp_taioan.credit_cards import CathayCardImporter, CubCardImporter
from beangulp_taioan.securities import FubonSecuritiesImporter, CathaySecuritiesImporter


def main():
    """Run example import."""
    
    # Define your importers with their respective accounts
    importers = [
        # Banks
        CathaybankImporter('Assets:CathayBank:Checking'),
        FirstBankImporter('Assets:FirstBank:Savings'),
        ESunBankImporter('Assets:ESun:Checking'),
        
        # Credit Cards
        CathayCardImporter(
            account='Liabilities:CathayCard',
            expenses_account='Expenses:Unknown'
        ),
        CubCardImporter(
            account='Liabilities:CTBC:Card',
            expenses_account='Expenses:Unknown'
        ),
        
        # Securities
        FubonSecuritiesImporter(
            account='Assets:Fubon:Securities',
            cash_account='Assets:Fubon:Cash',
            fees_account='Expenses:Fees:Securities'
        ),
        CathaySecuritiesImporter(
            account='Assets:Cathay:Securities',
            cash_account='Assets:Cathay:Cash',
            fees_account='Expenses:Fees:Securities'
        ),
    ]
    
    # Directory containing CSV files to import
    data_dir = Path(__file__).parent / 'sample_data'
    
    if not data_dir.exists():
        print(f"Sample data directory not found: {data_dir}")
        print("Please create sample CSV files in examples/sample_data/")
        return 1
    
    # Extract transactions
    print(f"Scanning {data_dir} for importable files...")
    entries, errors, _ = extract(importers, [data_dir])
    
    # Print results
    print(f"\nExtracted {len(entries)} transactions")
    if errors:
        print(f"Encountered {len(errors)} errors:")
        for error in errors:
            print(f"  - {error}")
    
    # Print some sample transactions
    if entries:
        print("\nSample transactions:")
        for entry in entries[:5]:  # Show first 5
            print(f"  {entry.date} | {entry.narration}")
    
    # Optionally write to a file
    output_file = Path(__file__).parent / 'output.beancount'
    with open(output_file, 'w', encoding='utf-8') as f:
        for entry in entries:
            from beancount.parser import printer
            f.write(printer.format_entry(entry))
            f.write('\n')
    
    print(f"\nTransactions written to {output_file}")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
