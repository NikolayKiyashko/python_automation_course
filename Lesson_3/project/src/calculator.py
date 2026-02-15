# В этом файле импорт не нужен — только определение класса

class Calculator:
    """Тестируемый класс для примеров pytest."""

    def add(self, a, b):
        return a + b

    def divide(self, a, b):
        if b == 0:
            raise ValueError("Деление на ноль")
        return a / b
