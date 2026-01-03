"""Fubon Securities (富邦證券) importer."""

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


class FubonSecuritiesImporter(Importer, TaiwanImporterMixin):
    """Importer for Fubon Securities CSV exports.
    
    Expected CSV format:
    交易日期,股票代號,股票名稱,買賣別,成交價,成交股數,成交金額,手續費,交易稅,淨收付金額
    """
    
    def __init__(self, account: str, cash_account: str, fees_account: str = "Expenses:Fees:Securities"):
        """Initialize the importer.
        
        Args:
            account: The securities account (e.g., 'Assets:Fubon:Securities')
            cash_account: The cash settlement account (e.g., 'Assets:Fubon:Cash')
            fees_account: The account for fees and taxes
        """
        self.account = account
        self.cash_account = cash_account
        self.fees_account = fees_account
        self.currency = "TWD"
    
    def identify(self, filepath) -> bool:
        """Identify if the file is a Fubon Securities export."""
        if not filepath.name.endswith('.csv'):
            return False
        
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
                return '股票代號' in header and '買賣別' in header and '成交金額' in header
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
                
                # Get stock info
                ticker = row['股票代號']
                stock_name = row['股票名稱']
                trade_type = row['買賣別']  # 買進 or 賣出
                
                # Parse amounts
                price = parse_taiwan_amount(row['成交價'])
                shares = parse_taiwan_amount(row['成交股數'])
                total = parse_taiwan_amount(row['成交金額'])
                fee = parse_taiwan_amount(row['手續費'])
                tax = parse_taiwan_amount(row['交易稅'])
                net = parse_taiwan_amount(row['淨收付金額'])
                
                if shares == 0:
                    continue
                
                # Create transaction
                meta = data.new_metadata(filepath.name, 0)
                meta['ticker'] = ticker
                
                narration = f"{trade_type} {stock_name} ({ticker})"
                
                postings = []
                
                if trade_type == '買進':
                    # Buy: debit securities, credit cash
                    postings.append(
                        make_posting(
                            f"{self.account}:{ticker}",
                            amount.Amount(shares, ticker),
                            cost=data.Cost(price, self.currency, None, None)
                        )
                    )
                    postings.append(
                        make_posting(
                            self.cash_account,
                            amount.Amount(-net, self.currency)
                        )
                    )
                elif trade_type == '賣出':
                    # Sell: credit securities, debit cash
                    postings.append(
                        make_posting(
                            f"{self.account}:{ticker}",
                            amount.Amount(-shares, ticker),
                            price=amount.Amount(price, self.currency)
                        )
                    )
                    postings.append(
                        make_posting(
                            self.cash_account,
                            amount.Amount(net, self.currency)
                        )
                    )
                
                # Add fees
                if fee + tax > 0:
                    postings.append(
                        make_posting(
                            self.fees_account,
                            amount.Amount(fee + tax, self.currency)
                        )
                    )
                
                txn = data.Transaction(
                    meta=meta,
                    date=txn_date.date(),
                    flag='*',
                    payee="Fubon Securities",
                    narration=narration,
                    tags=set(),
                    links=set(),
                    postings=postings
                )
                entries.append(txn)
        
        return entries
    
    def filename(self, filepath):
        """Generate a unique filename for the imported file."""
        return f'fubon-securities.{filepath.name}'
