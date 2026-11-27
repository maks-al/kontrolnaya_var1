"""Проверки stdin, stdout и кодов завершения"""

import subprocess
import sys
import tomllib
import unittest
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def run_cli(text: str) -> subprocess.CompletedProcess:
    """Запустить транслятор с текстом из stdin"""
    if sys.platform == "win32":
        cmd = ["cmd", "/d", "/c", "run.bat"]
    else:
        cmd = [sys.executable, "-X", "utf8", str(ROOT / "run.py")]
    return subprocess.run(
        cmd, input=text, text=True, encoding="utf-8",
        capture_output=True, cwd=ROOT, check=False, timeout=30
    )


class CliTests(unittest.TestCase):
    """Проверки консольного поведения транслятора"""

    def test_stdin_stdout(self):
        """Корректный текст переводится только в stdout"""
        result = run_cli("begin A := 1.0; end")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "A = 1.0\n")
        self.assertEqual(result.stderr, "")

    def test_syntax_error(self):
        """Ошибка выводится в stderr с ненулевым кодом"""
        result = run_cli("begin A := nope; end")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("Ошибка:", result.stderr)

    def test_missing_constant(self):
        """Неизвестная константа не создаёт неполный TOML"""
        result = run_cli("begin X := .{MISSING}.; end")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("не определена", result.stderr)

    def test_examples(self):
        """Три предметные области имеют ожидаемый вывод"""
        from src.parser import parse_source

        for name in ("server", "education", "finance"):
            with self.subTest(name=name):
                source = (ROOT / "examples" / f"{name}.cfg").read_text(
                    encoding="utf-8"
                )
                expected = (ROOT / "examples" / f"{name}.toml").read_text(
                    encoding="utf-8"
                )
                result = run_cli(source)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, expected)
                data = tomllib.loads(result.stdout, parse_float=Decimal)
                self.assertEqual(data, parse_source(source))


if __name__ == "__main__":
    unittest.main()
