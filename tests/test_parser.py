"""Проверки синтаксиса и вычисления констант"""

import unittest

from lark import Lark

from src.main import translate
from src.parser import ConfigError, PARSER, parse_source


class ParserTests(unittest.TestCase):
    """Проверки всех конструкций учебного языка"""

    def test_specialized_parser(self):
        """Синтаксический анализ выполняется библиотекой Lark"""
        self.assertIsInstance(PARSER, Lark)
        self.assertEqual(PARSER.options.parser, "lalr")

    def test_signed_numbers(self):
        """Допускаются плюсы, минусы и дробная часть"""
        source = "begin A := +1.20; B := -0.25; C := 0.00; end"
        self.assertEqual(
            translate(source), "A = 1.20\nB = -0.25\nC = 0.00\n"
        )

    def test_leading_zeros(self):
        """Числа с нулями переводятся в допустимый TOML"""
        self.assertEqual(translate("begin A := 0001.20; end"), "A = 1.20\n")

    def test_unicode_digits(self):
        """Десятичные цифры переводятся в ASCII для TOML"""
        source = "begin A := ١٢.٣٤; end"
        self.assertEqual(translate(source), "A = 12.34\n")

    def test_utf8_bom(self):
        """Маркер BOM в начале файла не входит в синтаксис"""
        self.assertEqual(translate("\ufeffbegin end"), "")

    def test_keyword_boundaries(self):
        """Ключевые слова не сливаются с именами и друг с другом"""
        for source in ("beginend", "beginA := 1.0; end", "begin endA"):
            with self.subTest(source=source):
                with self.assertRaises(ConfigError):
                    translate(source)

    def test_invalid_numbers(self):
        """Целые числа и числа без дробных цифр запрещены"""
        for value in ("1", ".5", "2.", "1e3", "1.2e3", "--1.0"):
            with self.subTest(value=value):
                with self.assertRaises(ConfigError):
                    translate(f"begin A := {value}; end")

    def test_names(self):
        """Имена содержат только заглавные латинские буквы"""
        for name in ("A1", "a", "A_B", "Ab", "Я"):
            with self.subTest(name=name):
                with self.assertRaises(ConfigError):
                    translate(f"begin {name} := 1.0; end")
        self.assertEqual(translate("begin ABC := 1.0; end"), "ABC = 1.0\n")

    def test_line_comment(self):
        """Однострочный комментарий не влияет на результат"""
        source = "* любое содержимое\nbegin A := 1.0; * справа\nend"
        self.assertEqual(translate(source), "A = 1.0\n")

    def test_block_comment(self):
        """Многострочный комментарий может содержать конструкции языка"""
        source = "=begin\nA := 4.0;\nend\n=cut\nbegin A := 1.0; end"
        self.assertEqual(translate(source), "A = 1.0\n")

    def test_comments_in_object(self):
        """Комментарии допустимы между полями словаря"""
        source = "begin A := 1.0; =begin x\ny =cut B := 2.0; end"
        self.assertEqual(translate(source), "A = 1.0\nB = 2.0\n")

    def test_empty_object(self):
        """Пустой корневой словарь выдаёт пустой TOML"""
        self.assertEqual(translate("begin end"), "")

    def test_nested_objects(self):
        """Вложенные словари сохраняют уровни"""
        source = "begin A := begin B := begin C := 3.0; end; end; end"
        self.assertEqual(translate(source), "[A]\n\n[A.B]\nC = 3.0\n")

    def test_constants(self):
        """Константы подставляются и не выводятся отдельно"""
        source = "A := 7.50; B := .{A}.; begin X := .{B}.; end"
        self.assertEqual(translate(source), "X = 7.50\n")

    def test_object_constants(self):
        """Константа может содержать словарь со ссылками"""
        source = (
            "A := 5.0; B := begin X := .{A}.; end; "
            "begin N := .{B}.; end"
        )
        self.assertEqual(translate(source), "[N]\nX = 5.0\n")

    def test_member_reference(self):
        """Поле может ссылаться на ранее заданное поле словаря"""
        source = "begin A := 1.0; B := .{A}.; end"
        self.assertEqual(translate(source), "A = 1.0\nB = 1.0\n")

    def test_local_scope(self):
        """Вложенные поля не изменяют внешние константы"""
        source = (
            "A := 1.0; begin N := begin A := 2.0; "
            "B := .{A}.; end; X := .{A}.; end"
        )
        self.assertEqual(
            translate(source),
            "X = 1.0\n\n[N]\nA = 2.0\nB = 2.0\n"
        )

    def test_undefined_constant(self):
        """Обращение к неизвестной константе вызывает ошибку"""
        with self.assertRaisesRegex(ConfigError, "не определена"):
            translate("begin A := .{B}.; end")

    def test_forward_reference(self):
        """Нельзя обращаться к ещё не объявленной константе"""
        source = "A := .{B}.; B := 1.0; begin X := 1.0; end"
        with self.assertRaisesRegex(ConfigError, "не определена"):
            translate(source)

    def test_duplicate_constant(self):
        """Повторное объявление константы запрещено"""
        source = "A := 1.0; A := 2.0; begin X := 1.0; end"
        with self.assertRaisesRegex(ConfigError, "повторно"):
            translate(source)

    def test_duplicate_member(self):
        """Повторное имя поля словаря вызывает ошибку"""
        with self.assertRaisesRegex(ConfigError, "повторно"):
            translate("begin A := 1.0; A := 2.0; end")

    def test_missing_end(self):
        """Незакрытый словарь вызывает синтаксическую ошибку"""
        with self.assertRaisesRegex(ConfigError, "синтаксис"):
            translate("begin A := 1.0;")

    def test_missing_semicolon(self):
        """Точка с запятой обязательна после присваивания"""
        with self.assertRaises(ConfigError):
            translate("begin A := 1.0 end")

    def test_bad_comment(self):
        """Незакрытый многострочный комментарий запрещён"""
        with self.assertRaises(ConfigError):
            translate("=begin\nbegin A := 1.0; end")

    def test_trailing_input(self):
        """После корневого словаря нельзя добавлять команды"""
        with self.assertRaises(ConfigError):
            translate("begin end XYZ")

    def test_missing_root(self):
        """Одних констант недостаточно для документа"""
        with self.assertRaises(ConfigError):
            translate("A := 1.0;")

    def test_error_position(self):
        """Сообщение содержит строку и столбец ошибки"""
        with self.assertRaisesRegex(ConfigError, r"строка 2, столбец"):
            parse_source("begin\n  A := 1;\nend")


if __name__ == "__main__":
    unittest.main()
