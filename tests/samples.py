"""Shared examples for developers working on one stage at a time."""

from pathlib import Path

from verifier.proof import VCKind, VerificationCondition
from verifier.syntax import Assign, Binary, Literal, Program, Sort, Var, VarDecl


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def inc_program(broken: bool = False) -> Program:
    assignment = Binary("-" if broken else "+", Var("x"), Literal(1))
    return Program(
        name="inc",
        inputs=(VarDecl("x", Sort.INT),),
        outputs=(VarDecl("r", Sort.INT),),
        locals=(),
        requires=Binary(">=", Var("x"), Literal(0)),
        ensures=Binary(">", Var("r"), Var("x")),
        body=(Assign("r", assignment, line=5),),
    )


def inc_entry(broken: bool = False) -> VerificationCondition:
    program = inc_program(broken)
    new_r = Binary("-" if broken else "+", Var("x"), Literal(1))
    formula = Binary("->", program.requires, Binary(">", new_r, Var("x")))
    return VerificationCondition("entry", VCKind.ENTRY, 1, formula, program.symbols)
