from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List, Optional

from lexer import Token, tokenize_file


class ParserError(Exception):
    def __init__(self, message: str, token: Token):
        super().__init__(f"ParserError at {token.line}:{token.column} - {message}")
        self.message = message
        self.token = token


@dataclass(kw_only=True)
class ASTNode:
    node_type: str
    line: int | None = None
    column: int | None = None


@dataclass
class ProgramNode(ASTNode):
    statements: List[ASTNode] = field(default_factory=list)

    def __init__(self, statements: List[ASTNode], line: int | None = None, column: int | None = None):
        super().__init__(node_type="Program", line=line, column=column)
        self.statements = statements


@dataclass
class AssignNode(ASTNode):
    name: str
    expr: ASTNode

    def __init__(self, name: str, expr: ASTNode, line: int | None = None, column: int | None = None):
        super().__init__(node_type="Assign", line=line, column=column)
        self.name = name
        self.expr = expr


@dataclass
class PrintNode(ASTNode):
    expr: ASTNode

    def __init__(self, expr: ASTNode, line: int | None = None, column: int | None = None):
        super().__init__(node_type="Print", line=line, column=column)
        self.expr = expr


@dataclass
class IfNode(ASTNode):
    condition: ASTNode
    then_body: List[ASTNode]
    else_body: List[ASTNode]

    def __init__(
        self,
        condition: ASTNode,
        then_body: List[ASTNode],
        else_body: Optional[List[ASTNode]] = None,
        line: int | None = None,
        column: int | None = None,
    ):
        super().__init__(node_type="If", line=line, column=column)
        self.condition = condition
        self.then_body = then_body
        self.else_body = else_body or []


@dataclass
class WhileNode(ASTNode):
    condition: ASTNode
    body: List[ASTNode]

    def __init__(self, condition: ASTNode, body: List[ASTNode], line: int | None = None, column: int | None = None):
        super().__init__(node_type="While", line=line, column=column)
        self.condition = condition
        self.body = body


@dataclass
class BinOpNode(ASTNode):
    op: str
    left: ASTNode
    right: ASTNode

    def __init__(self, op: str, left: ASTNode, right: ASTNode, line: int | None = None, column: int | None = None):
        super().__init__(node_type="BinOp", line=line, column=column)
        self.op = op
        self.left = left
        self.right = right


@dataclass
class UnaryOpNode(ASTNode):
    op: str
    operand: ASTNode

    def __init__(self, op: str, operand: ASTNode, line: int | None = None, column: int | None = None):
        super().__init__(node_type="UnaryOp", line=line, column=column)
        self.op = op
        self.operand = operand


@dataclass
class LiteralNode(ASTNode):
    value: Any
    literal_type: str

    def __init__(self, value: Any, literal_type: str, line: int | None = None, column: int | None = None):
        super().__init__(node_type="Literal", line=line, column=column)
        self.value = value
        self.literal_type = literal_type


