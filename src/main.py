"""Консольный переводчик учебного языка в TOML"""

import sys

from src.parser import ConfigError, parse_source
from src.toml import to_toml


def translate(text: str) -> str:
    """Разобрать конфигурацию и получить TOML"""
    return to_toml(parse_source(text))


def main() -> int:
    """Прочитать stdin и записать результат в stdout"""
    try:
        result = translate(sys.stdin.read())
    except ConfigError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    except RecursionError:
        print("Ошибка: слишком большая вложенность", file=sys.stderr)
        return 1
    sys.stdout.write(result)
    return 0
