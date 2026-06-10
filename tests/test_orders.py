import sys
import os
import pytest

# Ensure project root is in sys.path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from inventory import Inventory
from orders import inv, process_order
from pricing import TAX_RATE
from utils import calculate_discount


def setup_function():
    inv.items = []


def test_process_order_returns_formatted_price():
    inv.add_item("widget", 10)
    result = process_order("widget", 2)
    assert isinstance(result, str)
    assert result.startswith("$")


def test_process_order_insufficient_stock_returns_none():
    inv.add_item("gadget", 1)
    result = process_order("gadget", 5)
    assert result is None


def test_inventory_add_and_get():
    local = Inventory()
    local.add_item("thing", 3)
    assert local.get_stock("thing") == 3


def test_process_order_applies_tax_once():
    inv.add_item("widget", 1)
    result = process_order("widget", 1)
    expected = "$" + str(round(9.99 * (1 + TAX_RATE), 2))
    assert result == expected


def test_calculate_discount_uses_real_percentage():
    assert calculate_discount(100, 15) == pytest.approx(85.0)

