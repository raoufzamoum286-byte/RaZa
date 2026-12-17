from .tokens import CompilerError
from .syntax_tree import (
    ProgramNode,
    DeclNode,
    AssignNode,
    InputNode,
    OutputNode,
    IfNode,
    WhileNode,
    ForNode,
    BinOpNode,
    UnaryOpNode,
    LiteralNode,
    VarNode,
)


type_keywords = {"num", "dec", "bool", "text"}
stmt_start_keywords = type_keywords | {"sys.in", "sys.out", "if", "while", "for"}


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errors = []

    def current(self):
        return self.tokens[self.pos]

    def error(self, message, tok=None):
        if tok is None:
            tok = self.current()
        self.errors.append(CompilerError("syntax", message, tok.line, tok.column))

    def match(self, expected_type, expected_value=None):
        tok = self.current()
        if tok.type == expected_type and (
            expected_value is None or tok.value == expected_value
        ):
            self.pos += 1
            return tok

        wanted = f"'{expected_value}'" if expected_value is not None else expected_type.lower()
        got = tok.value if tok.value else "end of input"
        self.error(f"expected {wanted}, got '{got}'", tok)
        return None

    def synchronize(self):
        # advance to a safe statement boundary to collect multiple errors
        while self.current().type != "EOF":
            tok = self.current()
            if tok.type == "SEMI":
                self.pos += 1
                return
            if tok.type == "RBRACK":
                return
            if tok.type == "KEYWORD" and tok.value in stmt_start_keywords:
                return
            self.pos += 1

    def parse_program(self):
        stmts = self.parse_stmt_list({"EOF"})
        if self.current().type != "EOF":
            tok = self.current()
            self.error(f"unexpected token '{tok.value}'", tok)
        return ProgramNode(stmts)

    def parse_stmt_list(self, stop_types):
        stmts = []
        while self.current().type not in stop_types:
            start_pos = self.pos
            stmt = self.parse_stmt()
            if stmt is not None:
                stmts.append(stmt)
            elif self.pos == start_pos:
                self.pos += 1
                self.synchronize()
        return stmts

    def parse_stmt(self):
        tok = self.current()

        if tok.type == "KEYWORD" and tok.value in type_keywords:
            return self.parse_decl()
        if tok.type == "ID":
            return self.parse_assign()
        if tok.type == "KEYWORD" and tok.value == "sys.in":
            return self.parse_input()
        if tok.type == "KEYWORD" and tok.value == "sys.out":
            return self.parse_output()
        if tok.type == "KEYWORD" and tok.value == "if":
            return self.parse_if()
        if tok.type == "KEYWORD" and tok.value == "while":
            return self.parse_while()
        if tok.type == "KEYWORD" and tok.value == "for":
            return self.parse_for()

        got = tok.value if tok.value else "end of input"
        self.error(f"unexpected token '{got}' at start of statement", tok)
        self.pos += 1
        self.synchronize()
        return None

    def parse_decl(self):
        type_tok = self.match("KEYWORD")
        name_tok = self.match("ID")
        if name_tok is None:
            self.synchronize()
            return None

        init_expr = None
        if self.current().type == "ASSIGN":
            self.pos += 1
            init_expr = self.parse_cond()
            if init_expr is None:
                self.synchronize()
                return None

        if self.match("SEMI") is None:
            self.synchronize()
            return None

        return DeclNode(type_tok.value, name_tok.value, init_expr, name_tok.line, name_tok.column)

    def parse_assign(self):
        name_tok = self.match("ID")
        if self.match("ASSIGN") is None:
            self.synchronize()
            return None

        expr = self.parse_cond()
        if expr is None:
            self.synchronize()
            return None

        if self.match("SEMI") is None:
            self.synchronize()
            return None

        return AssignNode(name_tok.value, expr, name_tok.line, name_tok.column)

    def parse_input(self):
        kw_tok = self.match("KEYWORD", "sys.in")
        if self.match("LPAREN") is None:
            self.synchronize()
            return None
        name_tok = self.match("ID")
        if name_tok is None:
            self.synchronize()
            return None
        if self.match("RPAREN") is None or self.match("SEMI") is None:
            self.synchronize()
            return None
        return InputNode(name_tok.value, kw_tok.line, kw_tok.column)

    def parse_output(self):
        kw_tok = self.match("KEYWORD", "sys.out")
        if self.match("LPAREN") is None:
            self.synchronize()
            return None
        expr = self.parse_cond()
        if expr is None:
            self.synchronize()
            return None
        if self.match("RPAREN") is None or self.match("SEMI") is None:
            self.synchronize()
            return None
        return OutputNode(expr, kw_tok.line, kw_tok.column)

    def parse_block(self):
        if self.match("LBRACK") is None:
            return None
        stmts = self.parse_stmt_list({"RBRACK", "EOF"})
        if self.match("RBRACK") is None:
            return None
        return stmts

    def parse_if(self):
        kw_tok = self.match("KEYWORD", "if")
        if self.match("LPAREN") is None:
            self.synchronize()
            return None
        cond = self.parse_cond()
        if cond is None or self.match("RPAREN") is None:
            self.synchronize()
            return None

        then_body = self.parse_block()
        if then_body is None:
            self.synchronize()
            return None

        else_body = []
        if self.current().type == "KEYWORD" and self.current().value == "else":
            self.pos += 1
            else_body = self.parse_block()
            if else_body is None:
                self.synchronize()
                return None

        return IfNode(cond, then_body, else_body, kw_tok.line, kw_tok.column)

    def parse_while(self):
        kw_tok = self.match("KEYWORD", "while")
        if self.match("LPAREN") is None:
            self.synchronize()
            return None
        cond = self.parse_cond()
        if cond is None or self.match("RPAREN") is None:
            self.synchronize()
            return None

        body = self.parse_block()
        if body is None:
            self.synchronize()
            return None

        return WhileNode(cond, body, kw_tok.line, kw_tok.column)

    def parse_for(self):
        kw_tok = self.match("KEYWORD", "for")
        if self.match("LPAREN") is None:
            self.synchronize()
            return None
        name_tok = self.match("ID")
        if name_tok is None or self.match("ASSIGN") is None:
            self.synchronize()
            return None
        start_expr = self.parse_expr()
        if start_expr is None or self.match("KEYWORD", "to") is None:
            self.synchronize()
            return None
        end_expr = self.parse_expr()
        if end_expr is None or self.match("RPAREN") is None:
            self.synchronize()
            return None

        body = self.parse_block()
        if body is None:
            self.synchronize()
            return None

        return ForNode(name_tok.value, start_expr, end_expr, body, kw_tok.line, kw_tok.column)

    def parse_cond(self):
        left = self.parse_expr()
        if left is None:
            return None
        if self.current().type == "COMP_OP":
            op_tok = self.current()
            self.pos += 1
            right = self.parse_expr()
            if right is None:
                return None
            return BinOpNode(op_tok.value, left, right, op_tok.line, op_tok.column)
        return left

    def parse_expr(self):
        left = self.parse_term()
        if left is None:
            return None
        while self.current().type == "ARITH_OP" and self.current().value in ("+", "-"):
            op_tok = self.current()
            self.pos += 1
            right = self.parse_term()
            if right is None:
                return None
            left = BinOpNode(op_tok.value, left, right, op_tok.line, op_tok.column)
        return left

    def parse_term(self):
        left = self.parse_factor()
        if left is None:
            return None
        while self.current().type == "ARITH_OP" and self.current().value in ("*", "/", "%"):
            op_tok = self.current()
            self.pos += 1
            right = self.parse_factor()
            if right is None:
                return None
            left = BinOpNode(op_tok.value, left, right, op_tok.line, op_tok.column)
        return left

    def parse_factor(self):
        tok = self.current()

        if tok.type == "ARITH_OP" and tok.value == "-":
            self.pos += 1
            operand = self.parse_factor()
            if operand is None:
                return None
            return UnaryOpNode("-", operand, tok.line, tok.column)

        if tok.type == "LPAREN":
            self.pos += 1
            expr = self.parse_cond()
            if expr is None or self.match("RPAREN") is None:
                return None
            return expr

        if tok.type == "INT_LIT":
            self.pos += 1
            return LiteralNode("num", tok.value, tok.line, tok.column)

        if tok.type == "FLOAT_LIT":
            self.pos += 1
            return LiteralNode("dec", tok.value, tok.line, tok.column)

        if tok.type == "STRING_LIT":
            self.pos += 1
            return LiteralNode("text", tok.value, tok.line, tok.column)

        if tok.type == "KEYWORD" and tok.value in ("true", "false"):
            self.pos += 1
            return LiteralNode("bool", tok.value, tok.line, tok.column)

        if tok.type == "ID":
            self.pos += 1
            return VarNode(tok.value, tok.line, tok.column)

        got = tok.value if tok.value else "end of input"
        self.error(f"expected expression, got '{got}'", tok)
        return None


def parse(tokens):
    parser = Parser(tokens)
    program = parser.parse_program()
    return program, parser.errors
