# Viva Notes: Python Subset Compiler

## Project Objective

Build a modular compiler that accepts a restricted Python subset and produces intermediate code (TAC) and optional target assembly-like output.

## Supported Subset

- int, float, string variables
- Arithmetic: +, -, *, /
- Assignment
- if-else
- while
- print

## Excluded Features

- Classes
- Exceptions
- Decorators, generators, comprehensions, and advanced runtime features

## Compiler Architecture

1. Lexer: [lexer.py](lexer.py)
2. Parser/AST: [parser.py](parser.py)
3. Semantic Analyzer + Symbol Table: [semantic.py](semantic.py)
4. TAC Generator: [codegen.py](codegen.py)
5. TAC Optimizer: [optimizer.py](optimizer.py)
6. Target Code Generator: [targetgen.py](targetgen.py)
7. Integration CLI Driver: [main.py](main.py)

## Core Grammar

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

## Design Decisions

- Recursive descent parsing was chosen for readability and direct grammar mapping.
- INDENT/DEDENT tokens were implemented to preserve Python-style block syntax.
- Semantic checks are separated from parsing to keep syntax and meaning concerns decoupled.
- TAC uses explicit temporaries and labels for simple control-flow lowering.
- Optimization is kept lightweight and deterministic for academic clarity.

## Error Strategy

- Lexer: malformed literals, illegal characters, indentation errors
- Parser: unexpected tokens, invalid statement structure, missing delimiters
- Semantic: undefined variables, type mismatches, invalid operators
- Pipeline halts at first failing phase in integrated mode

## Demo Command Set

Run full pipeline:

python main.py samples/lexer_demo.py

Run individual phases:

python main.py samples/lexer_demo.py --phase lexer
python main.py samples/lexer_demo.py --phase parser
python main.py samples/lexer_demo.py --phase semantic
python main.py samples/lexer_demo.py --phase tac
python main.py samples/lexer_demo.py --phase opt
python main.py samples/lexer_demo.py --phase target

## Recommended Demo Inputs

- Valid baseline: [samples/lexer_demo.py](samples/lexer_demo.py)
- Semantic error case: [samples/semantic_invalid_undefined.py](samples/semantic_invalid_undefined.py)
- Optimization case: [samples/opt_demo.py](samples/opt_demo.py)

## Viva Talking Points

- Show how each phase transforms data structures.
- Explain why semantic analysis is required even after parsing succeeds.
- Demonstrate control-flow lowering in TAC with labels and conditional jumps.
- Show optimization impact on constant expressions.
- Show final assembly-like output as proof of backend mapping.
