"""Tests for expense persistence and reporting."""

import pytest

from main import ExpenseStore


def test_add_list_and_monthly_total(tmp_path):
    """Stored records appear in listing and their monthly aggregate."""
    store = ExpenseStore(tmp_path / "test.sqlite3")
    store.add("12.50", "lunch", "2026-12-01")
    store.add("3.25", "coffee", "2026-12-01")

    assert store.list() == [
        ("2026-12-01", 325, "coffee"),
        ("2026-12-01", 1250, "lunch"),
    ]
    assert store.monthly_totals("2026-12") == {"2026-12-01": 1575}


def test_rejects_nonpositive_or_invalid_month(tmp_path):
    """Invalid amount and month inputs raise clear validation errors."""
    store = ExpenseStore(tmp_path / "test.sqlite3")
    with pytest.raises(ValueError):
        store.add("-1", "invalid")
    with pytest.raises(ValueError):
        store.monthly_totals("not-a-month")
