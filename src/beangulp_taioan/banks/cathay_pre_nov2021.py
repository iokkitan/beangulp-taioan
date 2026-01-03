"""Importer for Cathay United Bank (國泰世華銀行) statements (Pre-November 2021 format)."""

import os
import re
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Optional

import pdfplumber
from beancount.core import amount, data
from beangulp import Importer

from beangulp_taioan.common import (
    TaiwanImporterMixin,
    clean_description,
    make_posting,
    parse_taiwan_amount,
)


class CathayBankPreNov2021Importer(TaiwanImporterMixin, Importer):
    """Importer for Cathay United Bank (國泰世華銀行) statements (Pre-November 2021 format)."""

    def __init__(
        self,
        account: str,
        expenses_account: str = "Expenses:Unknown",
        income_account: str = "Income:Unknown",
        currency: str = "TWD",
    ):
        """Initialize the importer.

        Args:
            account: The Beancount account to use (e.g., 'Assets:Cathay:Checking')
            expenses_account: Default expenses account for categorization
            income_account: Default income account for categorization
            currency: Currency code (default: TWD)
        """
        self._account = account
        self.expenses_account = expenses_account
        self.income_account = income_account
        self.currency = currency

    def identify(self, filepath: str) -> bool:
        """Identify if the file is a Cathay Bank Pre-Nov 2021 PDF statement."""
        if not str(filepath).lower().endswith(".pdf"):
            return False

        try:
            with pdfplumber.open(filepath) as pdf:
                if not pdf.pages:
                    return False
                text = pdf.pages[0].extract_text() or ""
                # Look for Cathay Bank markers
                return "國泰世華銀行" in text and "KOKO" in text
        except Exception:
            return False

    def extract(
        self, filepath: str, existing: Optional[List[data.Entry]] = None
    ) -> List[data.Entry]:
        """Extract transactions from the PDF file."""
        entries = []

        with pdfplumber.open(filepath) as pdf:
            # Extract statement date for balance assertion
            first_page_text = pdf.pages[0].extract_text() or ""
            statement_date = self._extract_statement_date(first_page_text)

            for page in pdf.pages:
                tables = page.extract_tables()
                for table in tables:
                    if not table:
                        continue

                    for row in table:
                        if not row or len(row) < 6:
                            continue

                        date_str = row[0].strip() if row[0] else ""
                        # Skip header or empty date or balance rows
                        if not date_str or "日期" in date_str or "結存" in date_str:
                            continue

                        # Parse date (YYYYMMDD)
                        try:
                            txn_date = datetime.strptime(date_str, "%Y%m%d")
                        except ValueError:
                            continue

                        trans_type = row[1].strip() if row[1] else ""
                        withdrawal_str = row[3].strip() if row[3] else "0"
                        deposit_str = row[4].strip() if row[4] else "0"
                        notes = row[6].strip() if len(row) > 6 and row[6] else ""

                        amt = parse_taiwan_amount(deposit_str) - parse_taiwan_amount(withdrawal_str)
                        if amt == 0:
                            continue

                        description = clean_description(f"{trans_type} {notes}")

                        meta = data.new_metadata(os.path.basename(filepath), 0)

                        # Determine balancing account
                        balancing_account = (
                            self.income_account if amt > 0 else self.expenses_account
                        )

                        txn = data.Transaction(
                            meta=meta,
                            date=txn_date.date(),
                            flag="*",
                            payee=None,
                            narration=description,
                            tags=set(),
                            links=set(),
                            postings=[
                                make_posting(
                                    self.account(filepath), amount.Amount(amt, self.currency)
                                ),
                                make_posting(balancing_account, amount.Amount(-amt, self.currency)),
                            ],
                        )
                        entries.append(txn)

            # Add balance assertion
            last_balance = self._extract_last_balance(pdf)
            if last_balance is not None and statement_date:
                balance_date = statement_date.date() + timedelta(days=1)
                entries.append(
                    data.Balance(
                        meta=data.new_metadata(os.path.basename(filepath), 0),
                        date=balance_date,
                        account=self.account(filepath),
                        amount=amount.Amount(last_balance, self.currency),
                        tolerance=None,
                        diff_amount=None,
                    )
                )

        return entries

    def _extract_statement_date(self, text: str) -> Optional[datetime]:
        """Extract the statement end date from the text."""
        # Format: 帳單期間：106年3月1日~106年3月31日
        match = re.search(r"帳單期間[：:]\s*\d+年\d+月\d+日~(\d+)年(\d+)月(\d+)日", text)
        if match:
            roc_year, month, day = map(int, match.groups())
            return datetime(roc_year + 1911, month, day)
        return None

    def _extract_last_balance(self, pdf) -> Optional[Decimal]:
        """Extract the last balance found in the transaction tables."""
        last_balance = None
        for page in reversed(pdf.pages):
            tables = page.extract_tables()
            for table in reversed(tables):
                if not table:
                    continue
                for row in reversed(table):
                    if len(row) >= 6 and row[5]:
                        try:
                            return parse_taiwan_amount(row[5])
                        except Exception:
                            continue
        return None

    def filename(self, filepath: str) -> str:
        """Generate a unique filename for the imported file."""
        return f"cathay_pre_nov2021.{os.path.basename(filepath)}"
