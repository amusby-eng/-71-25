
"""Главный модуль транслятора конфигурационного языка."""

import argparse
import json
import sys
from pathlib import Path

from parser import parse


def format_value(value) -> str:
    """Преобразует Python-значение в значение TOML."""
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)

    if isinstance(value, int):
        return str(value)

    if isinstance(value, list):
        items = [format_value(item) for item in value]
        return "[" + ", ".join(items) + "]"

    if isinstance(value, dict):
        items = []

        for key, item in value.items():
            items.append(f"{key} = {format_value(item)}")

        return "{ " + ", ".join(items) + " }"

    raise ValueError(f"Неподдерживаемый тип: {type(value).__name__}")


def convert_to_toml(data: dict) -> str:
    """Преобразует словарь в текст TOML."""
    if not isinstance(data, dict):
        raise ValueError("Корневое значение должно быть словарём")

    lines = []

    for key, value in data.items():
        lines.append(f"{key} = {format_value(value)}")

    return "\n".join(lines) + "\n"


def translate(input_path: str, output_path: str) -> None:
    """Читает конфигурацию и записывает результат в TOML."""
    source = Path(input_path).read_text(encoding="utf-8")
    data = parse(source)
    result = convert_to_toml(data)

    Path(output_path).write_text(result, encoding="utf-8")


def main() -> int:
    """Обрабатывает аргументы командной строки."""
    argument_parser = argparse.ArgumentParser(
        description="Транслятор учебного языка в TOML"
    )

    argument_parser.add_argument("input", help="Путь к исходному файлу")
    argument_parser.add_argument("output", help="Путь к TOML-файлу")

    args = argument_parser.parse_args()

    try:
        translate(args.input, args.output)
        print(f"Файл успешно преобразован: {args.output}")
        return 0
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
