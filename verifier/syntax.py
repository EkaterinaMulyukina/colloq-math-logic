"""Immutable abstract syntax and the source parser interface."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from fractions import Fraction
from typing import Protocol, TypeAlias
from typing import Literal as TypingLiteral


class Sort(StrEnum):
    BOOL = "bool"
    INT = "int"
    RAT = "rat"
    POLY = "poly"


@dataclass(frozen=True)
class VarDecl:
    name: str
    sort: Sort


@dataclass(frozen=True)
class Var:
    name: str


@dataclass(frozen=True)
class Literal:
    value: bool | int | Fraction
    sort: Sort = field(init=False)

    def __post_init__(self) -> None:
        # Python compares True, 1 and Fraction(1, 1) as equal.
        sorts = {bool: Sort.BOOL, int: Sort.INT, Fraction: Sort.RAT}
        object.__setattr__(self, "sort", sorts[type(self.value)])


UnaryOp: TypeAlias = TypingLiteral["-", "not"]
BinaryOp: TypeAlias = TypingLiteral[
    "+", "-", "*", "/", "div", "%", "==", "!=", "<", "<=", ">", ">=", "and", "or", "->"
]
Builtin: TypeAlias = TypingLiteral["len", "coeff", "set_coeff", "zero_poly"]


@dataclass(frozen=True)
class Unary:
    op: UnaryOp
    operand: Expr


@dataclass(frozen=True)
class Binary:
    op: BinaryOp
    left: Expr
    right: Expr


@dataclass(frozen=True)
class Quantified:
    kind: TypingLiteral["forall", "exists"]
    variable: VarDecl
    body: Expr


@dataclass(frozen=True)
class Call:
    name: Builtin
    args: tuple[Expr, ...]


Expr: TypeAlias = Var | Literal | Unary | Binary | Quantified | Call


@dataclass(frozen=True)
class Assign:
    target: str
    value: Expr
    line: int


@dataclass(frozen=True)
class If:
    condition: Expr
    then_body: Block
    else_body: Block
    line: int


@dataclass(frozen=True)
class While:
    condition: Expr
    invariant: Expr
    body: Block
    line: int


@dataclass(frozen=True)
class Assert:
    condition: Expr
    line: int


@dataclass(frozen=True)
class Assume:
    condition: Expr
    line: int


@dataclass(frozen=True)
class Skip:
    line: int


Stmt: TypeAlias = Assign | If | While | Assert | Assume | Skip
Block: TypeAlias = tuple[Stmt, ...]


@dataclass(frozen=True)
class Program:
    name: str
    inputs: tuple[VarDecl, ...]
    outputs: tuple[VarDecl, ...]
    locals: tuple[VarDecl, ...]
    requires: Expr
    ensures: Expr
    body: Block
    line: int = 1

    @property
    def symbols(self) -> tuple[VarDecl, ...]:
        return self.inputs + self.outputs + self.locals


class SourceError(ValueError):
    """A source diagnostic with one-based line and column numbers."""

    def __init__(self, message: str, line: int, column: int) -> None:
        self.message = message
        self.line = line
        self.column = column
        super().__init__(f"{line}:{column}: {message}")


class Parser(Protocol):
    """Parse and statically validate a source program."""

    def parse(self, source: str) -> Program:
        """Return a validated program or raise SourceError."""
        ...
