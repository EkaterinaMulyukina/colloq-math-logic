"""Shared interfaces for weakest preconditions and verification conditions."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Literal, Protocol, TypeAlias

from .syntax import Block, Expr, Program, VarDecl


class VCKind(StrEnum):
    ENTRY = "entry"
    PRESERVATION = "preservation"
    EXIT = "exit"


@dataclass(frozen=True)
class VerificationCondition:
    id: str
    kind: VCKind
    line: int
    formula: Expr
    symbols: tuple[VarDecl, ...]


ModelValue: TypeAlias = str | bool | int | list[str]


@dataclass(frozen=True)
class Proved:
    """The verification condition is valid."""

    status: Literal["proved"] = field(init=False, default="proved")


@dataclass(frozen=True)
class Failed:
    """A model of the negated verification condition."""

    model: dict[str, ModelValue]
    status: Literal["failed"] = field(init=False, default="failed")


@dataclass(frozen=True)
class Unknown:
    """The solver could not determine validity in its supported fragment."""

    reason: str
    status: Literal["unknown"] = field(init=False, default="unknown")


SolverResult: TypeAlias = Proved | Failed | Unknown


class WeakestPrecondition(Protocol):
    def pre(self, block: Block, post: Expr) -> Expr:
        """Compute the precondition, using each loop invariant at its boundary."""
        ...


class VCGenerator(Protocol):
    def generate(self, program: Program) -> tuple[VerificationCondition, ...]:
        """Use an injected WP implementation to generate VCs in source order."""
        ...


class Solver(Protocol):
    def check(self, vc: VerificationCondition) -> SolverResult:
        """Check validity and return a model of the negation if it is satisfiable."""
        ...
