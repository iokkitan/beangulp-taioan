"""Cathay Securities (國泰證券) importer."""

import csv
import os

from beancount.core import amount, data
from beangulp import Importer

from beangulp_taioan.common import (
    TaiwanImporterMixin,
    make_posting,
    parse_taiwan_amount,
    parse_taiwan_date,
)


class CathaySecuritiesImporter(TaiwanImporterMixin, Importer):
    """Importer for Cathay Securities CSV exports.

    Expected CSV format:
    日期,代碼,名稱,交易別,價格,數量,金額,費用,稅,淨額
    """

    def __init__(
        self, account: str, cash_account: str, fees_account: str = "Expenses:Fees:Securities"
    ):
        """Initialize the importer.

        Args:
            account: The securities account (e.g., 'Assets:Cathay:Securities')
            cash_account: The cash settlement account (e.g., 'Assets:Cathay:Cash')
            fees_account: The account for fees and taxes
        """
        self._account = account
        self.cash_account = cash_account
        self.fees_account = fees_account
        self.currency = "TWD"

    def identify(self, filepath) -> bool:
        """Identify if the file is a Cathay Securities export."""
        if not str(filepath).endswith(".csv"):
            return False

        with open(filepath, "r", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
                return "代碼" in header and "交易別" in header and "數量" in header
            except StopIteration:
                return False

    def extract(self, filepath, existing=None):
        """Extract transactions from the file."""
        entries = []

        with open(filepath, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)

            for row in reader:
                # Parse date
                txn_date = parse_taiwan_date(row["日期"])

                # Get stock info
                ticker = row["代碼"]
                stock_name = row["名稱"]
                trade_type = row["交易別"]  # 買 or 賣

                # Parse amounts
                price = parse_taiwan_amount(row["價格"])
                shares = parse_taiwan_amount(row["數量"])
                total = parse_taiwan_amount(row["金額"])
                fee = parse_taiwan_amount(row["費用"])
                tax = parse_taiwan_amount(row["稅"])
                net = parse_taiwan_amount(row["淨額"])

                if shares == 0:
                    continue

                # Create transaction
                meta = data.new_metadata(os.path.basename(str(filepath)), 0)
                meta["ticker"] = ticker

                narration = f"{trade_type} {stock_name} ({ticker})"

                postings = []

                if trade_type == "買":
                    # Buy
                    postings.append(
                        make_posting(
                            f"{self.account(filepath)}:{ticker}",
                            amount.Amount(shares, ticker),
                            cost=data.Cost(price, self.currency, None, None),
                        )
                    )
                    postings.append(
                        make_posting(self.cash_account, amount.Amount(-net, self.currency))
                    )
                elif trade_type == "賣":
                    # Sell
                    postings.append(
                        make_posting(
                            f"{self.account(filepath)}:{ticker}",
                            amount.Amount(-shares, ticker),
                            price=amount.Amount(price, self.currency),
                        )
                    )
                    postings.append(
                        make_posting(self.cash_account, amount.Amount(net, self.currency))
                    )

                # Add fees
                if fee + tax > 0:
                    postings.append(
                        make_posting(self.fees_account, amount.Amount(fee + tax, self.currency))
                    )

                txn = data.Transaction(
                    meta=meta,
                    date=txn_date.date(),
                    flag="*",
                    payee="Cathay Securities",
                    narration=narration,
                    tags=set(),
                    links=set(),
                    postings=postings,
                )
                entries.append(txn)

        return entries

    def filename(self, filepath):
        """Generate a unique filename for the imported file."""
        return f"cathay-securities.{os.path.basename(str(filepath))}"
