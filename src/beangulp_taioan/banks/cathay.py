"""Importer for Cathay United Bank (國泰世華銀行) statements (Nov 2021+ format).

This importer processes PDF bank statements from Cathay United Bank using the
newer format introduced around November 2021 and generates Beancount
transaction entries.
"""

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


class CathayBankImporter(TaiwanImporterMixin, Importer):
    """Importer for Cathay United Bank (國泰世華銀行) Nov 2021+ format."""

    def __init__(
        self,
        account: str,
        currency: str = "TWD",
        expenses_account: str = "Expenses:Unknown",
        income_account: str = "Income:Unknown",
    ):
        """Initialize the Cathay Bank importer.

        Args:
            account: The Beancount account for this bank
                    (e.g., "Assets:Bank:Cathay:Checking")
            currency: Currency code (default: TWD)
            expenses_account: Default expenses account
            income_account: Default income account
        """
        self._account = account
        self.currency = currency
        self.expenses_account = expenses_account
        self.income_account = income_account

    def identify(self, filepath: str) -> bool:
        """Check if this PDF is from Cathay United Bank (Nov 2021+ format)."""
        if not str(filepath).lower().endswith(".pdf"):
            return False

        try:
            with pdfplumber.open(filepath) as pdf:
                if not pdf.pages:
                    return False

                # Extract text from first page
                first_page = pdf.pages[0]
                text = first_page.extract_text()

                if not text:
                    return False

                # Look for Cathay Bank markers specific to new format
                has_bank_name = "國泰世華銀行綜合月對帳單" in text
                has_date_format = bool(
                    re.search(r"\d{4}/\d{2}/\d{2}\s*~\s*\d{4}/\d{2}/\d{2}", text)
                )

                return has_bank_name and has_date_format

        except Exception:
            return False

    def extract(
        self, filepath: str, existing: Optional[List[data.Entry]] = None
    ) -> List[data.Entry]:
        """Parse PDF and return beancount entries."""
        entries = []

        try:
            with pdfplumber.open(filepath) as pdf:
                # Extract statement date and account info from first page
                first_page = pdf.pages[0]
                text = first_page.extract_text() or ""

                statement_date = self._extract_statement_date(text)

                # Extract transactions from all pages using layout=True
                all_text = ""
                for page in pdf.pages:
                    all_text += (page.extract_text(layout=True) or "") + "\n"

                # Extract closing balance (last balance in transaction list)
                closing_balance = self._extract_closing_balance(all_text)

                # Add balance assertion (one day after statement date)
                if statement_date and closing_balance is not None:
                    balance_date = statement_date.date() + timedelta(days=1)

                    balance_entry = data.Balance(
                        meta=data.new_metadata(os.path.basename(filepath), 0),
                        date=balance_date,
                        account=self.account(filepath),
                        amount=amount.Amount(closing_balance, self.currency),
                        tolerance=None,
                        diff_amount=None,
                    )
                    entries.append(balance_entry)

                # Parse TWD transactions
                twd_transactions = self._extract_twd_transactions(
                    all_text, statement_date, filepath
                )
                entries.extend(twd_transactions)

                # Parse USD transactions (if any)
                usd_transactions = self._extract_usd_transactions(all_text, statement_date)
                entries.extend(usd_transactions)

        except Exception:
            # Log error but don't crash
            pass

        return entries

    def filename(self, filepath: str) -> str:
        """Generate a unique filename for the imported file."""
        return f"cathay.{os.path.basename(filepath)}"

    def _extract_statement_date(self, text: str) -> Optional[datetime]:
        """Extract the statement date from PDF text."""
        # Format: "2022/10/01 ~ 2022/10/31"
        # Extract the end date from the period
        pattern = r"(\d{4})/(\d{2})/(\d{2})\s*~\s*(\d{4})/(\d{2})/(\d{2})"
        match = re.search(pattern, text)
        if match:
            # Use the end date
            year = int(match.group(4))
            month = int(match.group(5))
            day = int(match.group(6))
            try:
                return datetime(year, month, day)
            except ValueError:
                pass

        return None

    def _extract_closing_balance(self, text: str) -> Optional[Decimal]:
        """Extract the closing balance from the statement."""
        # Find TWD account section
        twd_section_pattern = (
            r"活期存款.*?帳號\s+(\d+\*+\d+).*?"
            r"日期\s+交易說明\s+幣別\s+提出\s+存入\s+餘額"
            r"(.*?)(?=外匯活期存款|$)"
        )
        twd_match = re.search(twd_section_pattern, text, re.DOTALL)

        if not twd_match:
            return None

        twd_transactions_text = twd_match.group(2)

        # Pre-process: Fix line breaks within comma-separated numbers
        twd_transactions_text = re.sub(r"(\d),\s*\n\s*(\d)", r"\1,\2", twd_transactions_text)

        # Parse transaction lines and extract the last balance
        line_pattern = r"(\d{4}/\d{2}/\d{2})\s+(\S+.*?)\s+TWD(\s+.*)"
        last_balance = None

        for match in re.finditer(line_pattern, twd_transactions_text):
            amounts_str = match.group(3)
            numbers = re.findall(r"\d{1,3}(?:,\d{3})*(?:\.\d+)?", amounts_str)

            if numbers:
                # The rightmost number is the balance
                last_balance = parse_taiwan_amount(numbers[-1])

        return last_balance

    def _extract_twd_transactions(
        self, text: str, statement_date: Optional[datetime], filepath: str
    ) -> List[data.Transaction]:
        """Extract TWD transactions from the statement text."""
        transactions = []

        # Find the TWD account section
        twd_section_pattern = (
            r"活期存款.*?帳號\s+(\d+\*+\d+).*?"
            r"日期\s+交易說明\s+幣別\s+提出\s+存入\s+餘額"
            r"(.*?)(?=外匯活期存款|$)"
        )
        twd_match = re.search(twd_section_pattern, text, re.DOTALL)

        if not twd_match:
            return transactions

        twd_transactions_text = twd_match.group(2)

        # Parse transaction lines
        line_pattern = r"(\d{4}/\d{2}/\d{2})\s+(\S+.*?)\s+TWD(\s+.*)"

        for match in re.finditer(line_pattern, twd_transactions_text):
            date_str = match.group(1)
            description = match.group(2).strip()
            amounts_str = match.group(3)

            # Find all numbers and their positions in amounts_str
            numbers_with_pos = []
            for m in re.finditer(r"\d{1,3}(?:,\d{3})*(?:\.\d+)?", amounts_str):
                numbers_with_pos.append((m.group(), m.start()))

            if not numbers_with_pos:
                continue

            withdrawal_str = None
            deposit_str = None

            # The last number is always the balance
            # We look at the positions of other numbers to determine if they are withdrawals or deposits
            # Based on layout=True analysis:
            # Withdrawal column starts around offset 5 from TWD
            # Deposit column starts around offset 17 from TWD
            # Balance column starts around offset 33 from TWD
            for num, pos in numbers_with_pos[:-1]:
                if pos < 12:
                    withdrawal_str = num
                elif 12 <= pos < 28:
                    deposit_str = num

            # Parse date
            try:
                trans_date = datetime.strptime(date_str, "%Y/%m/%d")
            except ValueError:
                continue

            # Parse amounts
            withdrawal = parse_taiwan_amount(withdrawal_str) if withdrawal_str else Decimal(0)
            deposit = parse_taiwan_amount(deposit_str) if deposit_str else Decimal(0)

            amt = deposit - withdrawal
            if amt == 0:
                continue

            txn = self._create_transaction(
                trans_date,
                description,
                amt,
                statement_date,
                self.currency,
                filepath,
            )

            if txn:
                transactions.append(txn)

        return transactions

    def _extract_usd_transactions(
        self, text: str, statement_date: Optional[datetime]
    ) -> List[data.Transaction]:
        """Extract USD transactions from the statement text."""
        return []

    def _create_transaction(
        self,
        date: datetime,
        description: str,
        amt: Decimal,
        statement_date: Optional[datetime],
        currency: str,
        filepath: str,
    ) -> Optional[data.Transaction]:
        """Create a Beancount transaction entry."""
        if not description:
            description = "(未提供說明)"

        narration = clean_description(description)
        meta = data.new_metadata(os.path.basename(filepath), 0)
        if description != narration:
            meta["original_description"] = description

        # Determine balancing account
        balancing_account = self.income_account if amt > 0 else self.expenses_account

        txn = data.Transaction(
            meta=meta,
            date=date.date(),
            flag="*",
            payee=None,
            narration=narration,
            tags=set(),
            links=set(),
            postings=[
                make_posting(self.account(filepath), amount.Amount(amt, currency)),
                make_posting(balancing_account, amount.Amount(-amt, currency)),
            ],
        )
        return txn
