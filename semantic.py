from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from parser import (
    ASTNode,
    AssignNode,
    BinOpNode,
    IdentifierNode,
    IfNode,
    LiteralNode,
    ProgramNode,
    PrintNode,
    UnaryOpNode,
    WhileNode,
    parse_file,
)


@dataclass
class Symbol:
    name: str
    symbol_type: str
    scope_level: int


class SemanticError(Exception):
    def __init__(self, message: str):
        super().__init__(f"SemanticError - {message}")
        self.message = message


class SemanticAnalyzer:
    def __init__(self) -> None:
        self.scopes: List[Dict[str, Symbol]] = [{}]
        self.errors: List[str] = []

    def analyze(self, root: ProgramNode) -> List[Symbol]:
        self._visit_program(root)

        if self.errors:
            joined = "\n".join(self.errors)
            raise SemanticError(joined)

        return self._flatten_symbols()

    def _visit_program(self, node: ProgramNode) -> None:
        for statement in node.statements:
            self._visit_statement(statement)

    def _visit_statement(self, node: ASTNode) -> None:
        if isinstance(node, AssignNode):
            self._visit_assign(node)
            return

        if isinstance(node, PrintNode):
            self._infer_expr_type(node.expr)
            return

        if isinstance(node, IfNode):
            self._visit_if(node)
            return

        if isinstance(node, WhileNode):
            self._visit_while(node)
            return

        self._record_error(f"Unsupported statement node {type(node).__name__}", node)

    def _visit_assign(self, node: AssignNode) -> None:
        expr_type = self._infer_expr_type(node.expr)
        symbol = self._lookup_symbol(node.name)

        if symbol is None:
            self._declare_symbol(node.name, expr_type)
            return

        if not self._is_assignment_compatible(symbol.symbol_type, expr_type):
            self._record_error(
                f"Type mismatch for variable '{node.name}': cannot assign {expr_type} to {symbol.symbol_type}",
                node,
            )
            return

        symbol.symbol_type = self._merged_assignment_type(symbol.symbol_type, expr_type)

    def _visit_if(self, node: IfNode) -> None:
        cond_type = self._infer_expr_type(node.condition)
        if cond_type != "bool":
            self._record_error(f"If condition must be bool, got {cond_type}", node.condition)

        self._visit_block(node.then_body, propagate_to_parent=True)
        self._visit_block(node.else_body, propagate_to_parent=True)

    def _visit_while(self, node: WhileNode) -> None:
        cond_type = self._infer_expr_type(node.condition)
        if cond_type != "bool":
            self._record_error(f"While condition must be bool, got {cond_type}", node.condition)

        self._visit_block(node.body, propagate_to_parent=True)

    def _visit_block(self, statements: List[ASTNode], propagate_to_parent: bool) -> None:
        self._enter_scope()
        for statement in statements:
            self._visit_statement(statement)
        block_scope = self._exit_scope()

        if propagate_to_parent:
            self._propagate_symbols_to_parent(block_scope)

    def _infer_expr_type(self, node: ASTNode) -> str:
        if isinstance(node, LiteralNode):
            return node.literal_type

        if isinstance(node, IdentifierNode):
            symbol = self._lookup_symbol(node.name)
            if symbol is None:
                self._record_error(f"Use of undefined variable '{node.name}'", node)
                return "error"
            return symbol.symbol_type

        if isinstance(node, UnaryOpNode):
            operand_type = self._infer_expr_type(node.operand)
            if node.op == "-":
                if operand_type not in {"int", "float"}:
                    self._record_error(f"Unary '-' expects numeric operand, got {operand_type}", node)
                    return "error"
                return operand_type

            self._record_error(f"Unsupported unary operator '{node.op}'", node)
            return "error"

        if isinstance(node, BinOpNode):
            left_type = self._infer_expr_type(node.left)
            right_type = self._infer_expr_type(node.right)
            op = node.op

            if op in {"+", "-", "*", "/"}:
                return self._infer_arithmetic_type(op, left_type, right_type, node)

            if op in {"<", ">", "<=", ">="}:
                if self._is_numeric(left_type) and self._is_numeric(right_type):
                    return "bool"
                self._record_error(
                    f"Operator '{op}' expects numeric operands, got {left_type} and {right_type}", node
                )
                return "error"

            if op in {"==", "!="}:
                if left_type == right_type:
                    return "bool"
                if self._is_numeric(left_type) and self._is_numeric(right_type):
                    return "bool"
                self._record_error(f"Operator '{op}' operands are incompatible: {left_type} and {right_type}", node)
                return "error"

            self._record_error(f"Unsupported binary operator '{op}'", node)
            return "error"

        self._record_error(f"Unsupported expression node {type(node).__name__}", node)
        return "error"

    def _infer_arithmetic_type(self, op: str, left_type: str, right_type: str, node: Optional[ASTNode] = None) -> str:
        if op == "+" and left_type == "string" and right_type == "string":
            return "string"

        if self._is_numeric(left_type) and self._is_numeric(right_type):
            if op == "/":
                return "float"
            if left_type == "float" or right_type == "float":
                return "float"
            return "int"

        self._record_error(f"Operator '{op}' operands are incompatible: {left_type} and {right_type}", node)
        return "error"

    def _is_numeric(self, type_name: str) -> bool:
        return type_name in {"int", "float"}

    def _is_assignment_compatible(self, target_type: str, value_type: str) -> bool:
        if target_type == value_type:
            return True
        if target_type == "float" and value_type == "int":
            return True
        return False

    def _merged_assignment_type(self, target_type: str, value_type: str) -> str:
        if target_type == "float" and value_type == "int":
            return "float"
        return target_type

    def _declare_symbol(self, name: str, symbol_type: str) -> None:
        scope = self.scopes[-1]
        scope[name] = Symbol(name=name, symbol_type=symbol_type, scope_level=len(self.scopes) - 1)

    def _lookup_symbol(self, name: str) -> Optional[Symbol]:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    def _record_error(self, message: str, node: Optional[ASTNode] = None) -> None:
        if node is not None and node.line is not None and node.column is not None:
            self.errors.append(f"{node.line}:{node.column} - {message}")
            return
        self.errors.append(message)

    def _enter_scope(self) -> None:
        self.scopes.append({})

    def _exit_scope(self) -> Dict[str, Symbol]:
        if len(self.scopes) == 1:
            return self.scopes[0]
        return self.scopes.pop()

    def _propagate_symbols_to_parent(self, child_scope: Dict[str, Symbol]) -> None:
        if not child_scope:
            return

        parent = self.scopes[-1]
        for name, symbol in child_scope.items():
            existing = parent.get(name)
            if existing is None:
                parent[name] = Symbol(name=name, symbol_type=symbol.symbol_type, scope_level=len(self.scopes) - 1)
                continue

            if self._is_assignment_compatible(existing.symbol_type, symbol.symbol_type):
                existing.symbol_type = self._merged_assignment_type(existing.symbol_type, symbol.symbol_type)
                continue

            self._record_error(
                f"Conflicting types for variable '{name}' across block boundaries: {existing.symbol_type} and {symbol.symbol_type}"
            )

    def _flatten_symbols(self) -> List[Symbol]:
        symbols: List[Symbol] = []
        for scope in self.scopes:
            for symbol in scope.values():
                symbols.append(symbol)
        return symbols


def analyze_file(path: str) -> tuple[ProgramNode, List[Symbol]]:
    ast_root = parse_file(path)
    analyzer = SemanticAnalyzer()
    symbols = analyzer.analyze(ast_root)
    return ast_root, symbols


def print_symbol_table(symbols: List[Symbol]) -> None:
    print("Symbol Table")
    print("Name      Type      Scope")
    print("-------------------------")
    for symbol in symbols:
        print(f"{symbol.name:<9} {symbol.symbol_type:<9} {symbol.scope_level}")


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser(description="Semantic analyzer for Python subset compiler")
    cli.add_argument("source_file", help="Path to subset Python source file")
    args = cli.parse_args()

    try:
        _, symbols = analyze_file(args.source_file)
        print_symbol_table(symbols)
    except SemanticError as exc:
        print(exc)
