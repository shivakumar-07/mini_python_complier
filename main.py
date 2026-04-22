from __future__ import annotations

import argparse

from codegen import TACGenerator, print_tac
from lexer import LexerError, tokenize_file
from optimizer import TACOptimizer, print_optimized_tac
from parser import ParserError, parse_tokens, pretty_print_ast
from semantic import SemanticAnalyzer, SemanticError, print_symbol_table
from targetgen import TargetCodeGenerator, print_target_code


def run_compiler(source_file: str, phase: str) -> None:
    tokens = []
    ast_root = None
    symbols = []
    tac = []
    optimized_tac = []

    if phase in {"all", "lexer", "parser", "semantic", "tac", "opt", "target"}:
        tokens = tokenize_file(source_file)

    if phase in {"all", "lexer"}:
        print("TOKENS")
        print("------")
        for token in tokens:
            print(token)
        print()

    if phase in {"all", "parser", "semantic", "tac", "opt", "target"}:
        ast_root = parse_tokens(tokens)

    if phase in {"all", "parser"}:
        print("AST")
        print("---")
        pretty_print_ast(ast_root)
        print()

    if phase in {"all", "semantic", "tac", "opt", "target"}:
        analyzer = SemanticAnalyzer()
        symbols = analyzer.analyze(ast_root)

    if phase in {"all", "semantic"}:
        print_symbol_table(symbols)
        print()

    if phase in {"all", "tac", "opt", "target"}:
        generator = TACGenerator()
        tac = generator.generate(ast_root)

    if phase in {"all", "tac"}:
        print_tac(tac)

    if phase in {"all", "opt", "target"}:
        optimizer = TACOptimizer()
        result = optimizer.optimize(tac)
        optimized_tac = result.instructions

    if phase in {"all", "opt"}:
        print_optimized_tac(optimized_tac, result.changes)
        print()

    if phase in {"all", "target"}:
        target_generator = TargetCodeGenerator()
        target_code = target_generator.generate(optimized_tac)
        print_target_code(target_code)


def parse_cli_args() -> argparse.Namespace:
    cli = argparse.ArgumentParser(description="Compiler for a subset of Python")
    cli.add_argument("source_file", help="Path to subset Python source file")
    cli.add_argument(
        "--phase",
        choices=["all", "lexer", "parser", "semantic", "tac", "opt", "target"],
        default="all",
        help="Select one phase or run the complete pipeline",
    )
    return cli.parse_args()


if __name__ == "__main__":
    args = parse_cli_args()

    try:
        run_compiler(args.source_file, args.phase)
    except (LexerError, ParserError, SemanticError) as exc:
        print(exc)
