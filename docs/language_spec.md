# RaZa Language Specification

RaZa is a statically typed mini-language designed for lexical, syntactic, and semantic analysis.

## 1. Keywords & Symbols

| RaZa | Role |
| :--- | :--- |
| `num` | integer type (`0`, `42`, `-7`) |
| `dec` | decimal / float type (`3.14`, `-2.5`) |
| `bool` | boolean type (`true`, `false`) |
| `text` | string type (`"hello"`) |
| `true`, `false` | boolean literals |
| `:` | assignment operator |
| `sys.in(id);` | read input into variable |
| `sys.out(expr);` | print expression |
| `if (cond) [ ... ]` | conditional block |
| `else [ ... ]` | alternative block |
| `while (cond) [ ... ]` | while loop |
| `for (id : a to b) [ ... ]` | inclusive range loop |
| `[` `]` | block delimiters |

## 2. Lexical Rules

Patterns are matched in priority order:

| Token Type | Pattern / Lexemes | Notes |
| :--- | :--- | :--- |
| `KEYWORD` | `sys.in`, `sys.out` | matched before identifiers |
| `KEYWORD` | `num`, `dec`, `bool`, `text`, `true`, `false`, `if`, `else`, `while`, `for`, `to` | exact word match |
| `ID` | `[a-zA-Z_][a-zA-Z0-9_]*` | non-keyword identifiers |
| `FLOAT_LIT` | `[0-9]+\.[0-9]+` | decimal numbers |
| `INT_LIT` | `[0-9]+` | whole numbers |
| `STRING_LIT` | `"(\\.|[^"\n])*"` | single-line quoted strings |
| `COMP_OP` | `==`, `!=`, `<=`, `>=`, `<`, `>` | comparison operators |
| `ASSIGN` | `:` | assignment |
| `ARITH_OP` | `+`, `-`, `*`, `/`, `%` | arithmetic operators |
| `LPAREN`, `RPAREN` | `(`, `)` | grouping and headers |
| `LBRACK`, `RBRACK` | `[`, `]` | block delimiters |
| `SEMI` | `;` | statement terminator |
| `EOF` | end of input | appended after scan |

Comments (`#[^\n]*` and `/*[\s\S]*?*/`) and whitespace are skipped and not emitted to the parser.

### Lexical Errors
- unrecognized character (e.g. `@`, `$`, `£`)
- unterminated string literal before newline or EOF
- unterminated multi-line comment (`/*` without `*/`)
- malformed number (e.g. `12.34.56` or `3.` followed by non-digit)

## 3. Formal LL(1) Grammar

```ebnf
Program      -> StmtList EOF
StmtList     -> Stmt StmtList | epsilon

Stmt         -> DeclStmt
              | AssignStmt
              | InputStmt
              | OutputStmt
              | IfStmt
              | WhileStmt
              | ForStmt

DeclStmt     -> Type ID DeclInit ";"
DeclInit     -> ":" Cond | epsilon
Type         -> "num" | "dec" | "bool" | "text"

AssignStmt   -> ID ":" Cond ";"
InputStmt    -> "sys.in" "(" ID ")" ";"
OutputStmt   -> "sys.out" "(" Cond ")" ";"

IfStmt       -> "if" "(" Cond ")" "[" StmtList "]" ElsePart
ElsePart     -> "else" "[" StmtList "]" | epsilon

WhileStmt    -> "while" "(" Cond ")" "[" StmtList "]"
ForStmt      -> "for" "(" ID ":" Expr "to" Expr ")" "[" StmtList "]"

Cond         -> Expr CondTail
CondTail     -> COMP_OP Expr | epsilon

Expr         -> Term ExprPrime
ExprPrime    -> ("+" | "-") Term ExprPrime | epsilon

Term         -> Factor TermPrime
TermPrime    -> ("*" | "/" | "%") Factor TermPrime | epsilon

Factor       -> "-" Factor
              | "(" Cond ")"
              | INT_LIT
              | FLOAT_LIT
              | STRING_LIT
              | "true"
              | "false"
              | ID
```

### Disjoint FIRST Sets for `Stmt`
- `DeclStmt`: `{ "num", "dec", "bool", "text" }`
- `AssignStmt`: `{ ID }`
- `InputStmt`: `{ "sys.in" }`
- `OutputStmt`: `{ "sys.out" }`
- `IfStmt`: `{ "if" }`
- `WhileStmt`: `{ "while" }`
- `ForStmt`: `{ "for" }`

Every production is free of left recursion, and explicit `[` `]` blocks remove dangling-else ambiguity.

## 4. Semantic Rules

- **Single global scope**: flat symbol table mapping `name -> Symbol(name, var_type, line, column)`.
- **Declarations**: redeclaring an existing variable is an error. Initializer expressions are checked before inserting the variable into the symbol table (so `num x : x + 1;` flags `x` as undeclared).
- **Undeclared use**: every variable in assignments, `sys.in`, `sys.out`, `for`, conditions, and expressions must already be declared.
- **Assignment compatibility**: exact match (`num <- num`, `dec <- dec`, `bool <- bool`, `text <- text`) or widening (`dec <- num`). Narrowing (`num <- dec`) and cross-category assignments are rejected.
- **Arithmetic**:
  - `+`, `-`, `*`, `/`: numeric operands (`num` or `dec`); if either is `dec`, result is `dec`, else `num`. `+` also supports `text + text -> text`.
  - `%`: both operands must be `num`, result is `num`.
  - unary `-`: operand must be `num` or `dec`, preserves type.
  - division or modulo by literal `0` or `0.0` is an error.
- **Comparisons**:
  - `<`, `<=`, `>`, `>=`: numeric operands (`num` or `dec`), result is `bool`.
  - `==`, `!=`: same type, or `num` with `dec`, result is `bool`.
- **Control flow**:
  - `if` and `while` conditions must evaluate to `bool`.
  - `for (id : a to b)` requires `id`, `a`, and `b` to all be `num`.
