"""Tests for credit card importers."""

import pytest
from pathlib import Path
from datetime import date
from decimal import Decimal

from beangulp_taioan.credit_cards.cathay import CathayCardImporter


@pytest.fixture
def sample_card_csv(tmp_path):
    """Create a sample credit card CSV file for testing."""
    csv_content = """交易日期,記帳日期,消費地點,消費金額,交易幣別
2024/01/03,2024/01/05,全家便利商店,120,TWD
2024/01/07,2024/01/09,誠品書店,850,TWD
"""
    csv_file = tmp_path / "cathay_card_sample.csv"
    csv_file.write_text(csv_content, encoding='utf-8')
    return csv_file


class TestCathayCardImporter:
    """Tests for CathayCardImporter."""
    
    def test_identify_valid_file(self, sample_card_csv):
        """Test that importer identifies valid Cathay Card CSV."""
        importer = CathayCardImporter('Liabilities:CathayCard')
        assert importer.identify(sample_card_csv) is True
    
    def test_extract_transactions(self, sample_card_csv):
        """Test extracting credit card transactions."""
        importer = CathayCardImporter(
            account='Liabilities:CathayCard',
            expenses_account='Expenses:Unknown'
        )
        entries = importer.extract(sample_card_csv)
        
        # Should have 2 transactions
        assert len(entries) == 2
        
        # Check first transaction
        txn = entries[0]
        assert txn.date == date(2024, 1, 3)
        assert txn.payee == '全家便利商店'
        assert len(txn.postings) == 2
        
        # Credit card posting should be negative (liability increases)
        credit_posting = [p for p in txn.postings if p.account == 'Liabilities:CathayCard'][0]
        assert credit_posting.units.number == Decimal('-120')
        
        # Expense posting should be positive
        expense_posting = [p for p in txn.postings if p.account == 'Expenses:Unknown'][0]
        assert expense_posting.units.number == Decimal('120')
    
    def test_posting_date_metadata(self, sample_card_csv):
        """Test that posting date is captured in metadata."""
        importer = CathayCardImporter('Liabilities:CathayCard')
        entries = importer.extract(sample_card_csv)
        
        # Check that posting_date is in metadata
        txn = entries[0]
        assert 'posting_date' in txn.meta
        assert txn.meta['posting_date'] == date(2024, 1, 5)
