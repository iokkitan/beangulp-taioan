"""Tests for Cathay United Bank (Pre-November 2021) PDF importer."""

import os
from datetime import date
from decimal import Decimal

import pytest
from beancount.core import data

from beangulp_taioan.banks.cathay_pre_nov2021 import CathayBankPreNov2021Importer


@pytest.fixture
def sample_pdf_path():
    """Return the path to the sample PDF file."""
    return os.path.join(os.path.dirname(__file__), "..", "examples", "sample_data", "201703.pdf")


class TestCathayBankPreNov2021Importer:
    """Tests for CathayBankPreNov2021Importer."""

    def test_identify_valid_file(self, sample_pdf_path):
        """Test that importer identifies valid Cathay Bank PDF."""
        importer = CathayBankPreNov2021Importer("Assets:Bank:Cathay:Checking")
        assert importer.identify(sample_pdf_path) is True

    def test_identify_invalid_file(self, tmp_path):
        """Test that importer rejects invalid files."""
        # Test with a non-pdf file
        invalid_file = tmp_path / "invalid.txt"
        invalid_file.write_text("not a pdf")

        importer = CathayBankPreNov2021Importer("Assets:Bank:Cathay:Checking")
        assert importer.identify(str(invalid_file)) is False

    def test_extract_transactions(self, sample_pdf_path):
        """Test extracting transactions from PDF."""
        importer = CathayBankPreNov2021Importer("Assets:Bank:Cathay:Checking")
        entries = importer.extract(sample_pdf_path)

        # Based on the previous run, we expect 8 transactions and 1 balance entry
        # Transactions:
        # 1. 2017-03-03 跨行轉入 3000.00
        # 2. 2017-03-03 跨行轉入 40000.00
        # 3. 2017-03-03 轉存定存 -20000.00
        # 4. 2017-03-03 轉存定存 -20000.00
        # 5. 2017-03-13 自行提款 0130VD8V -2000.00
        # 6. 2017-03-14 定存結清 20000.00
        # 7. 2017-03-14 定存結清 20000.00
        # 8. 2017-03-14 自行提款 0130VD8V -9000.00
        # Balance:
        # 2017-04-01 32000.00

        transactions = [e for e in entries if isinstance(e, data.Transaction)]
        balances = [e for e in entries if isinstance(e, data.Balance)]

        assert len(transactions) == 8
        assert len(balances) == 1

        # Check first transaction
        txn = transactions[0]
        assert txn.date == date(2017, 3, 3)
        assert "跨行轉入" in txn.narration
        assert len(txn.postings) == 2
        assert txn.postings[0].units.number == Decimal("3000.00")
        assert txn.postings[1].account == "Income:Unknown"
        assert txn.postings[1].units.number == Decimal("-3000.00")

        # Check a withdrawal
        txn = transactions[4]
        assert txn.date == date(2017, 3, 13)
        assert "自行提款" in txn.narration
        assert len(txn.postings) == 2
        assert txn.postings[0].units.number == Decimal("-2000.00")
        assert txn.postings[1].account == "Expenses:Unknown"
        assert txn.postings[1].units.number == Decimal("2000.00")

        # Check balance entry
        bal = balances[0]
        assert bal.date == date(2017, 4, 1)
        assert bal.amount.number == Decimal("32000.00")

    def test_filename_generation(self, sample_pdf_path):
        """Test filename generation."""
        importer = CathayBankPreNov2021Importer("Assets:Bank:Cathay:Checking")
        filename = importer.filename(sample_pdf_path)
        assert filename == "cathay_pre_nov2021.201703.pdf"
