from __future__ import annotations

from dataclasses import dataclass
from typing import List

from parser import (
    ASTNode,
    AssignNode,
    BinOpNode,
    IdentifierNode,
    IfNode,
    LiteralNode,
    PrintNode,
    ProgramNode,
    UnaryOpNode,
    WhileNode,
)
from semantic import SemanticError, analyze_file


@dataclass
class TACInstruction:
    text: str

    def __str__(self) -> str:
        return self.text


class CodegenError(Exception):
    def __init__(self, message: str):
        super().__init__(f"CodegenError - {message}")
        self.message = message


class TACGenerator:
    def __init__(self) -> None:
        self.instructions: List[TACInstruction] = []
        self.temp_count = 0
        self.label_count = 0

    def generate(self, root: ProgramNode) -> List[TACInstruction]:
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

        for statement in root.statements:
            self._emit_statement(statement)

        return self.instructions

    def _emit_statement(self, node: ASTNode) -> None:
        if isinstance(node, AssignNode):
            rhs = self._emit_expression(node.expr)
            self._emit(f"{node.name} = {rhs}")
            return

        if isinstance(node, PrintNode):
            value = self._emit_expression(node.expr)
            self._emit(f"print {value}")
            return

        if isinstance(node, IfNode):
            self._emit_if(node)
            return

        if isinstance(node, WhileNode):
            self._emit_while(node)
            return

        raise CodegenError(f"Unsupported statement node {type(node).__name__}")

    def _emit_if(self, node: IfNode) -> None:
        else_label = self._new_label()
        end_label = self._new_label()

        cond_place = self._emit_expression(node.condition)
        self._emit(f"ifFalse {cond_place} goto {else_label}")

        for statement in node.then_body:
            self._emit_statement(statement)

        self._emit(f"goto {end_label}")
        self._emit(f"label {else_label}")

        for statement in node.else_body:
            self._emit_statement(statement)

        self._emit(f"label {end_label}")

    def _emit_while(self, node: WhileNode) -> None:
        start_label = self._new_label()
        end_label = self._new_label()

        self._emit(f"label {start_label}")
        cond_place = self._emit_expression(node.condition)
        self._emit(f"ifFalse {cond_place} goto {end_label}")

        for statement in node.body:
            self._emit_statement(statement)

        self._emit(f"goto {start_label}")
        self._emit(f"label {end_label}")

    def _emit_expression(self, node: ASTNode) -> str:
        if isinstance(node, LiteralNode):
            if node.literal_type == "string":
                return repr(node.value)
            return str(node.value)

        if isinstance(node, IdentifierNode):
            return node.name

        if isinstance(node, UnaryOpNode):
            operand_place = self._emit_expression(node.operand)
            temp = self._new_temp()
            self._emit(f"{temp} = {node.op}{operand_place}")
            return temp

        if isinstance(node, BinOpNode):
            left_place = self._emit_expression(node.left)
            right_place = self._emit_expression(node.right)
            temp = self._new_temp()
            self._emit(f"{temp} = {left_place} {node.op} {right_place}")
            return temp

        raise CodegenError(f"Unsupported expression node {type(node).__name__}")

    def _emit(self, text: str) -> None:
        self.instructions.append(TACInstruction(text))

    def _new_temp(self) -> str:
        self.temp_count += 1
        return f"t{self.temp_count}"

    def _new_label(self) -> str:
        self.label_count += 1
        return f"L{self.label_count}"


def generate_tac_from_file(path: str) -> List[TACInstruction]:
    ast_root, _ = analyze_file(path)
    generator = TACGenerator()
    return generator.generate(ast_root)


def print_tac(instructions: List[TACInstruction]) -> None:
    print("Three Address Code (TAC)")
    print("------------------------")
    for instruction in instructions:
        print(instruction)


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser(description="TAC generator for Python subset compiler")
    cli.add_argument("source_file", help="Path to subset Python source file")
    args = cli.parse_args()

    try:
        tac = generate_tac_from_file(args.source_file)
        print_tac(tac)
    except (SemanticError, CodegenError) as exc:
        print(exc)
