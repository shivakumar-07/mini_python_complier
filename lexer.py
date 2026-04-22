from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


KEYWORDS = {"if", "else", "while", "print"}

SINGLE_CHAR_TOKENS = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
    "(": "LPAREN",
    ")": "RPAREN",
    ":": "COLON",
    "=": "ASSIGN",
    "<": "LT",
    ">": "GT",
}

TWO_CHAR_TOKENS = {
    "==": "EQ",
    "!=": "NE",
    "<=": "LE",
    ">=": "GE",
}


@dataclass(frozen=True)
class Token:
    type: str
    value: str
    line: int
    column: int

    def __str__(self) -> str:
        return f"Token(type={self.type}, value={self.value!r}, line={self.line}, col={self.column})"


class LexerError(Exception):
    def __init__(self, message: str, line: int, column: int):
        super().__init__(f"LexerError at {line}:{column} - {message}")
        self.message = message
        self.line = line
        self.column = column


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.tokens: List[Token] = []
        self.indent_stack = [0]

    def tokenize(self) -> List[Token]:
        lines = self.source.splitlines()

        for line_no, raw_line in enumerate(lines, start=1):
            self._tokenize_line(raw_line, line_no)

        # Unwind all open indentation scopes at EOF.
        while len(self.indent_stack) > 1:
            self.indent_stack.pop()
            self.tokens.append(Token("DEDENT", "", len(lines) + 1, 1))

        self.tokens.append(Token("EOF", "", len(lines) + 1, 1))
        return self.tokens

    def _tokenize_line(self, line: str, line_no: int) -> None:
        if "\t" in line:
            tab_col = line.index("\t") + 1
            raise LexerError("Tabs are not supported for indentation. Use spaces.", line_no, tab_col)

        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            return

        indent = len(line) - len(line.lstrip(" "))
        self._handle_indentation(indent, line_no)

        i = indent
        length = len(line)

        while i < length:
            ch = line[i]
            col = i + 1

            if ch == "#":
                break

            if ch.isspace():
                i += 1
                continue

            two_char = line[i : i + 2]
            if two_char in TWO_CHAR_TOKENS:
                self.tokens.append(Token(TWO_CHAR_TOKENS[two_char], two_char, line_no, col))
                i += 2
                continue

            if ch in ('"', "'"):
                token, new_index = self._read_string(line, i, line_no)
                self.tokens.append(token)
                i = new_index
                continue

            if ch.isdigit():
                token, new_index = self._read_number(line, i, line_no)
                self.tokens.append(token)
                i = new_index
                continue

            if ch.isalpha() or ch == "_":
                token, new_index = self._read_identifier_or_keyword(line, i, line_no)
                self.tokens.append(token)
                i = new_index
                continue

            if ch in SINGLE_CHAR_TOKENS:
                self.tokens.append(Token(SINGLE_CHAR_TOKENS[ch], ch, line_no, col))
                i += 1
                continue

            raise LexerError(f"Unexpected character {ch!r}", line_no, col)

        self.tokens.append(Token("NEWLINE", "", line_no, len(line) + 1))

    def _handle_indentation(self, indent: int, line_no: int) -> None:
        current = self.indent_stack[-1]
        if indent > current:
            self.indent_stack.append(indent)
            self.tokens.append(Token("INDENT", "", line_no, 1))
            return

        if indent < current:
            while len(self.indent_stack) > 1 and indent < self.indent_stack[-1]:
                self.indent_stack.pop()
                self.tokens.append(Token("DEDENT", "", line_no, 1))

            if indent != self.indent_stack[-1]:
                raise LexerError("Inconsistent indentation level", line_no, 1)

    def _read_string(self, line: str, start: int, line_no: int) -> tuple[Token, int]:
        quote = line[start]
        i = start + 1
        value_chars: List[str] = []

        while i < len(line):
            ch = line[i]
            if ch == "\\":
                if i + 1 >= len(line):
                    raise LexerError("Invalid escape at end of string", line_no, i + 1)
                next_ch = line[i + 1]
                escapes = {"n": "\n", "t": "\t", "\\": "\\", "\"": "\"", "'": "'"}
                value_chars.append(escapes.get(next_ch, next_ch))
                i += 2
                continue

            if ch == quote:
                literal = "".join(value_chars)
                return Token("STRING", literal, line_no, start + 1), i + 1

            value_chars.append(ch)
            i += 1

        raise LexerError("Unterminated string literal", line_no, start + 1)

    def _read_number(self, line: str, start: int, line_no: int) -> tuple[Token, int]:
        i = start
        saw_dot = False

        while i < len(line):
            ch = line[i]
            if ch.isdigit():
                i += 1
                continue
            if ch == ".":
                if saw_dot:
                    break
                saw_dot = True
                i += 1
                continue
            break

        lexeme = line[start:i]
        if lexeme.endswith("."):
            raise LexerError("Malformed float literal", line_no, start + 1)

        token_type = "FLOAT" if saw_dot else "INT"
        return Token(token_type, lexeme, line_no, start + 1), i

    def _read_identifier_or_keyword(self, line: str, start: int, line_no: int) -> tuple[Token, int]:
        i = start
        while i < len(line) and (line[i].isalnum() or line[i] == "_"):
            i += 1

        lexeme = line[start:i]
        token_type = "KEYWORD" if lexeme in KEYWORDS else "IDENTIFIER"
        return Token(token_type, lexeme, line_no, start + 1), i


def tokenize_source(source: str) -> List[Token]:
    return Lexer(source).tokenize()


def tokenize_file(path: str) -> List[Token]:
    with open(path, "r", encoding="utf-8") as file:
        source = file.read()
    return tokenize_source(source)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Lexical analyzer for a Python subset.")
    parser.add_argument("source_file", help="Path to the input .py source file")
    args = parser.parse_args()

    try:
        result = tokenize_file(args.source_file)
        for token in result:
            print(token)
    except LexerError as exc:
        print(exc)
