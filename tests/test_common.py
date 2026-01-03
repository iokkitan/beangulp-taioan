"""Tests for common utilities."""

import pytest
from decimal import Decimal
from datetime import datetime

from beangulp_taioan.common import (
    parse_taiwan_date,
    parse_taiwan_amount,
    clean_description,
)


class TestParseTaiwanDate:
    """Tests for Taiwan date parsing."""
    
    def test_parse_western_date(self):
        """Test parsing western calendar date."""
        result = parse_taiwan_date("2024/01/15")
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15
    
    def test_parse_roc_date(self):
        """Test parsing ROC (Taiwan) calendar date."""
        result = parse_taiwan_date("113/01/15")  # ROC 113 = 2024
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15
    
    def test_parse_roc_date_three_digit(self):
        """Test parsing ROC date with three-digit year."""
        result = parse_taiwan_date("113/12/31")
        assert result.year == 2024
        assert result.month == 12
        assert result.day == 31


class TestParseTaiwanAmount:
    """Tests for Taiwan amount parsing."""
    
    def test_parse_simple_amount(self):
        """Test parsing simple amount."""
        assert parse_taiwan_amount("1234") == Decimal("1234")
    
    def test_parse_amount_with_comma(self):
        """Test parsing amount with comma separators."""
        assert parse_taiwan_amount("1,234,567") == Decimal("1234567")
    
    def test_parse_amount_with_parentheses(self):
        """Test parsing negative amount with parentheses."""
        assert parse_taiwan_amount("(1,234)") == Decimal("-1234")
    
    def test_parse_amount_with_currency_symbol(self):
        """Test parsing amount with currency symbol."""
        assert parse_taiwan_amount("NT$1,234") == Decimal("1234")
        assert parse_taiwan_amount("$1,234") == Decimal("1234")
    
    def test_parse_empty_amount(self):
        """Test parsing empty amount."""
        assert parse_taiwan_amount("") == Decimal("0")
    
    def test_parse_decimal_amount(self):
        """Test parsing decimal amount."""
        assert parse_taiwan_amount("1234.56") == Decimal("1234.56")


class TestCleanDescription:
    """Tests for description cleaning."""
    
    def test_clean_simple_description(self):
        """Test cleaning simple description."""
        assert clean_description("  7-ELEVEN  ") == "7-ELEVEN"
    
    def test_clean_description_with_prefix(self):
        """Test cleaning description with common prefix."""
        assert clean_description("消費 - 全家便利商店") == "全家便利商店"
        assert clean_description("轉帳:公司薪資") == "公司薪資"
    
    def test_clean_description_multiple_spaces(self):
        """Test cleaning description with multiple spaces."""
        assert clean_description("Test   Multiple    Spaces") == "Test Multiple Spaces"
