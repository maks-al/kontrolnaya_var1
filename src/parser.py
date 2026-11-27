"""Разбор учебного конфигурационного языка средствами Lark"""

from copy import deepcopy
from decimal import Decimal
from pathlib import Path

from lark import Lark, UnexpectedInput
from lark.visitors import Interpreter

GRAMMAR = Path(__file__).with_name("grammar.lark")
PARSER = Lark(GRAMMAR.read_text(encoding="utf-8"), parser="lalr")


class ConfigError(ValueError):
    """Ошибка входного конфигурационного текста"""


class Resolver(Interpreter):
    """Вычисление словарей и констант по дереву Lark"""

    def __init__(self):
        """Создать таблицу доступных констант"""
        self.values = {}

    def start(self, tree):
        """Обработать объявления, затем корневой словарь"""
        for item in tree.children[:-1]:
            self.visit(item)
        return self.visit(tree.children[-1])

    def definition(self, tree):
        """Сохранить константу для последующих обращений"""
        name, value = tree.children
        if name.value in self.values:
            self.fail(name, f"константа {name} объявлена повторно")
        self.values[name.value] = self.visit(value)

    def object(self, tree):
        """Вычислить словарь в отдельной области видимости"""
        data, outer = {}, self.values
        self.values = outer.copy()
        try:
            for item in tree.children:
                name, value = self.visit(item)
                if name.value in data:
                    self.fail(name, f"поле {name} объявлено повторно")
                data[name.value] = value
                self.values[name.value] = deepcopy(value)
        finally:
            self.values = outer
        return data

    def member(self, tree):
        """Получить имя и значение поля словаря"""
        name, value = tree.children
        return name, self.visit(value)

    def number(self, tree):
        """Сохранить точное десятичное значение числа"""
        return Decimal(tree.children[0].value)

    def reference(self, tree):
        """Подставить ранее объявленную константу"""
        name = tree.children[0]
        if name.value not in self.values:
            self.fail(name, f"константа {name} не определена")
        return deepcopy(self.values[name.value])

    @staticmethod
    def fail(token, message):
        """Сообщить о логической ошибке с позицией"""
        raise ConfigError(
            f"строка {token.line}, столбец {token.column}: {message}"
        )


def parse_source(text: str) -> dict:
    """Проверить синтаксис и вычислить корневой словарь"""
    try:
        tree = PARSER.parse(text.removeprefix("\ufeff"))
    except UnexpectedInput as error:
        raise ConfigError(
            f"строка {error.line}, столбец {error.column}: "
            "неверный синтаксис"
        ) from error
    return Resolver().visit(tree)
