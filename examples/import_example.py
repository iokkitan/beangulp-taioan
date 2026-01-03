"""Example usage of beangulp-taioan importers.

This script demonstrates how to use the beangulp CLI with Taiwanese importers.
Run this script with 'extract' to process files:
    python examples/import_example.py extract examples/sample_data/
"""

import sys
from pathlib import Path

import beangulp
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
        # CathayCardImporter(account="Liabilities:CathayCard", expenses_account="Expenses:Unknown"),
        # CubCardImporter(account="Liabilities:CTBC:Card", expenses_account="Expenses:Unknown"),
        # Securities
        # FubonSecuritiesImporter(
        #     account="Assets:Fubon:Securities",
        #     cash_account="Assets:Fubon:Cash",
        #     fees_account="Expenses:Fees:Securities",
        # ),
        CathaySecuritiesImporter(
            account="Assets:Cathay:Securities",
            cash_account="Assets:Cathay:Cash",
            fees_account="Expenses:Fees:Securities",
        ),
    ]


if __name__ == "__main__":
    # Use beangulp's Ingest class which provides extract, identify, etc.
    ingest = beangulp.Ingest(get_importers())
    ingest()
