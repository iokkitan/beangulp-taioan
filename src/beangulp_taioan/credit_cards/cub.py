"""CTBC Bank (中國信託) credit card importer."""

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


class CubCardImporter(Importer, TaiwanImporterMixin):
    """Importer for CTBC (中國信託) credit card CSV exports.
    
    Expected CSV format:
    卡號末四碼,交易日期,帳單日期,交易說明,新台幣金額,外幣代碼,外幣金額
    """
    
    def __init__(self, account: str, expenses_account: str = "Expenses:Unknown"):
        """Initialize the importer.
        
        Args:
            account: The credit card liability account (e.g., 'Liabilities:CTBC:Card')
            expenses_account: Default expenses account for categorization
        """
        self.account = account
        self.expenses_account = expenses_account
        self.currency = "TWD"
    
    def identify(self, filepath) -> bool:
        """Identify if the file is a CTBC credit card export."""
        if not filepath.name.endswith('.csv'):
            return False
        
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
                return '卡號末四碼' in header and '交易說明' in header and '新台幣金額' in header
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
                
                # Parse amount
                amt = parse_taiwan_amount(row['新台幣金額'])
                if amt == 0:
                    continue
                
                # Get description/payee
                desc = clean_description(row['交易說明'])
                
                # Create transaction
                meta = data.new_metadata(filepath.name, 0)
                
                # Add statement date if available
                if '帳單日期' in row and row['帳單日期']:
                    stmt_date = parse_taiwan_date(row['帳單日期'])
                    meta['statement_date'] = stmt_date.date()
                
                # Handle foreign currency if present
                if row.get('外幣代碼') and row.get('外幣金額'):
                    foreign_currency = row['外幣代碼']
                    foreign_amt = parse_taiwan_amount(row['外幣金額'])
                    meta['foreign_currency'] = foreign_currency
                    meta['foreign_amount'] = str(foreign_amt)
                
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
        return f'ctbc-card.{filepath.name}'
