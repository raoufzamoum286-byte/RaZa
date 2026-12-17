from dataclasses import dataclass


@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int

    def to_dict(self):
        return {
            "type": self.type,
            "value": self.value,
            "line": self.line,
            "column": self.column,
        }


@dataclass
class CompilerError:
    phase: str
    message: str
    line: int
    column: int

    def to_dict(self):
        return {
            "phase": self.phase,
            "message": self.message,
            "line": self.line,
            "column": self.column,
        }

    def __str__(self):
        return f"{self.phase} error at line {self.line}, column {self.column}: {self.message}"
