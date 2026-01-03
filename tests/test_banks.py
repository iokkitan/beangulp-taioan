"""Tests for Cathay United Bank importer."""

from datetime import date
from decimal import Decimal

import pytest

from beangulp_taioan.banks.cathay import CathaybankImporter


@pytest.fixture
def sample_csv(tmp_path):
    """Create a sample CSV file for testing."""
    csv_content = """交易日期,摘要說明,支出,收入,餘額
2024/01/05,ATM提款,5000,,45000
2024/01/08,薪資轉帳,,50000,95000
2024/01/10,超商消費,150,,94850
"""
    csv_file = tmp_path / "cathay_sample.csv"
    csv_file.write_text(csv_content, encoding="utf-8")
    return csv_file


class TestCathaybankImporter:
    """Tests for CathaybankImporter."""

    def test_identify_valid_file(self, sample_csv):
        """Test that importer identifies valid Cathay Bank CSV."""
        importer = CathaybankImporter("Assets:CathayBank:Checking")
        assert importer.identify(sample_csv) is True

    def test_identify_invalid_file(self, tmp_path):
        """Test that importer rejects invalid CSV."""
        invalid_csv = tmp_path / "invalid.csv"
        invalid_csv.write_text("wrong,headers\n1,2\n", encoding="utf-8")

        importer = CathaybankImporter("Assets:CathayBank:Checking")
        assert importer.identify(invalid_csv) is False

    def test_extract_transactions(self, sample_csv):
        """Test extracting transactions from CSV."""
        importer = CathaybankImporter("Assets:CathayBank:Checking")
        entries = importer.extract(sample_csv)

        # Should have 3 transactions
        assert len(entries) == 3

        # Check first transaction (ATM withdrawal)
        txn = entries[0]
        assert txn.date == date(2024, 1, 5)
        assert "ATM提款" in txn.narration
        assert len(txn.postings) == 2
        assert txn.postings[0].units.number == Decimal("-5000")
        assert txn.postings[1].account == "Expenses:Unknown"
        assert txn.postings[1].units.number == Decimal("5000")

        # Check second transaction (salary)
        txn = entries[1]
        assert txn.date == date(2024, 1, 8)
        assert len(txn.postings) == 2
        assert txn.postings[0].units.number == Decimal("50000")
        assert txn.postings[1].account == "Income:Unknown"
        assert txn.postings[1].units.number == Decimal("-50000")

    def test_filename_generation(self, sample_csv):
        """Test filename generation."""
        importer = CathaybankImporter("Assets:CathayBank:Checking")
        filename = importer.filename(sample_csv)
        assert filename.startswith("cathaybank.")
