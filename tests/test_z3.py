import sys
from fractions import Fraction

import pytest

from verifier.proof import Failed, Proved, Unknown, VCKind, VerificationCondition
from verifier.syntax import Binary, Call, Literal, Quantified, Sort, Var, VarDecl
from verifier.z3_solver import Z3Solver


@pytest.fixture
def solver():
    pytest.importorskip("z3")
    return Z3Solver()


def obligation(formula, *symbols):
    return VerificationCondition("entry", VCKind.ENTRY, 1, formula, symbols)


def test_integer_quantification_and_euclidean_division(solver):
    x = VarDecl("x", Sort.INT)
    n = Var("x")
    divisor = Literal(-3)
    q = Binary("div", n, divisor)
    r = Binary("%", n, divisor)
    recomposed = Binary("+", Binary("*", divisor, q), r)
    bounds = Binary("and", Binary("<=", Literal(0), r), Binary("<", r, Literal(3)))
    formula = Quantified("forall", x, Binary("and", Binary("==", n, recomposed), bounds))
    assert solver.check(obligation(formula)) == Proved()


def test_countermodel_decodes_exact_values(solver):
    x = VarDecl("x", Sort.RAT)
    b = VarDecl("b", Sort.BOOL)
    i = VarDecl("i", Sort.INT)
    one_third = Binary("/", Literal(1), Literal(3))
    premise = Binary(
        "and",
        Var("b"),
        Binary("and", Binary("==", Var("x"), one_third), Binary("==", Var("i"), Literal(-2))),
    )
    unused = VarDecl("unused", Sort.POLY)
    formula = Binary("->", premise, Literal(False))
    assert solver.check(obligation(formula, x, b, i, unused)) == Failed(
        {"x": "1/3", "b": True, "i": -2}
    )


def test_linear_rational_quantification_and_shadowing(solver):
    x = VarDecl("x", Sort.RAT)
    doubled = Binary("*", Literal(2), Var("x"))
    formula = Quantified("exists", x, Binary("==", doubled, Literal(1)))
    assert solver.check(obligation(formula, VarDecl("x", Sort.INT))) == Proved()


def test_nonlinear_rational_quantification_is_unknown(solver):
    x = VarDecl("x", Sort.RAT)
    square = Binary("*", Var("x"), Var("x"))
    formula = Quantified("exists", x, Binary("==", square, Literal(2)))
    assert isinstance(solver.check(obligation(formula)), Unknown)


def test_irrational_model_is_unknown(solver):
    x = VarDecl("x", Sort.RAT)
    square = Binary("*", Var("x"), Var("x"))
    assert isinstance(solver.check(obligation(Binary("!=", square, Literal(2)), x)), Unknown)


@pytest.mark.parametrize("sort", [Sort.INT, Sort.RAT])
def test_large_computed_countermodel_is_unknown(solver, sort):
    literal = Literal(10**1000)
    square = Binary("*", literal, literal)
    fifth_power = Binary("*", Binary("*", square, square), literal)
    value = fifth_power if sort == Sort.INT else Binary("/", Literal(1), fifth_power)
    x = VarDecl("x", sort)
    result = solver.check(obligation(Binary("!=", Var("x"), value), x))
    assert isinstance(result, Unknown)
    assert "4096 decimal digits" in result.reason


def test_polynomial_equality_in_linear_rational_quantifier(solver):
    x = VarDecl("x", Sort.RAT)
    zero = Call("zero_poly", (Literal(1),))
    one = Call("set_coeff", (zero, Literal(0), Literal(1)))
    updated = Call("set_coeff", (zero, Literal(0), Var("x")))
    formula = Quantified("exists", x, Binary("==", one, updated))
    assert solver.check(obligation(formula)) == Proved()


def test_polynomial_model_keeps_trailing_zero(solver):
    p = VarDecl("p", Sort.POLY)
    zeros = Call("zero_poly", (Literal(2),))
    poly = Call("set_coeff", (zeros, Literal(0), Literal(Fraction(1, 3))))
    assert solver.check(obligation(Binary("!=", Var("p"), poly), p)) == Failed(
        {"p": ["1/3", "0/1"]}
    )


def test_polynomial_equality_ignores_array_values_beyond_length(solver):
    p = VarDecl("p", Sort.POLY)
    q = VarDecl("q", Sort.POLY)
    empty = Binary(
        "and",
        Binary("==", Call("len", (Var("p"),)), Literal(0)),
        Binary("==", Call("len", (Var("q"),)), Literal(0)),
    )
    equal = Binary("==", Var("p"), Var("q"))
    assert solver.check(obligation(Binary("->", empty, equal), p, q)) == Proved()


def test_out_of_bounds_coefficient_is_zero(solver):
    p = VarDecl("p", Sort.POLY)
    outside = Call("coeff", (Var("p"), Literal(-1)))
    assert solver.check(obligation(Binary("==", outside, Literal(0)), p)) == Proved()


def test_missing_runtime_returns_unknown(monkeypatch):
    monkeypatch.setitem(sys.modules, "z3", None)
    result = Z3Solver().check(obligation(Literal(True)))
    assert isinstance(result, Unknown)
    assert "z3-solver" in result.reason
