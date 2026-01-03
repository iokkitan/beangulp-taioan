"""Cathay United Bank (國泰世華銀行) importer."""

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


class CathaybankImporter(Importer, TaiwanImporterMixin):
    """Importer for Cathay United Bank CSV exports.
    
    Expected CSV format:
    交易日期,摘要說明,支出,收入,餘額
    """
    
    def __init__(self, account: str, currency: str = "TWD"):
        """Initialize the importer.
        
        Args:
            account: The Beancount account to use (e.g., 'Assets:CathayBank:Checking')
            currency: Currency code (default: TWD)
        """
        self.account = account
        self.currency = currency
    
    def identify(self, filepath) -> bool:
        """Identify if the file is a Cathay Bank export."""
        if not filepath.name.endswith('.csv'):
            return False
        
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
                # Check for characteristic headers
                return '交易日期' in header and '摘要說明' in header
            except StopIteration:
                return False
    
    def extract(self, filepath, existing=None):
        """Extract transactions from the file."""
        entries = []
        
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                # Parse date
                txn_date = parse_taiwan_date(row['交易日期'])
                
                # Parse amounts
                debit = parse_taiwan_amount(row.get('支出', '0'))
                credit = parse_taiwan_amount(row.get('收入', '0'))
                
                # Determine amount (negative for debit, positive for credit)
                amt = credit - debit
                if amt == 0:
                    continue
                
                # Clean description
                desc = clean_description(row['摘要說明'])
                
                # Create transaction
                meta = data.new_metadata(filepath.name, 0)
                txn = data.Transaction(
                    meta=meta,
                    date=txn_date.date(),
                    flag='*',
                    payee=None,
                    narration=desc,
                    tags=set(),
                    links=set(),
                    postings=[
                        make_posting(
                            self.account,
                            amount.Amount(amt, self.currency)
                        ),
                    ]
                )
                entries.append(txn)
        
        return entries
    
    def filename(self, filepath):
        """Generate a unique filename for the imported file."""
        return f'cathaybank.{filepath.name}'
