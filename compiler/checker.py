from dataclasses import dataclass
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


numeric_types = {"num", "dec"}


@dataclass
class Symbol:
    name: str
    var_type: str
    line: int
    column: int

    def to_dict(self):
        return {
            "name": self.name,
            "type": self.var_type,
            "line": self.line,
            "column": self.column,
        }


def is_assignable(target_type, value_type):
    if target_type == value_type:
        return True
    if target_type == "dec" and value_type == "num":
        return True
    return False


def is_zero_literal(node):
    if isinstance(node, UnaryOpNode) and node.op == "-":
        return is_zero_literal(node.operand)
    if isinstance(node, LiteralNode) and node.lit_type in numeric_types:
        return float(node.value) == 0.0
    return False


class Checker:
    def __init__(self):
        self.symbols = {}
        self.errors = []

    def error(self, message, line, column):
        self.errors.append(CompilerError("semantic", message, line, column))

    def check_program(self, program):
        for stmt in program.statements:
            self.check_stmt(stmt)

    def check_stmt(self, stmt):
        if isinstance(stmt, DeclNode):
            self.check_decl(stmt)
        elif isinstance(stmt, AssignNode):
            self.check_assign(stmt)
        elif isinstance(stmt, InputNode):
            self.check_input(stmt)
        elif isinstance(stmt, OutputNode):
            self.check_expr(stmt.expr)
        elif isinstance(stmt, IfNode):
            self.check_if(stmt)
        elif isinstance(stmt, WhileNode):
            self.check_while(stmt)
        elif isinstance(stmt, ForNode):
            self.check_for(stmt)

    def check_decl(self, node):
        # evaluate initializer before inserting so 'num x : x + 1;' flags x as undeclared
        init_type = None
        if node.value is not None:
            init_type = self.check_expr(node.value)

        if node.name in self.symbols:
            prev = self.symbols[node.name]
            self.error(
                f"variable '{node.name}' already declared at line {prev.line}",
                node.line,
                node.column,
            )
            return

        if init_type is not None and not is_assignable(node.var_type, init_type):
            self.error(
                f"cannot assign {init_type} to {node.var_type} variable '{node.name}'",
                node.line,
                node.column,
            )

        self.symbols[node.name] = Symbol(node.name, node.var_type, node.line, node.column)

    def check_assign(self, node):
        value_type = self.check_expr(node.value)
        if node.name not in self.symbols:
            self.error(f"undeclared variable '{node.name}'", node.line, node.column)
            return

        target_type = self.symbols[node.name].var_type
        if value_type is not None and not is_assignable(target_type, value_type):
            self.error(
                f"cannot assign {value_type} to {target_type} variable '{node.name}'",
                node.line,
                node.column,
            )

    def check_input(self, node):
        if node.name not in self.symbols:
            self.error(f"undeclared variable '{node.name}'", node.line, node.column)

    def check_if(self, node):
        cond_type = self.check_expr(node.cond)
        if cond_type is not None and cond_type != "bool":
            self.error(f"if condition must be bool, got {cond_type}", node.line, node.column)
        for stmt in node.then_body:
            self.check_stmt(stmt)
        for stmt in node.else_body:
            self.check_stmt(stmt)

    def check_while(self, node):
        cond_type = self.check_expr(node.cond)
        if cond_type is not None and cond_type != "bool":
            self.error(f"while condition must be bool, got {cond_type}", node.line, node.column)
        for stmt in node.body:
            self.check_stmt(stmt)

    def check_for(self, node):
        if node.var_name not in self.symbols:
            self.error(f"undeclared loop variable '{node.var_name}'", node.line, node.column)
        else:
            var_type = self.symbols[node.var_name].var_type
            if var_type != "num":
                self.error(
                    f"for loop variable '{node.var_name}' must be num, got {var_type}",
                    node.line,
                    node.column,
                )

        start_type = self.check_expr(node.start)
        if start_type is not None and start_type != "num":
            self.error(f"for start bound must be num, got {start_type}", node.line, node.column)

        end_type = self.check_expr(node.end)
        if end_type is not None and end_type != "num":
            self.error(f"for end bound must be num, got {end_type}", node.line, node.column)

        for stmt in node.body:
            self.check_stmt(stmt)

    def check_expr(self, node):
        if isinstance(node, LiteralNode):
            return node.lit_type

        if isinstance(node, VarNode):
            if node.name not in self.symbols:
                self.error(f"undeclared variable '{node.name}'", node.line, node.column)
                return None
            return self.symbols[node.name].var_type

        if isinstance(node, UnaryOpNode):
            op_type = self.check_expr(node.operand)
            if op_type is None:
                return None
            if op_type not in numeric_types:
                self.error(
                    f"unary '-' requires num or dec, got {op_type}",
                    node.line,
                    node.column,
                )
                return None
            return op_type

        if isinstance(node, BinOpNode):
            left_type = self.check_expr(node.left)
            right_type = self.check_expr(node.right)
            if left_type is None or right_type is None:
                return None

            op = node.op

            if op in ("/", "%") and is_zero_literal(node.right):
                kind = "division" if op == "/" else "modulo"
                self.error(f"{kind} by zero", node.line, node.column)
                return None

            if op == "+":
                if left_type == "text" and right_type == "text":
                    return "text"
                if left_type in numeric_types and right_type in numeric_types:
                    return "dec" if "dec" in (left_type, right_type) else "num"
                self.error(
                    f"invalid operands for '+': {left_type} and {right_type}",
                    node.line,
                    node.column,
                )
                return None

            if op in ("-", "*", "/"):
                if left_type in numeric_types and right_type in numeric_types:
                    return "dec" if "dec" in (left_type, right_type) else "num"
                self.error(
                    f"invalid operands for '{op}': {left_type} and {right_type}",
                    node.line,
                    node.column,
                )
                return None

            if op == "%":
                if left_type == "num" and right_type == "num":
                    return "num"
                self.error(
                    f"operator '%' requires num operands, got {left_type} and {right_type}",
                    node.line,
                    node.column,
                )
                return None

            if op in ("<", "<=", ">", ">="):
                if left_type in numeric_types and right_type in numeric_types:
                    return "bool"
                self.error(
                    f"operator '{op}' requires num or dec operands, got {left_type} and {right_type}",
                    node.line,
                    node.column,
                )
                return None

            if op in ("==", "!="):
                compatible = left_type == right_type or (
                    left_type in numeric_types and right_type in numeric_types
                )
                if compatible:
                    return "bool"
                self.error(
                    f"cannot compare {left_type} and {right_type} with '{op}'",
                    node.line,
                    node.column,
                )
                return None

        return None


def check(program):
    checker = Checker()
    checker.check_program(program)
    return checker.symbols, checker.errors
