from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

from codegen import TACInstruction


@dataclass
class OptimizationResult:
    instructions: List[TACInstruction]
    changes: int


class TACOptimizer:
    """Performs lightweight optimizations on TAC.

    Implemented optimizations:
    1. Constant folding for numeric binary expressions.
    2. Dead label elimination for labels that are never referenced.
    """

    _binary_pattern = re.compile(
        r"^(?P<dst>\w+)\s*=\s*(?P<a>-?\d+(?:\.\d+)?)\s*(?P<op>[+\-*/<>]=?|==|!=)\s*(?P<b>-?\d+(?:\.\d+)?)$"
    )

    def optimize(self, instructions: List[TACInstruction]) -> OptimizationResult:
        folded, fold_changes = self._constant_fold(instructions)
        pruned, prune_changes = self._remove_dead_labels(folded)
        return OptimizationResult(pruned, fold_changes + prune_changes)

    def _constant_fold(self, instructions: List[TACInstruction]) -> tuple[List[TACInstruction], int]:
        optimized: List[TACInstruction] = []
        changes = 0

        for instruction in instructions:
            text = instruction.text.strip()
            match = self._binary_pattern.match(text)
            if not match:
                optimized.append(instruction)
                continue

            dst = match.group("dst")
            left = self._parse_number(match.group("a"))
            right = self._parse_number(match.group("b"))
            op = match.group("op")

            folded_value = self._evaluate_binary(left, op, right)
            if folded_value is None:
                optimized.append(instruction)
                continue

            replacement = TACInstruction(f"{dst} = {self._format_number(folded_value)}")
            optimized.append(replacement)
            changes += 1

        return optimized, changes

    def _remove_dead_labels(self, instructions: List[TACInstruction]) -> tuple[List[TACInstruction], int]:
        referenced_labels = set()

        for instruction in instructions:
            text = instruction.text.strip()
            if text.startswith("goto "):
                referenced_labels.add(text.split(maxsplit=1)[1])
            elif text.startswith("ifFalse ") and " goto " in text:
                referenced_labels.add(text.split(" goto ", maxsplit=1)[1].strip())

        optimized: List[TACInstruction] = []
        changes = 0

        for instruction in instructions:
            text = instruction.text.strip()
            if text.startswith("label "):
                label = text.split(maxsplit=1)[1]
                if label not in referenced_labels:
                    changes += 1
                    continue
            optimized.append(instruction)

        return optimized, changes

    def _parse_number(self, lexeme: str) -> float | int:
        if "." in lexeme:
            return float(lexeme)
        return int(lexeme)

    def _format_number(self, value: float | int | bool) -> str:
        if isinstance(value, bool):
            return "1" if value else "0"
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)

    def _evaluate_binary(self, left: float | int, op: str, right: float | int) -> float | int | bool | None:
        try:
            if op == "+":
                return left + right
            if op == "-":
                return left - right
            if op == "*":
                return left * right
            if op == "/":
                return left / right
            if op == "<":
                return left < right
            if op == ">":
                return left > right
            if op == "<=":
                return left <= right
            if op == ">=":
                return left >= right
            if op == "==":
                return left == right
            if op == "!=":
                return left != right
        except ZeroDivisionError:
            return None
        return None


def print_optimized_tac(instructions: List[TACInstruction], changes: int) -> None:
    print("Optimized TAC")
    print("-------------")
    for instruction in instructions:
        print(instruction)
    print(f"\nOptimization changes: {changes}")