@dataclass
class IdentifierNode(ASTNode):
    name: str

    def __init__(self, name: str, line: int | None = None, column: int | None = None):
        super().__init__(node_type="Identifier", line=line, column=column)
        self.name = name


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.current = 0

    def parse(self) -> ProgramNode:
        statements = self._parse_statement_list(stop_types={"EOF"})
        self._consume("EOF", "Expected end of input")
        return ProgramNode(statements)

    def _parse_statement_list(self, stop_types: set[str]) -> List[ASTNode]:
        statements: List[ASTNode] = []

        while not self._check_any(stop_types):
            if self._match("NEWLINE"):
                continue
            statements.append(self._parse_statement())

        return statements

    def _parse_statement(self) -> ASTNode:
        if self._check("KEYWORD") and self._peek().value == "if":
            return self._parse_if_statement()

        if self._check("KEYWORD") and self._peek().value == "while":
            return self._parse_while_statement()

        if self._check("KEYWORD") and self._peek().value == "print":
            return self._parse_print_statement()

        if self._check("IDENTIFIER") and self._peek_next().type == "ASSIGN":
            return self._parse_assignment()

        raise ParserError("Unsupported or invalid statement", self._peek())

    def _parse_assignment(self) -> AssignNode:
        identifier = self._consume("IDENTIFIER", "Expected identifier for assignment")
        self._consume("ASSIGN", "Expected '=' in assignment")
        expr = self._parse_expression()
        self._consume("NEWLINE", "Expected newline after assignment")
        return AssignNode(identifier.value, expr, identifier.line, identifier.column)

    def _parse_print_statement(self) -> PrintNode:
        keyword = self._consume_keyword("print", "Expected 'print'")
        self._consume("LPAREN", "Expected '(' after print")
        expr = self._parse_expression()
        self._consume("RPAREN", "Expected ')' after print expression")
        self._consume("NEWLINE", "Expected newline after print statement")
        return PrintNode(expr, keyword.line, keyword.column)

    def _parse_if_statement(self) -> IfNode:
        keyword = self._consume_keyword("if", "Expected 'if'")
        condition = self._parse_expression()
        self._consume("COLON", "Expected ':' after if condition")
        self._consume("NEWLINE", "Expected newline after if header")
        then_body = self._parse_block()

        else_body: List[ASTNode] = []
        if self._check("KEYWORD") and self._peek().value == "else":
            self._consume_keyword("else", "Expected 'else'")
            self._consume("COLON", "Expected ':' after else")
            self._consume("NEWLINE", "Expected newline after else header")
            else_body = self._parse_block()

        return IfNode(condition, then_body, else_body, keyword.line, keyword.column)

    def _parse_while_statement(self) -> WhileNode:
        keyword = self._consume_keyword("while", "Expected 'while'")
        condition = self._parse_expression()
        self._consume("COLON", "Expected ':' after while condition")
        self._consume("NEWLINE", "Expected newline after while header")
        body = self._parse_block()
        return WhileNode(condition, body, keyword.line, keyword.column)

    def _parse_block(self) -> List[ASTNode]:
        self._consume("INDENT", "Expected indented block")
        body = self._parse_statement_list(stop_types={"DEDENT", "EOF"})
        self._consume("DEDENT", "Expected end of indented block")
        return body

    def _parse_expression(self) -> ASTNode:
        return self._parse_equality()

    def _parse_equality(self) -> ASTNode:
        expr = self._parse_relational()

        while self._match_any({"EQ", "NE"}):
            op_token = self._previous()
            op = op_token.value
            right = self._parse_relational()
            expr = BinOpNode(op, expr, right, op_token.line, op_token.column)

        return expr

    def _parse_relational(self) -> ASTNode:
        expr = self._parse_additive()

        while self._match_any({"LT", "GT", "LE", "GE"}):
            op_token = self._previous()
            op = op_token.value
            right = self._parse_additive()
            expr = BinOpNode(op, expr, right, op_token.line, op_token.column)

        return expr

    def _parse_additive(self) -> ASTNode:
        expr = self._parse_multiplicative()

        while self._match_any({"PLUS", "MINUS"}):
            op_token = self._previous()
            op = op_token.value
            right = self._parse_multiplicative()
            expr = BinOpNode(op, expr, right, op_token.line, op_token.column)

        return expr

    def _parse_multiplicative(self) -> ASTNode:
        expr = self._parse_unary()

        while self._match_any({"STAR", "SLASH"}):
            op_token = self._previous()
            op = op_token.value
            right = self._parse_unary()
            expr = BinOpNode(op, expr, right, op_token.line, op_token.column)

        return expr

    def _parse_unary(self) -> ASTNode:
        if self._match("MINUS"):
            op_token = self._previous()
            op = op_token.value
            operand = self._parse_unary()
            return UnaryOpNode(op, operand, op_token.line, op_token.column)

        return self._parse_primary()

    def _parse_primary(self) -> ASTNode:
        token = self._peek()

        if self._match("INT"):
            return LiteralNode(int(token.value), "int", token.line, token.column)

        if self._match("FLOAT"):
            return LiteralNode(float(token.value), "float", token.line, token.column)

        if self._match("STRING"):
            return LiteralNode(token.value, "string", token.line, token.column)

        if self._match("IDENTIFIER"):
            return IdentifierNode(token.value, token.line, token.column)

        if self._match("LPAREN"):
            expr = self._parse_expression()
            self._consume("RPAREN", "Expected ')' after expression")
            return expr

        raise ParserError("Expected expression", self._peek())

    def _match(self, token_type: str) -> bool:
        if self._check(token_type):
            self._advance()
            return True
        return False

    def _match_any(self, token_types: set[str]) -> bool:
        for token_type in token_types:
            if self._check(token_type):
                self._advance()
                return True
        return False

    def _consume(self, token_type: str, message: str) -> Token:
        if self._check(token_type):
            return self._advance()
        raise ParserError(message, self._peek())

    def _consume_keyword(self, keyword: str, message: str) -> Token:
        if self._check("KEYWORD") and self._peek().value == keyword:
            return self._advance()
        raise ParserError(message, self._peek())

    def _check(self, token_type: str) -> bool:
        if self._is_at_end() and token_type != "EOF":
            return False
        return self._peek().type == token_type

    def _check_any(self, token_types: set[str]) -> bool:
        return self._peek().type in token_types

    def _advance(self) -> Token:
        if not self._is_at_end():
            self.current += 1
        return self._previous()

    def _is_at_end(self) -> bool:
        return self._peek().type == "EOF"

    def _peek(self) -> Token:
        return self.tokens[self.current]

    def _peek_next(self) -> Token:
        if self.current + 1 >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[self.current + 1]

    def _previous(self) -> Token:
        return self.tokens[self.current - 1]


