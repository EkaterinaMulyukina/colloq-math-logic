"""Generate the entry and local loop verification conditions."""

from __future__ import annotations

from collections.abc import Callable

from .proof import VCKind, VerificationCondition, WeakestPrecondition
from .syntax import Block, Expr, If, Program, Stmt, While
from .wp import branch, conjoin, defined, implies, negate


class ConditionGenerator:
    def __init__(self, wp: WeakestPrecondition) -> None:
        self._wp = wp

    def generate(self, program: Program) -> tuple[VerificationCondition, ...]:
        symbols = program.symbols
        loop_conditions: list[VerificationCondition] = []

        def public_step(stmt: Stmt, post: Expr) -> Expr:
            return self._wp.pre((stmt,), post)

        # The built-in WP can prepend a statement to an already checked formula.
        step: Callable[[Stmt, Expr], Expr] = getattr(self._wp, "step", public_step)

        def pre_block(block: Block, post: Expr, path: str) -> Expr:
            for index in range(len(block) - 1, -1, -1):
                stmt = block[index]
                stmt_path = f"{path}/{index + 1}"
                if isinstance(stmt, If):
                    else_pre = pre_block(stmt.else_body, post, f"{stmt_path}/else")
                    then_pre = pre_block(stmt.then_body, post, f"{stmt_path}/then")
                    post = branch(stmt.condition, then_pre, else_pre)
                elif isinstance(stmt, While):
                    invariant = self._wp.pre((), stmt.invariant)
                    body_pre = pre_block(stmt.body, invariant, f"{stmt_path}/body")
                    exit_guard = self._wp.pre((), negate(stmt.condition))
                    exit_formula = implies(conjoin(invariant, exit_guard), post)
                    preservation = implies(
                        invariant,
                        conjoin(defined(stmt.condition), implies(stmt.condition, body_pre)),
                    )
                    loop_conditions.append(
                        VerificationCondition(
                            f"{stmt_path}/exit", VCKind.EXIT, stmt.line, exit_formula, symbols
                        )
                    )
                    loop_conditions.append(
                        VerificationCondition(
                            f"{stmt_path}/preservation",
                            VCKind.PRESERVATION,
                            stmt.line,
                            preservation,
                            symbols,
                        )
                    )
                    post = invariant
                else:
                    post = step(stmt, post)
            return post

        requires = self._wp.pre((), program.requires)
        ensures = self._wp.pre((), program.ensures)
        entry = VerificationCondition(
            "entry",
            VCKind.ENTRY,
            program.line,
            implies(requires, pre_block(program.body, ensures, "body")),
            symbols,
        )
        # Backward traversal also visits branches and emits obligations in reverse order.
        return (entry, *reversed(loop_conditions))
