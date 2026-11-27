"""Проверки оформления Python-кода по таблице методички"""

import ast
import re
import tokenize
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_FILE = 1000
MAX_LINE = 80
MAX_FUNC = 40
MAX_ARGS = 7
MAX_COMPLEXITY = 10
CONSTANT = re.compile(r"[A-Z][A-Z0-9_]*\Z")
CLASS_NAME = re.compile(r"[A-Z][A-Za-z0-9]*\Z")
SNAKE = re.compile(r"[a-z_][a-z0-9_]*\Z")
BRANCHES = (
    ast.If, ast.For, ast.AsyncFor, ast.While, ast.IfExp,
    ast.ExceptHandler, ast.With, ast.AsyncWith
)


def source_files():
    """Найти Python-файлы проекта и тестов"""
    return sorted([ROOT / "run.py", *ROOT.glob("src/*.py"),
                   *ROOT.glob("tests/*.py")])


def functions(tree):
    """Получить объявления функций из дерева Python"""
    return [node for node in ast.walk(tree) if isinstance(
        node, (ast.FunctionDef, ast.AsyncFunctionDef)
    )]


def complexity(func):
    """Подсчитать ветвления внутри функции"""
    total = 1
    for node in ast.walk(func):
        if isinstance(node, BRANCHES):
            total += 1
        if isinstance(node, ast.BoolOp):
            total += len(node.values) - 1
        if isinstance(node, ast.comprehension):
            total += 1 + len(node.ifs)
        if isinstance(node, ast.Try):
            total += bool(node.orelse)
    return total


class StyleTests(unittest.TestCase):
    """Проверки ограничений файлов, функций и имён"""

    def test_file_sizes(self):
        """Файлы не длиннее 1000 строк"""
        for path in source_files():
            with self.subTest(file=path.name):
                count = len(path.read_text(encoding="utf-8").splitlines())
                self.assertLessEqual(count, MAX_FILE)

    def test_line_lengths(self):
        """Строки Python не превышают 80 символов"""
        for path in source_files():
            lines = path.read_text(encoding="utf-8").splitlines()
            for number, line in enumerate(lines, start=1):
                with self.subTest(file=path.name, line=number):
                    self.assertLessEqual(len(line), MAX_LINE)

    def test_function_limits(self):
        """Длина функций и число аргументов не превышают лимиты"""
        for path in source_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for func in functions(tree):
                with self.subTest(file=path.name, name=func.name):
                    self.assertLessEqual(
                        func.end_lineno - func.lineno + 1, MAX_FUNC
                    )
                    args = func.args
                    count = len(args.posonlyargs + args.args + args.kwonlyargs)
                    count += bool(args.vararg) + bool(args.kwarg)
                    self.assertLessEqual(count, MAX_ARGS)

    def test_function_docs(self):
        """Модули, классы и функции содержат настоящие docstring"""
        for path in source_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            scopes = (ast.Module, ast.ClassDef, ast.FunctionDef)
            docs = set()
            for node in ast.walk(tree):
                if isinstance(node, scopes):
                    self.assertIsNotNone(ast.get_docstring(node), path.name)
                    docs.add(node.body[0])
            for node in ast.walk(tree):
                if isinstance(node, ast.Expr) and isinstance(
                    node.value, ast.Constant
                ):
                    if isinstance(node.value.value, str):
                        self.assertIn(node, docs, path.name)

    def test_no_comments(self):
        """Документация Python не заменяется комментариями"""
        for path in source_files():
            with tokenize.open(path) as file:
                tokens = tokenize.generate_tokens(file.readline)
                for token in tokens:
                    self.assertNotEqual(token.type, tokenize.COMMENT)

    def test_snake_case(self):
        """Проверить функции, аргументы, псевдонимы и имена классов"""
        for path in source_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                with self.subTest(file=path.name):
                    self.check_name(node)

    def check_name(self, node):
        """Проверить имя соответствующего элемента Python"""
        if isinstance(node, ast.FunctionDef):
            self.assertRegex(node.name, SNAKE)
        if isinstance(node, ast.arg):
            self.assertRegex(node.arg, SNAKE)
        if isinstance(node, ast.alias) and node.asname:
            self.assertRegex(node.asname, SNAKE)
        if isinstance(node, ast.ClassDef):
            self.assertRegex(node.name, CLASS_NAME)
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            self.assertTrue(SNAKE.fullmatch(node.id) or
                            CONSTANT.fullmatch(node.id), node.id)

    def test_complexity(self):
        """У функций не больше 10 путей выполнения"""
        for path in source_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for func in functions(tree):
                with self.subTest(file=path.name, name=func.name):
                    self.assertLessEqual(complexity(func), MAX_COMPLEXITY)

    def test_magic_comparisons(self):
        """В сравнениях нет магических числовых литералов"""
        for path in source_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Compare):
                    continue
                for value in (node.left, *node.comparators):
                    with self.subTest(file=path.name, line=node.lineno):
                        number = isinstance(value, ast.Constant)
                        kind = type(getattr(value, "value", None))
                        number &= kind in (int, float)
                        self.assertFalse(number)


if __name__ == "__main__":
    unittest.main()
