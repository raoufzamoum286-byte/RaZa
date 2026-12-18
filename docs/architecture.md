# RaZa Compiler Architecture

## 1. Pipeline

```text
source code (str)
      |
      v
[1. lexer]    -> tokens: list[Token]
      |          errors: list[CompilerError]
      v
[2. parser]   -> program: ProgramNode (AST)
      |          errors: list[CompilerError]
      v
[3. checker]  -> symbols: dict[str, Symbol]
                 errors: list[CompilerError]
```

Execution stops after the first phase that reports errors so malformed tokens or partial ASTs do not trigger cascading false positives:

```text
[input] --(lex)--> [lexed]
[lexed] --(lex errors > 0)--> [done: errors]
[lexed] --(lex errors == 0, parse)--> [parsed]
[parsed] --(syntax errors > 0)--> [done: errors]
[parsed] --(syntax errors == 0, check)--> [checked]
[checked] --> [done: valid or errors]
```

## 2. Modules

- `compiler/tokens.py`: `Token` and `CompilerError` dataclasses.
- `compiler/lexer.py`: single-pass `O(n)` regex scanner with line/column tracking, comment skipping, and error collection.
- `compiler/syntax_tree.py`: lightweight AST node dataclasses and indented text formatter.
- `compiler/parser.py`: LL(1) recursive-descent parser with `match()` and panic-mode `synchronize()`.
- `compiler/checker.py`: single-pass AST visitor maintaining a flat `dict[str, Symbol]` symbol table and checking types and operations.
- `compiler/analyzer.py`: unified `analyze(source)` entry point returning a serializable dictionary for CLI/tests and the FastAPI server.
- `app.py`: FastAPI server exposing `GET /`, `GET /api/samples`, and `POST /api/analyze`.
- `static/`: split-pane HTML/CSS/JS frontend with an explicit UI state machine (`idle`, `analyzing`, `valid`, `errors`, `network_error`).
