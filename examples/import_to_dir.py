"""Example usage of beangulp-taioan importers to write to a directory.

This script demonstrates how to extract transactions into individual files
in a specified directory.
"""

import argparse
import os
import sys
from pathlib import Path
from beancount.parser import printer
from beangulp_taioan.banks import (
    CathayBankImporter,
    CathayBankPreNov2021Importer,
    FirstBankImporter,
    ESunBankImporter,
)
from beangulp_taioan.credit_cards import CathayCardImporter, CubCardImporter
from beangulp_taioan.securities import FubonSecuritiesImporter, CathaySecuritiesImporter


def get_importers():
    """Define and return the list of importers."""
    return [
        # Banks
        CathayBankImporter("Assets:CathayBank:Checking"),
        CathayBankPreNov2021Importer("Assets:CathayBank:Checking"),
        FirstBankImporter("Assets:FirstBank:Savings"),
        ESunBankImporter("Assets:ESun:Checking"),
        # Credit Cards
        CathayCardImporter(account="Liabilities:CathayCard", expenses_account="Expenses:Unknown"),
        CubCardImporter(account="Liabilities:CTBC:Card", expenses_account="Expenses:Unknown"),
        # Securities
        FubonSecuritiesImporter(
            account="Assets:Fubon:Securities",
            cash_account="Assets:Fubon:Cash",
            fees_account="Expenses:Fees:Securities",
        ),
        CathaySecuritiesImporter(
            account="Assets:Cathay:Securities",
            cash_account="Assets:Cathay:Cash",
            fees_account="Expenses:Fees:Securities",
        ),
    ]


def main():
    parser = argparse.ArgumentParser(description="Import files to a directory.")
    parser.add_argument("input_dir", type=Path, help="Directory containing files to import")
    parser.add_argument("output_dir", type=Path, help="Directory to save generated beancount files")
    args = parser.parse_args()

    if not args.input_dir.is_dir():
        print(f"Error: {args.input_dir} is not a directory")
        sys.exit(1)

    args.output_dir.mkdir(parents=True, exist_ok=True)

    importers = get_importers()

    for filepath in args.input_dir.rglob("*"):
        if filepath.is_dir() or filepath.name.startswith("."):
            continue

        for importer in importers:
            if importer.identify(str(filepath)):
                print(f"Importing {filepath} using {importer.__class__.__name__}...")
                try:
                    entries = importer.extract(str(filepath))
                    if entries:
                        # Maintain directory structure in output
                        relative_path = filepath.relative_to(args.input_dir)
                        output_file = args.output_dir / relative_path.with_suffix(".beancount")
                        output_file.parent.mkdir(parents=True, exist_ok=True)

                        with open(output_file, "w", encoding="utf-8") as f:
                            printer.print_entries(entries, file=f)
                        print(f"  Saved to {output_file}")
                    else:
                        print(f"  No entries extracted from {filepath.name}")
                except Exception as e:
                    print(f"  Error extracting {filepath.name}: {e}")
                break
        else:
            # Only print if it's not a known non-importable file like README.md
            if filepath.name != "README.md":
                print(f"Skipping {filepath.name} (no matching importer)")


if __name__ == "__main__":
    main()
