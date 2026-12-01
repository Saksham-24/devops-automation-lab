import pytest

from app.calculator import add, apply_discount


def test_add():
    assert add(2, 3) == 5


def test_add_negative():
    assert add(-4, 1) == -3


def test_discount():
    assert apply_discount(1000, 10) == 900.0


def test_discount_zero():
    assert apply_discount(499.99, 0) == 499.99


def test_discount_invalid():
    with pytest.raises(ValueError):
        apply_discount(100, 150)
