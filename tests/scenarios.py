"""Показательные запуски всех трёх конфигураций и ошибок"""

from test_cli import ROOT, run_cli

EXIT_OK = 0
EXAMPLES = ("server", "education", "finance")
BAD = (
    ("Неверное число", "begin A := 1; end"),
    ("Неверное имя", "begin a := 1.0; end"),
    ("Нет точки с запятой", "begin A := 1.0 end"),
    ("Не закрыт словарь", "begin A := 1.0;"),
    ("Неизвестная константа", "begin A := .{B}.; end"),
    ("Повтор поля", "begin A := 1.0; A := 2.0; end"),
    ("Не закрыт комментарий", "=begin\nbegin A := 1.0; end"),
)


def show(name: str, source: str, expected: str, ok: bool) -> None:
    """Показать ввод, вывод и проверить результат"""
    result = run_cli(source)
    output = result.stdout if ok else result.stderr
    print(f"\n=== {name} ===", flush=True)
    print("Команда: run.bat (ввод через stdin)", flush=True)
    print("Вход:", source.strip(), sep="\n", flush=True)
    print("Выход:", output.strip(), sep="\n", flush=True)
    success = (result.returncode == EXIT_OK) == ok
    if not success or (ok and result.stdout != expected):
        raise AssertionError(f"Проверка не пройдена: {name}")
    if not ok and (result.stdout or "Ошибка:" not in result.stderr):
        raise AssertionError(f"Нет сообщения об ошибке: {name}")
    print("PASS", flush=True)


def main() -> int:
    """Выполнить примеры и отрицательные проверки"""
    for name in EXAMPLES:
        source = (ROOT / "examples" / f"{name}.cfg").read_text(
            encoding="utf-8"
        )
        expected = (ROOT / "examples" / f"{name}.toml").read_text(
            encoding="utf-8"
        )
        show(name, source, expected, True)
    for name, source in BAD:
        show(name, source, "", False)
    count = len(EXAMPLES) + len(BAD)
    print(f"\nИТОГ: {count} сценариев пройдены", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
