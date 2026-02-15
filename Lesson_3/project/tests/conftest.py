import pytest

from src.calculator import Calculator


@pytest.fixture
def calc():
    """Фикстура создаёт экземпляр Calculator для каждого теста."""
    return Calculator()
