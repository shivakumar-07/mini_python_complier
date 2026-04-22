# Python Subset Compiler (Academic Project)

This project implements a modular compiler for a restricted subset of Python.

## Supported Features

- Variables with types: int, float, string
- Arithmetic operations: +, -, *, /
- Assignment statements
- if-else statements
- while loops
- print statements

## Not Supported

- Classes
- Exceptions
- Decorators, generators, and other advanced Python features

## Compiler Pipeline

1. Lexical Analysis ([lexer.py](lexer.py))
- Tokenizes source code
- Produces tokens with line and column metadata
- Emits INDENT/DEDENT/NEWLINE/EOF for block structure

2. Syntax Analysis ([parser.py](parser.py))
- Uses recursive descent parsing based on CFG rules
- Builds an AST

3. Semantic Analysis ([semantic.py](semantic.py))
- Builds symbol table
- Validates declaration-before-use
- Performs type checking and assignment compatibility checks
- Handles block scopes and controlled symbol propagation

4. Intermediate Code Generation ([codegen.py](codegen.py))
- Generates three-address code (TAC)
- Uses temporary variables t1, t2, ...
- Uses labels L1, L2, ... for control flow

5. Optimization ([optimizer.py](optimizer.py))
- Constant folding for numeric expressions in TAC
- Dead label elimination for labels never targeted by jumps

6. Target Code Generation ([targetgen.py](targetgen.py))
- Converts optimized TAC into simple assembly-like instructions
- Emits instructions such as MOV, LOAD, ADD, SUB, JMP, JZ, and PRINT

7. Integration Driver ([main.py](main.py))
- Runs any single phase or full pipeline

## Grammar (Simplified)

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

- Lexer errors: invalid characters, bad literals, inconsistent indentation
- Parser errors: invalid statement form, missing punctuation, malformed blocks
- Semantic errors: undefined variables, type mismatches, invalid operators

Each phase reports errors with a phase-specific message. Semantic diagnostics include source line/column when location metadata is available.

## Run Instructions

Use Python 3.10+.

Run complete pipeline:

python main.py samples/lexer_demo.py

Run a specific phase:

python main.py samples/lexer_demo.py --phase lexer
python main.py samples/lexer_demo.py --phase parser
python main.py samples/lexer_demo.py --phase semantic
python main.py samples/lexer_demo.py --phase tac
python main.py samples/lexer_demo.py --phase opt
python main.py samples/lexer_demo.py --phase target

## Sample Inputs

- Valid example: [samples/lexer_demo.py](samples/lexer_demo.py)
- Semantic error example: [samples/semantic_invalid_undefined.py](samples/semantic_invalid_undefined.py)
- Optimization example: [samples/opt_demo.py](samples/opt_demo.py)
- Parser error example: [samples/parser_invalid_missing_colon.py](samples/parser_invalid_missing_colon.py)
- Semantic type error example: [samples/semantic_invalid_type.py](samples/semantic_invalid_type.py)

## Expected Phase Outputs

- Tokens list
- AST (structured print)
- Symbol table
- TAC instructions
- Optimized TAC
- Target assembly-like code

## Automated Testing

Run all tests:

python tests/test_runner.py

The test suite validates successful compilation paths and expected failure paths (parser and semantic errors).

## Academic Report

For final submission documentation, refer to [PROJECT_REPORT.md](PROJECT_REPORT.md) and [VIVA_NOTES.md](VIVA_NOTES.md).
