from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Callable

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from codegen import TACGenerator
from lexer import LexerError, tokenize_file
from optimizer import TACOptimizer
from parser import ParserError, parse_tokens
from semantic import SemanticAnalyzer, SemanticError
from targetgen import TargetCodeGenerator


@dataclass
class TestCase:
    name: str
    execute: Callable[[], None]
    expect_error: str | None = None


def run_tokens(path: str) -> None:
    tokens = tokenize_file(path)
    assert len(tokens) > 0, "No tokens generated"


def run_ast(path: str) -> None:
    tokens = tokenize_file(path)
    ast = parse_tokens(tokens)
    assert len(ast.statements) > 0, "AST has no statements"


def run_semantic(path: str) -> None:
    tokens = tokenize_file(path)
    ast = parse_tokens(tokens)
    analyzer = SemanticAnalyzer()
    symbols = analyzer.analyze(ast)
    assert len(symbols) > 0, "No symbols produced"


def run_tac(path: str) -> None:
    tokens = tokenize_file(path)
    ast = parse_tokens(tokens)
    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)
    generator = TACGenerator()
    tac = generator.generate(ast)
    assert len(tac) > 0, "No TAC instructions generated"


def run_target(path: str) -> None:
    tokens = tokenize_file(path)
    ast = parse_tokens(tokens)
    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)
    generator = TACGenerator()
    tac = generator.generate(ast)
    optimizer = TACOptimizer()
    optimized = optimizer.optimize(tac).instructions
    target = TargetCodeGenerator().generate(optimized)
    assert len(target) > 0, "No target code generated"


def run_expect_error(path: str, error_type: str) -> None:
    try:
        if error_type == "lexer":
            tokenize_file(path)
            raise AssertionError("Expected lexer error but compilation succeeded")

        if error_type == "parser":
            parse_tokens(tokenize_file(path))
            raise AssertionError("Expected parser error but compilation succeeded")

        if error_type == "semantic":
            ast = parse_tokens(tokenize_file(path))
            SemanticAnalyzer().analyze(ast)
            raise AssertionError("Expected semantic error but compilation succeeded")

        raise AssertionError(f"Unsupported expected error type: {error_type}")
    except (LexerError, ParserError, SemanticError) as exc:
        matched = (
            (error_type == "lexer" and isinstance(exc, LexerError))
            or (error_type == "parser" and isinstance(exc, ParserError))
            or (error_type == "semantic" and isinstance(exc, SemanticError))
        )
        assert matched, f"Expected {error_type} error, got {type(exc).__name__}"


def build_tests() -> list[TestCase]:
    return [
        TestCase("Lexing valid input", lambda: run_tokens("samples/lexer_demo.py")),
        TestCase("Parsing valid input", lambda: run_ast("samples/lexer_demo.py")),
        TestCase("Semantic valid input", lambda: run_semantic("samples/lexer_demo.py")),
        TestCase("TAC generation valid input", lambda: run_tac("samples/lexer_demo.py")),
        TestCase("Target generation valid input", lambda: run_target("samples/opt_demo.py")),
        TestCase(
            "Parser error: missing colon",
            lambda: run_expect_error("samples/parser_invalid_missing_colon.py", "parser"),
            expect_error="parser",
        ),
        TestCase(
            "Semantic error: undefined variable",
            lambda: run_expect_error("samples/semantic_invalid_undefined.py", "semantic"),
            expect_error="semantic",
        ),
        TestCase(
            "Semantic error: type mismatch",
            lambda: run_expect_error("samples/semantic_invalid_type.py", "semantic"),
            expect_error="semantic",
        ),
    ]


def run_all_tests() -> int:
    tests = build_tests()
    passed = 0

    for index, test in enumerate(tests, start=1):
        try:
            test.execute()
            print(f"[{index}] PASS - {test.name}")
            passed += 1
        except AssertionError as exc:
            print(f"[{index}] FAIL - {test.name}: {exc}")
        except Exception as exc:  # pragma: no cover
            print(f"[{index}] FAIL - {test.name}: Unexpected {type(exc).__name__}: {exc}")

    total = len(tests)
    print(f"\nSummary: {passed}/{total} tests passed")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(run_all_tests())
