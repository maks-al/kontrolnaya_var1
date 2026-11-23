"""Проверки записи словарей в формате TOML"""

import unittest
from decimal import Decimal

from src.toml import to_toml


class TomlTests(unittest.TestCase):
    """Проверки заголовков и значений таблиц"""

    def test_root_values_first(self):
        """Скалярные параметры записываются до таблиц"""
        data = {"N": {"A": Decimal("2.0")}, "X": Decimal("1.0")}
        self.assertEqual(to_toml(data), "X = 1.0\n\n[N]\nA = 2.0\n")

    def test_nested_headers(self):
        """Вложенные словари получают составные заголовки"""
        data = {"A": {"B": {"C": Decimal("3.0")}}}
        self.assertEqual(to_toml(data), "[A]\n\n[A.B]\nC = 3.0\n")

    def test_negative_zero(self):
        """Отрицательный ноль остаётся десятичным числом"""
        self.assertEqual(to_toml({"A": Decimal("-0.0")}), "A = -0.0\n")

    def test_empty_nested(self):
        """Пустой вложенный словарь создаёт таблицу"""
        self.assertEqual(to_toml({"EMPTY": {}}), "[EMPTY]\n")

    def test_sibling_tables(self):
        """Соседние таблицы не смешивают значения"""
        data = {"A": {"X": Decimal("1.0")}}
        data["B"] = {"Y": Decimal("2.0")}
        self.assertEqual(
            to_toml(data), "[A]\nX = 1.0\n\n[B]\nY = 2.0\n"
        )


if __name__ == "__main__":
    unittest.main()
