"""Tests for Cathay United Bank (Nov 2021+) PDF importer."""

import os
from datetime import date
from decimal import Decimal

import pytest
from beancount.core import data

from beangulp_taioan.banks.cathay import CathayBankImporter


@pytest.fixture
def sample_pdf_path():
    """Return the path to the sample PDF file."""
    return os.path.join(os.path.dirname(__file__), "..", "examples", "sample_data", "202210.pdf")


class TestCathayBankImporter:
    """Tests for CathayBankImporter."""

    def test_identify_valid_file(self, sample_pdf_path):
        """Test that importer identifies valid Cathay Bank PDF."""
        importer = CathayBankImporter("Assets:Bank:Cathay:Checking")
        assert importer.identify(sample_pdf_path) is True

    def test_identify_invalid_file(self, tmp_path):
        """Test that importer rejects invalid files."""
        invalid_file = tmp_path / "invalid.txt"
        invalid_file.write_text("not a pdf")

        importer = CathayBankImporter("Assets:Bank:Cathay:Checking")
        assert importer.identify(str(invalid_file)) is False

    def test_extract_transactions(self, sample_pdf_path):
        """Test extracting transactions from PDF."""
        importer = CathayBankImporter("Assets:Bank:Cathay:Checking")
        entries = importer.extract(sample_pdf_path)

        # Expected: 4 transactions and 1 balance entry
        transactions = [e for e in entries if isinstance(e, data.Transaction)]
        balances = [e for e in entries if isinstance(e, data.Balance)]

        assert len(transactions) == 4
        assert len(balances) == 1

        # Check first transaction (2022/10/03 信用卡款 +300)
        txn = transactions[0]
        assert txn.date == date(2022, 10, 3)
        assert "信用卡款" in txn.narration
        assert txn.postings[0].units.number == Decimal("300")
        assert txn.postings[1].account == "Income:Unknown"

        # Check fourth transaction (2022/10/20 電子轉出 -1,220,000)
        txn = transactions[3]
        assert txn.date == date(2022, 10, 20)
        assert "電子轉出" in txn.narration
        assert txn.postings[0].units.number == Decimal("-1220000")
        assert txn.postings[1].account == "Expenses:Unknown"

        # Check balance entry
        bal = balances[0]
        assert bal.date == date(2022, 11, 1)
        assert bal.amount.number == Decimal("1788")

    def test_filename_generation(self, sample_pdf_path):
        """Test filename generation."""
        importer = CathayBankImporter("Assets:Bank:Cathay:Checking")
        filename = importer.filename(sample_pdf_path)
        assert filename == "cathay.202210.pdf"
