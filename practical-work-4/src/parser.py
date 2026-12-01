
"""Парсер учебного конфигурационного языка."""


COMMENT_START = "#="
COMMENT_END = "=#"
STRING_PREFIX = "q("
ARRAY_START = "{"
ARRAY_END = "}"
DICT_START = "$["
DICT_END = "]"
CONST_MARK = "|"


class Parser:
    """Разбирает текст конфигурации и возвращает Python-объекты."""

    def __init__(self, text: str):
        """Подготавливает текст и хранилище констант."""
        self.text = self.remove_comments(text)
        self.position = 0
        self.constants = {}

    def remove_comments(self, text: str) -> str:
        """Удаляет многострочные комментарии."""
        result = ""
        position = 0

        while position < len(text):
            if text[position:position + 2] == COMMENT_START:
                end = text.find(COMMENT_END, position + 2)

                if end == -1:
                    raise ValueError("Незакрытый комментарий")

                result += " "
                position = end + 2
            else:
                result += text[position]
                position += 1

        return result

    def skip_spaces(self) -> None:
        """Пропускает пробелы и переносы строк."""
        while (
            self.position < len(self.text)
            and self.text[self.position].isspace()
        ):
            self.position += 1

    def parse_name(self) -> str:
        """Читает имя, состоящее из строчных латинских букв."""
        self.skip_spaces()
        start = self.position

        while (
            self.position < len(self.text)
            and "a" <= self.text[self.position] <= "z"
        ):
            self.position += 1

        if start == self.position:
            raise ValueError("Ожидалось имя")

        return self.text[start:self.position]

    def parse_number(self) -> int:
        """Читает целое число."""
        start = self.position

        if (
            self.position < len(self.text)
            and self.text[self.position] in "+-"
        ):
            self.position += 1

        digit_start = self.position

        while (
            self.position < len(self.text)
            and self.text[self.position].isdigit()
        ):
            self.position += 1

        if digit_start == self.position:
            raise ValueError("Ожидалось целое число")

        return int(self.text[start:self.position])

    def parse_string(self) -> str:
        """Читает строку в формате q(...)."""
        self.position += len(STRING_PREFIX)
        end = self.text.find(")", self.position)

        if end == -1:
            raise ValueError("Незакрытая строка")

        value = self.text[self.position:end]
        self.position = end + 1

        return value

    def parse_array(self) -> list:
        """Разбирает массив значений."""
        self.position += len(ARRAY_START)
        values = []
        self.skip_spaces()

        if (
            self.position < len(self.text)
            and self.text[self.position] == ARRAY_END
        ):
            self.position += 1
            return values

        while True:
            values.append(self.parse_value())
            self.skip_spaces()

            if self.position >= len(self.text):
                raise ValueError("Массив не закрыт")

            if self.text[self.position] == ARRAY_END:
                self.position += 1
                return values

            if self.text[self.position] != ".":
                raise ValueError("Ожидалась точка между элементами")

            self.position += 1

    def parse_dictionary(self) -> dict:
        """Разбирает словарь."""
        self.position += len(DICT_START)
        result = {}
        self.skip_spaces()

        if (
            self.position < len(self.text)
            and self.text[self.position] == DICT_END
        ):
            self.position += 1
            return result

        while True:
            name = self.parse_name()
            self.skip_spaces()

            if self.position >= len(self.text):
                raise ValueError("Ожидалось двоеточие")

            if self.text[self.position] != ":":
                raise ValueError("Ожидалось двоеточие")

            self.position += 1
            value = self.parse_value()
            result[name] = value
            self.skip_spaces()

            if self.position >= len(self.text):
                raise ValueError("Словарь не закрыт")

            if self.text[self.position] == DICT_END:
                self.position += 1
                return result

            if self.text[self.position] != ",":
                raise ValueError("Ожидалась запятая между элементами")

            self.position += 1

    def parse_constant(self):
        """Получает значение ранее объявленной константы."""
        self.position += 1
        name = self.parse_name()
        self.skip_spaces()

        if self.position >= len(self.text):
            raise ValueError("Ожидалось закрытие константы")

        if self.text[self.position] != CONST_MARK:
            raise ValueError("Ожидался символ |")

        self.position += 1

        if name not in self.constants:
            raise ValueError(f"Неизвестная константа: {name}")

        return self.constants[name]

    def parse_value(self):
        """Определяет тип значения и разбирает его."""
        self.skip_spaces()

        if self.position >= len(self.text):
            raise ValueError("Ожидалось значение")

        if self.text.startswith(STRING_PREFIX, self.position):
            return self.parse_string()

        if self.text.startswith(DICT_START, self.position):
            return self.parse_dictionary()

        if self.text[self.position] == ARRAY_START:
            return self.parse_array()

        if self.text[self.position] == CONST_MARK:
            return self.parse_constant()

        if (
            self.text[self.position].isdigit()
            or self.text[self.position] in "+-"
        ):
            return self.parse_number()

        raise ValueError("Неизвестный тип значения")

    def parse_definition(self) -> None:
        """Разбирает объявление константы."""
        self.position += len("def")
        name = self.parse_name()
        self.skip_spaces()

        if self.text[self.position:self.position + 2] != ":=":
            raise ValueError("Ожидался оператор :=")

        self.position += 2
        value = self.parse_value()
        self.skip_spaces()

        if (
            self.position >= len(self.text)
            or self.text[self.position] != ";"
        ):
            raise ValueError("Ожидалась точка с запятой")

        self.position += 1

        if name in self.constants:
            raise ValueError(f"Повторное объявление: {name}")

        self.constants[name] = value

    def parse(self):
        """Разбирает весь документ."""
        self.skip_spaces()

        while self.text.startswith("def", self.position):
            end = self.position + len("def")

            if end < len(self.text) and self.text[end].isspace():
                self.parse_definition()
                self.skip_spaces()
            else:
                break

        result = self.parse_value()
        self.skip_spaces()

        if self.position != len(self.text):
            raise ValueError("Лишний текст после значения")

        return result


def parse(text: str):
    """Запускает разбор конфигурационного текста."""
    parser = Parser(text)
    return parser.parse()
