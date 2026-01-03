"""Common utilities for Taiwanese financial importers."""

import csv
import re
from datetime import datetime
from decimal import Decimal
from typing import Optional, Dict, Any

from beancount.core import amount, data
from beancount.core.number import D


def parse_taiwan_date(date_str: str, format: str = "%Y/%m/%d") -> datetime:
    """Parse a date string in Taiwanese format.
    
    Args:
        date_str: Date string (e.g., "2024/01/03" or "113/01/03" for ROC year)
        format: Date format string
        
    Returns:
        datetime object
    """
    # Handle ROC (Taiwan) calendar year (民國年)
    if "/" in date_str:
        parts = date_str.split("/")
        if len(parts[0]) <= 3:  # ROC year (e.g., 113)
            year = int(parts[0]) + 1911
            date_str = f"{year}/{parts[1]}/{parts[2]}"
    
    return datetime.strptime(date_str, format)


def parse_taiwan_amount(amount_str: str) -> Decimal:
    """Parse amount string in Taiwanese format.
    
    Handles:
    - Comma separators (1,234,567)
    - Parentheses for negative amounts (1,234)
    - Currency symbols (NT$1,234, $1,234)
    
    Args:
        amount_str: Amount string
        
    Returns:
        Decimal amount
    """
    # Remove currency symbols and whitespace
    cleaned = re.sub(r'[NT$\s,]', '', amount_str)
    
    # Handle parentheses as negative
    if cleaned.startswith('(') and cleaned.endswith(')'):
        cleaned = '-' + cleaned[1:-1]
    
    return D(cleaned) if cleaned else D('0')


def clean_description(desc: str) -> str:
    """Clean up transaction description.
    
    Args:
        desc: Raw description string
        
    Returns:
        Cleaned description
    """
    # Remove extra whitespace
    cleaned = re.sub(r'\s+', ' ', desc.strip())
    
    # Remove common prefixes/suffixes
    cleaned = re.sub(r'^(消費|退款|轉帳|提款|存款)\s*[-:]?\s*', '', cleaned)
    
    return cleaned


def make_posting(account: str, units: amount.Amount, 
                 cost: Optional[Any] = None,
                 price: Optional[Any] = None) -> data.Posting:
    """Create a posting with the given parameters.
    
    Args:
        account: Account name
        units: Amount with currency
        cost: Optional cost specification
        price: Optional price specification
        
    Returns:
        Posting object
    """
    return data.Posting(
        account=account,
        units=units,
        cost=cost,
        price=price,
        flag=None,
        meta={}
    )


class TaiwanImporterMixin:
    """Mixin class with common functionality for Taiwan importers."""
    
    def get_currency(self) -> str:
        """Get the default currency for Taiwan."""
        return "TWD"
    
    def normalize_payee(self, payee: str) -> str:
        """Normalize payee name.
        
        Args:
            payee: Raw payee string
            
        Returns:
            Normalized payee
        """
        # Remove extra spaces
        normalized = re.sub(r'\s+', ' ', payee.strip())
        
        # Could add more normalization rules here
        # e.g., standardize merchant names
        
        return normalized
