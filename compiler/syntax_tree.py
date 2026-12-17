from dataclasses import dataclass, field


@dataclass
class ProgramNode:
    statements: list = field(default_factory=list)


@dataclass
class DeclNode:
    var_type: str
    name: str
    value: object
    line: int
    column: int


@dataclass
class AssignNode:
    name: str
    value: object
    line: int
    column: int


@dataclass
class InputNode:
    name: str
    line: int
    column: int


@dataclass
class OutputNode:
    expr: object
    line: int
    column: int


@dataclass
class IfNode:
    cond: object
    then_body: list
    else_body: list
    line: int
    column: int


@dataclass
class WhileNode:
    cond: object
    body: list
    line: int
    column: int


@dataclass
class ForNode:
    var_name: str
    start: object
    end: object
    body: list
    line: int
    column: int


@dataclass
class BinOpNode:
    op: str
    left: object
    right: object
    line: int
    column: int


@dataclass
class UnaryOpNode:
    op: str
    operand: object
    line: int
    column: int


@dataclass
class LiteralNode:
    lit_type: str
    value: str
    line: int
    column: int


@dataclass
class VarNode:
    name: str
    line: int
    column: int


def format_ast(node, indent=0):
    if node is None:
        return ""

    pad = "  " * indent
    lines = []

    if isinstance(node, ProgramNode):
        lines.append(f"{pad}program")
        for stmt in node.statements:
            lines.append(format_ast(stmt, indent + 1))
    elif isinstance(node, DeclNode):
        lines.append(f"{pad}decl {node.var_type} {node.name}")
        if node.value is not None:
            lines.append(format_ast(node.value, indent + 1))
    elif isinstance(node, AssignNode):
        lines.append(f"{pad}assign {node.name}")
        lines.append(format_ast(node.value, indent + 1))
    elif isinstance(node, InputNode):
        lines.append(f"{pad}sys.in {node.name}")
    elif isinstance(node, OutputNode):
        lines.append(f"{pad}sys.out")
        lines.append(format_ast(node.expr, indent + 1))
    elif isinstance(node, IfNode):
        lines.append(f"{pad}if")
        lines.append(format_ast(node.cond, indent + 1))
        lines.append(f"{pad}  then")
        for stmt in node.then_body:
            lines.append(format_ast(stmt, indent + 2))
        if node.else_body:
            lines.append(f"{pad}  else")
            for stmt in node.else_body:
                lines.append(format_ast(stmt, indent + 2))
    elif isinstance(node, WhileNode):
        lines.append(f"{pad}while")
        lines.append(format_ast(node.cond, indent + 1))
        for stmt in node.body:
            lines.append(format_ast(stmt, indent + 1))
    elif isinstance(node, ForNode):
        lines.append(f"{pad}for {node.var_name}")
        lines.append(format_ast(node.start, indent + 1))
        lines.append(format_ast(node.end, indent + 1))
        for stmt in node.body:
            lines.append(format_ast(stmt, indent + 1))
    elif isinstance(node, BinOpNode):
        lines.append(f"{pad}binop {node.op}")
        lines.append(format_ast(node.left, indent + 1))
        lines.append(format_ast(node.right, indent + 1))
    elif isinstance(node, UnaryOpNode):
        lines.append(f"{pad}unary {node.op}")
        lines.append(format_ast(node.operand, indent + 1))
    elif isinstance(node, LiteralNode):
        lines.append(f"{pad}literal {node.lit_type} {node.value}")
    elif isinstance(node, VarNode):
        lines.append(f"{pad}var {node.name}")

    return "\n".join(line for line in lines if line)
