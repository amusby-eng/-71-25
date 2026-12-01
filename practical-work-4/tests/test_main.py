
"""Автоматические тесты транслятора."""

import importlib.util
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


PROJECT_DIR = Path(__file__).resolve().parents[1]
PARSER_PATH = PROJECT_DIR / "src" / "parser.py"

SPEC = importlib.util.spec_from_file_location("parser", PARSER_PATH)
parser = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(parser)

parse = parser.parse


class TestParser(unittest.TestCase):
    """Проверяет разбор конфигурационного языка."""

    def test_number(self):
        """Проверяет разбор целых чисел."""
        self.assertEqual(parse("$[count: 25]"), {"count": 25})

    def test_string(self):
        """Проверяет разбор строк."""
        self.assertEqual(
            parse("$[name: q(Shop)]"),
            {"name": "Shop"}
        )

    def test_array(self):
        """Проверяет разбор массива."""
        self.assertEqual(
            parse("$[values: {1. 2. 3}]"),
            {"values": [1, 2, 3]}
        )

    def test_dictionary(self):
        """Проверяет разбор словаря."""
        self.assertEqual(
            parse("$[user: $[age: 20]]"),
            {"user": {"age": 20}}
        )

    def test_nested_structures(self):
        """Проверяет вложенные массивы и словари."""
        result = parse("$[data: {1. $[value: 2]}]")
        self.assertEqual(result, {"data": [1, {"value": 2}]})

    def test_constant(self):
        """Проверяет объявление и использование константы."""
        result = parse("def price := 100; $[cost: |price|]")
        self.assertEqual(result, {"cost": 100})

    def test_comment(self):
        """Проверяет удаление многострочного комментария."""
        result = parse("#= comment =# $[count: 10]")
        self.assertEqual(result, {"count": 10})

    def test_unclosed_comment(self):
        """Проверяет ошибку незакрытого комментария."""
        with self.assertRaises(ValueError):
            parse("#= comment")

    def test_unknown_constant(self):
        """Проверяет ошибку неизвестной константы."""
        with self.assertRaises(ValueError):
            parse("$[value: |unknown|]")

    def test_invalid_array(self):
        """Проверяет ошибку неправильного разделителя массива."""
        with self.assertRaises(ValueError):
            parse("$[values: {1, 2}]")


class TestTranslation(unittest.TestCase):
    """Проверяет преобразование исходного файла в TOML."""

    def test_translation(self):
        """Проверяет создание и чтение TOML-файла."""
        with TemporaryDirectory() as directory:
            input_path = Path(directory) / "input.txt"
            output_path = Path(directory) / "output.toml"

            input_path.write_text(
                "$[name: q(Shop), count: 10]",
                encoding="utf-8"
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(PROJECT_DIR / "src" / "main.py"),
                    str(input_path),
                    str(output_path)
                ],
                capture_output=True,
                text=True
            )

            self.assertEqual(result.returncode, 0)
            data = tomllib.loads(output_path.read_text(encoding="utf-8"))

            self.assertEqual(
                data,
                {"name": "Shop", "count": 10}
            )


if __name__ == "__main__":
    unittest.main()
