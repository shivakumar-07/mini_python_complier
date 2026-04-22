from __future__ import annotations

from typing import List

from codegen import TACInstruction


class TargetCodeGenerator:
    """Converts TAC instructions into a simple assembly-like target language."""

    def generate(self, instructions: List[TACInstruction]) -> List[str]:
        output: List[str] = []

        for instruction in instructions:
            text = instruction.text.strip()

            if text.startswith("label "):
                label = text.split(maxsplit=1)[1]
                output.append(f"{label}:")
                continue

            if text.startswith("goto "):
                label = text.split(maxsplit=1)[1]
                output.append(f"JMP {label}")
                continue

            if text.startswith("ifFalse ") and " goto " in text:
                cond = text[len("ifFalse ") : text.index(" goto ")].strip()
                label = text.split(" goto ", maxsplit=1)[1].strip()
                output.append(f"JZ {cond}, {label}")
                continue

            if text.startswith("print "):
                operand = text.split(maxsplit=1)[1]
                output.append(f"PRINT {operand}")
                continue

            if "=" in text:
                output.extend(self._translate_assignment(text))
                continue

            output.append(f"; UNHANDLED {text}")

        return output

    def _translate_assignment(self, text: str) -> List[str]:
        dst, rhs = [part.strip() for part in text.split("=", maxsplit=1)]

        unary_ops = ("-",)
        binary_ops = [" + ", " - ", " * ", " / ", " < ", " > ", " <= ", " >= ", " == ", " != "]

        for marker in binary_ops:
            if marker in rhs:
                left, right = [part.strip() for part in rhs.split(marker, maxsplit=1)]
                op = marker.strip()
                opcode = self._map_op(op)
                return [f"LOAD {left}", f"{opcode} {right}", f"STORE {dst}"]

        if rhs and rhs[0] in unary_ops and len(rhs) > 1 and not rhs[1].isspace():
            operand = rhs[1:].strip()
            return ["LOAD 0", f"SUB {operand}", f"STORE {dst}"]

        return [f"MOV {dst}, {rhs}"]

    def _map_op(self, op: str) -> str:
        mapping = {
            "+": "ADD",
            "-": "SUB",
            "*": "MUL",
            "/": "DIV",
            "<": "CMP_LT",
            ">": "CMP_GT",
            "<=": "CMP_LE",
            ">=": "CMP_GE",
            "==": "CMP_EQ",
            "!=": "CMP_NE",
        }
        return mapping[op]


def print_target_code(lines: List[str]) -> None:
    print("Target Code")
    print("-----------")
    for line in lines:
        print(line)
