# Mini Project Report

## Title

Compiler for a Subset of Python with Intermediate and Target Code Generation

## Abstract

This project implements a modular compiler for a restricted subset of Python. The compiler performs lexical analysis, syntax analysis, semantic analysis, intermediate representation generation using three-address code (TAC), basic optimization, and simple assembly-like target code generation. The objective is to demonstrate how source code is transformed through each compiler phase in a clear and educational way suitable for academic evaluation.

## Objectives

- Implement a working compiler pipeline for a constrained language subset.
- Demonstrate all mandatory compiler phases with clear outputs.
- Include robust error handling for lexical, syntax, and semantic issues.
- Produce TAC and a backend target representation.
- Provide sample programs and automated tests for validation.

## Problem Statement

Students often learn compiler theory phase by phase without seeing an executable end-to-end system. This project addresses that gap by building a complete compiler workflow that accepts source code, validates correctness, and transforms it into lower-level representations.

## Scope

### Supported Features

- Variables: int, float, string
- Arithmetic operations: +, -, *, /
- Assignment statements
- if-else statements
- while loops
- print statements

### Out of Scope

- Classes and object-oriented features
- Exceptions and advanced runtime behavior
- Decorators, generators, comprehensions, and metaprogramming

## System Architecture

- [lexer.py](lexer.py): token generation with INDENT/DEDENT support
- [parser.py](parser.py): recursive descent parser and AST construction
- [semantic.py](semantic.py): type checking, symbol table, scope management
- [codegen.py](codegen.py): TAC generation with temporaries and labels
- [optimizer.py](optimizer.py): constant folding and dead label elimination
- [targetgen.py](targetgen.py): TAC to simple assembly-like mapping
- [main.py](main.py): integrated CLI to run phase-wise or full pipeline

## Methodology

1. Define language subset and grammar.
2. Build lexer with line and column metadata.
3. Implement parser based on precedence-aware recursive descent.
4. Build semantic analyzer with declaration and type checks.
5. Generate TAC from validated AST.
6. Apply lightweight optimization passes.
7. Translate optimized TAC to assembly-like code.
8. Validate using sample programs and automated tests.

## Grammar Summary

program -> stmt_list EOF

stmt_list -> statement stmt_list | epsilon

statement -> assignment | print_stmt | if_stmt | while_stmt

assignment -> IDENTIFIER ASSIGN expression NEWLINE

print_stmt -> print LPAREN expression RPAREN NEWLINE

if_stmt -> if expression COLON NEWLINE block else_opt

else_opt -> else COLON NEWLINE block | epsilon

while_stmt -> while expression COLON NEWLINE block

block -> INDENT stmt_list DEDENT

expression -> equality

equality -> relational ((== | !=) relational)*

relational -> additive ((< | > | <= | >=) additive)*

additive -> multiplicative ((+ | -) multiplicative)*

multiplicative -> unary ((* | /) unary)*

unary -> MINUS unary | primary

primary -> INT | FLOAT | STRING | IDENTIFIER | LPAREN expression RPAREN

## Error Handling

- Lexical errors: invalid characters, malformed literals, indentation violations
- Parser errors: malformed statements, missing delimiters, invalid block syntax
- Semantic errors: undefined variables, incompatible operand types, invalid assignments

Semantic errors include source positions when available to improve debugging quality.

## Testing and Validation

- Sample programs in [samples/lexer_demo.py](samples/lexer_demo.py), [samples/opt_demo.py](samples/opt_demo.py), [samples/semantic_invalid_undefined.py](samples/semantic_invalid_undefined.py), [samples/semantic_invalid_type.py](samples/semantic_invalid_type.py), [samples/parser_invalid_missing_colon.py](samples/parser_invalid_missing_colon.py)
- Automated test runner in [tests/test_runner.py](tests/test_runner.py)

Run tests:

python tests/test_runner.py

## Results

The compiler successfully produces:

- Token stream
- AST
- Symbol table
- TAC
- Optimized TAC
- Assembly-like target code

It also correctly reports lexical, syntax, and semantic failures for invalid inputs.

## Complexity Discussion

Let $n$ be the number of tokens and AST nodes.

- Lexing: $O(n)$
- Parsing: $O(n)$
- Semantic analysis: $O(n)$ average-case (symbol table operations)
- TAC generation: $O(n)$
- Basic optimization: $O(n)$
- Target generation: $O(n)$

Total pipeline complexity is approximately linear for the supported subset.

## Limitations

- No function declarations/calls in current baseline
- No boolean operators like and/or/not
- No advanced optimization passes such as common subexpression elimination
- Target code is educational assembly-like output, not real machine code

## Future Enhancements

- Add simple function support and return statements
- Introduce constant propagation and branch simplification
- Add visualization for tokens, AST, and control-flow graph
- Emit executable bytecode for a small virtual machine

## Conclusion

The project demonstrates a complete and practical compiler workflow for a Python subset and meets core compiler construction goals. It is suitable for academic presentation because it combines theory (grammar, semantics, IR) with an executable implementation and test-backed validation.