def parse_tokens(tokens: List[Token]) -> ProgramNode:
    return Parser(tokens).parse()


def parse_file(path: str) -> ProgramNode:
    tokens = tokenize_file(path)
    return parse_tokens(tokens)


def ast_to_dict(node: ASTNode) -> dict[str, Any]:
    if isinstance(node, ProgramNode):
        return {"type": node.node_type, "statements": [ast_to_dict(stmt) for stmt in node.statements]}

    if isinstance(node, AssignNode):
        return {"type": node.node_type, "name": node.name, "expr": ast_to_dict(node.expr)}

    if isinstance(node, PrintNode):
        return {"type": node.node_type, "expr": ast_to_dict(node.expr)}

    if isinstance(node, IfNode):
        return {
            "type": node.node_type,
            "condition": ast_to_dict(node.condition),
            "then_body": [ast_to_dict(stmt) for stmt in node.then_body],
            "else_body": [ast_to_dict(stmt) for stmt in node.else_body],
        }

    if isinstance(node, WhileNode):
        return {
            "type": node.node_type,
            "condition": ast_to_dict(node.condition),
            "body": [ast_to_dict(stmt) for stmt in node.body],
        }

    if isinstance(node, BinOpNode):
        return {
            "type": node.node_type,
            "op": node.op,
            "left": ast_to_dict(node.left),
            "right": ast_to_dict(node.right),
        }

    if isinstance(node, UnaryOpNode):
        return {"type": node.node_type, "op": node.op, "operand": ast_to_dict(node.operand)}

    if isinstance(node, LiteralNode):
        return {"type": node.node_type, "value": node.value, "literal_type": node.literal_type}

    if isinstance(node, IdentifierNode):
        return {"type": node.node_type, "name": node.name}

    raise TypeError(f"Unsupported AST node: {type(node).__name__}")


def pretty_print_ast(node: ASTNode, indent: int = 0) -> None:
    prefix = "  " * indent

    if isinstance(node, ProgramNode):
        print(f"{prefix}Program")
        for stmt in node.statements:
            pretty_print_ast(stmt, indent + 1)
        return

    if isinstance(node, AssignNode):
        print(f"{prefix}Assign(name={node.name})")
        pretty_print_ast(node.expr, indent + 1)
        return

    if isinstance(node, PrintNode):
        print(f"{prefix}Print")
        pretty_print_ast(node.expr, indent + 1)
        return

    if isinstance(node, IfNode):
        print(f"{prefix}If")
        print(f"{prefix}  Condition:")
        pretty_print_ast(node.condition, indent + 2)
        print(f"{prefix}  Then:")
        for stmt in node.then_body:
            pretty_print_ast(stmt, indent + 2)
        if node.else_body:
            print(f"{prefix}  Else:")
            for stmt in node.else_body:
                pretty_print_ast(stmt, indent + 2)
        return

    if isinstance(node, WhileNode):
        print(f"{prefix}While")
        print(f"{prefix}  Condition:")
        pretty_print_ast(node.condition, indent + 2)
        print(f"{prefix}  Body:")
        for stmt in node.body:
            pretty_print_ast(stmt, indent + 2)
        return

    if isinstance(node, BinOpNode):
        print(f"{prefix}BinOp(op={node.op})")
        pretty_print_ast(node.left, indent + 1)
        pretty_print_ast(node.right, indent + 1)
        return

    if isinstance(node, UnaryOpNode):
        print(f"{prefix}UnaryOp(op={node.op})")
        pretty_print_ast(node.operand, indent + 1)
        return

    if isinstance(node, LiteralNode):
        print(f"{prefix}Literal(type={node.literal_type}, value={node.value!r})")
        return

    if isinstance(node, IdentifierNode):
        print(f"{prefix}Identifier(name={node.name})")
        return

    raise TypeError(f"Unsupported AST node: {type(node).__name__}")


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser(description="Parser for Python subset compiler")
    cli.add_argument("source_file", help="Path to subset Python source file")
    args = cli.parse_args()

    try:
        ast_root = parse_file(args.source_file)
        pretty_print_ast(ast_root)
    except ParserError as exc:
        print(exc)
