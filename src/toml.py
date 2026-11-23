"""Запись вложенных словарей на языке TOML"""

from decimal import Decimal


def write_table(data: dict, path: tuple, lines: list) -> None:
    """Записать числа текущей таблицы и дочерние таблицы"""
    if path:
        if lines:
            lines.append("")
        lines.append(f"[{'.'.join(path)}]")
    for name, value in data.items():
        if isinstance(value, Decimal):
            lines.append(f"{name} = {format(value, 'f')}")
    for name, value in data.items():
        if isinstance(value, dict):
            write_table(value, (*path, name), lines)


def to_toml(data: dict) -> str:
    """Преобразовать вычисленный словарь в текст TOML"""
    lines = []
    write_table(data, (), lines)
    return "\n".join(lines) + ("\n" if lines else "")
