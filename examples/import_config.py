"""Configuration example for beangulp-taioan.

This file shows how to configure importers for use with beangulp.
Run this script directly to use the beangulp CLI:
    python examples/import_config.py extract path/to/downloads/
"""

import beangulp
from beangulp_taioan.banks import CathayBankImporter, FirstBankImporter, ESunBankImporter
from beangulp_taioan.credit_cards import CathayCardImporter, CubCardImporter
from beangulp_taioan.securities import FubonSecuritiesImporter, CathaySecuritiesImporter


# Configure your importers
IMPORTERS = [
    # Bank accounts
    CathayBankImporter(account="Assets:TW:CathayBank:Checking", currency="TWD"),
    FirstBankImporter(account="Assets:TW:FirstBank:Savings", currency="TWD"),
    ESunBankImporter(account="Assets:TW:ESun:Checking", currency="TWD"),
    # Credit cards
    CathayCardImporter(account="Liabilities:TW:CathayCard", expenses_account="Expenses:Unknown"),
    CubCardImporter(account="Liabilities:TW:CTBC:Card", expenses_account="Expenses:Unknown"),
    # Securities/Brokers
    FubonSecuritiesImporter(
        account="Assets:TW:Fubon:Securities",
        cash_account="Assets:TW:Fubon:Cash",
        fees_account="Expenses:Fees:Securities",
    ),
    CathaySecuritiesImporter(
        account="Assets:TW:Cathay:Securities",
        cash_account="Assets:TW:Cathay:Cash",
        fees_account="Expenses:Fees:Securities",
    ),
]


if __name__ == "__main__":
    ingest = beangulp.Ingest(IMPORTERS)
    ingest()
