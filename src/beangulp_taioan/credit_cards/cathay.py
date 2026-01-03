"""Cathay United Bank credit card importer."""

import csv
from datetime import datetime
from typing import List

from beancount.core import amount, data
from beancount.core.number import D
from beangulp import Importer

from beangulp_taioan.common import (
    parse_taiwan_date, parse_taiwan_amount, clean_description,
    make_posting, TaiwanImporterMixin
)


class CathayCardImporter(Importer, TaiwanImporterMixin):
    """Importer for Cathay United Bank credit card CSV exports.
    
    Expected CSV format:
    交易日期,記帳日期,消費地點,消費金額,交易幣別
    """
    
    def __init__(self, account: str, expenses_account: str = "Expenses:Unknown"):
        """Initialize the importer.
        
        Args:
            account: The credit card liability account (e.g., 'Liabilities:CathayCard')
            expenses_account: Default expenses account for categorization
        """
        self.account = account
        self.expenses_account = expenses_account
        self.currency = "TWD"
    
    def identify(self, filepath) -> bool:
        """Identify if the file is a Cathay credit card export."""
        if not filepath.name.endswith('.csv'):
            return False
        
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
                return '交易日期' in header and '消費地點' in header and '消費金額' in header
            except StopIteration:
                return False
    
    def extract(self, filepath, existing=None):
        """Extract transactions from the file."""
        entries = []
        
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                # Parse date (use transaction date)
                txn_date = parse_taiwan_date(row['交易日期'])
                
                # Parse amount (credit card charges are negative)
                amt = parse_taiwan_amount(row['消費金額'])
                if amt == 0:
                    continue
                
                # Get merchant/payee
                payee = self.normalize_payee(row['消費地點'])
                
                # Create transaction
                meta = data.new_metadata(filepath.name, 0)
                
                # Add posting date if available
                if '記帳日期' in row and row['記帳日期']:
                    posting_date = parse_taiwan_date(row['記帳日期'])
                    meta['posting_date'] = posting_date.date()
                
                txn = data.Transaction(
                    meta=meta,
                    date=txn_date.date(),
                    flag='*',
                    payee=payee,
                    narration="",
                    tags=set(),
                    links=set(),
                    postings=[
                        make_posting(
                            self.account,
                            amount.Amount(-amt, self.currency)
                        ),
                        make_posting(
                            self.expenses_account,
                            amount.Amount(amt, self.currency)
                        ),
                    ]
                )
                entries.append(txn)
        
        return entries
    
    def filename(self, filepath):
        """Generate a unique filename for the imported file."""
        return f'cathay-card.{filepath.name}'
