"""Tests for securities importers."""

import pytest
from pathlib import Path
from datetime import date
from decimal import Decimal

from beangulp_taioan.securities.fubon import FubonSecuritiesImporter


@pytest.fixture
def sample_securities_csv(tmp_path):
    """Create a sample securities CSV file for testing."""
    csv_content = """交易日期,股票代號,股票名稱,買賣別,成交價,成交股數,成交金額,手續費,交易稅,淨收付金額
2024/01/08,2330,台積電,買進,580,1000,580000,823,0,580823
2024/01/15,2330,台積電,賣出,595,500,297500,422,892,296186
"""
    csv_file = tmp_path / "fubon_securities_sample.csv"
    csv_file.write_text(csv_content, encoding='utf-8')
    return csv_file


class TestFubonSecuritiesImporter:
    """Tests for FubonSecuritiesImporter."""
    
    def test_identify_valid_file(self, sample_securities_csv):
        """Test that importer identifies valid Fubon Securities CSV."""
        importer = FubonSecuritiesImporter(
            account='Assets:Fubon:Securities',
            cash_account='Assets:Fubon:Cash'
        )
        assert importer.identify(sample_securities_csv) is True
    
    def test_extract_buy_transaction(self, sample_securities_csv):
        """Test extracting a buy transaction."""
        importer = FubonSecuritiesImporter(
            account='Assets:Fubon:Securities',
            cash_account='Assets:Fubon:Cash',
            fees_account='Expenses:Fees:Securities'
        )
        entries = importer.extract(sample_securities_csv)
        
        # Get the buy transaction
        buy_txn = entries[0]
        assert buy_txn.date == date(2024, 1, 8)
        assert '買進' in buy_txn.narration
        assert '台積電' in buy_txn.narration
        
        # Check postings
        assert len(buy_txn.postings) == 3  # securities, cash, fees
        
        # Securities posting
        sec_posting = [p for p in buy_txn.postings if '2330' in p.account][0]
        assert sec_posting.units.number == Decimal('1000')
        assert sec_posting.units.currency == '2330'
        assert sec_posting.cost.number == Decimal('580')
        
        # Cash posting
        cash_posting = [p for p in buy_txn.postings if p.account == 'Assets:Fubon:Cash'][0]
        assert cash_posting.units.number == Decimal('-580823')
    
    def test_extract_sell_transaction(self, sample_securities_csv):
        """Test extracting a sell transaction."""
        importer = FubonSecuritiesImporter(
            account='Assets:Fubon:Securities',
            cash_account='Assets:Fubon:Cash',
            fees_account='Expenses:Fees:Securities'
        )
        entries = importer.extract(sample_securities_csv)
        
        # Get the sell transaction
        sell_txn = entries[1]
        assert sell_txn.date == date(2024, 1, 15)
        assert '賣出' in sell_txn.narration
        
        # Securities posting (negative for sell)
        sec_posting = [p for p in sell_txn.postings if '2330' in p.account][0]
        assert sec_posting.units.number == Decimal('-500')
        
        # Cash posting (positive for sell proceeds)
        cash_posting = [p for p in sell_txn.postings if p.account == 'Assets:Fubon:Cash'][0]
        assert cash_posting.units.number == Decimal('296186')
