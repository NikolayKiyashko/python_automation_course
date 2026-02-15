import pytest

from src.calculator import Calculator


def test_add(calc):
    assert calc.add(2, 3) == 5


def test_divide(calc):
    assert calc.divide(10, 2) == 5


def test_divide_by_zero(calc):
    with pytest.raises(ValueError, match="Деление на ноль"):
        calc.divide(10, 0)
