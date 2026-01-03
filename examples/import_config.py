"""Configuration example for beangulp-taioan.

This file shows how to configure importers for use with the beangulp CLI.
Save this as 'import_config.py' and use it with:
    bean-extract import_config.py path/to/downloads/
"""

from beangulp_taioan.banks import CathaybankImporter, FirstBankImporter, ESunBankImporter
from beangulp_taioan.credit_cards import CathayCardImporter, CubCardImporter
from beangulp_taioan.securities import FubonSecuritiesImporter, CathaySecuritiesImporter


# Configure your importers
CONFIG = [
    # Bank accounts
    CathaybankImporter(
        account='Assets:TW:CathayBank:Checking',
        currency='TWD'
    ),
    
    FirstBankImporter(
        account='Assets:TW:FirstBank:Savings',
        currency='TWD'
    ),
    
    ESunBankImporter(
        account='Assets:TW:ESun:Checking',
        currency='TWD'
    ),
    
    # Credit cards
    CathayCardImporter(
        account='Liabilities:TW:CathayCard',
        expenses_account='Expenses:Unknown'
    ),
    
    CubCardImporter(
        account='Liabilities:TW:CTBC:Card',
        expenses_account='Expenses:Unknown'
    ),
    
    # Securities/Brokers
    FubonSecuritiesImporter(
        account='Assets:TW:Fubon:Securities',
        cash_account='Assets:TW:Fubon:Cash',
        fees_account='Expenses:Fees:Securities'
    ),
    
    CathaySecuritiesImporter(
        account='Assets:TW:Cathay:Securities',
        cash_account='Assets:TW:Cathay:Cash',
        fees_account='Expenses:Fees:Securities'
    ),
]
