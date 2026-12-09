"""Spec check for src/ucns/scale_action.py (Recovery ledger U-10).

Declared function (CANON.md:31-51 and the module's MSDMD CONTRACTS; Erin Spencer
<erin.eps.hovel@gmail.com>, commits edca607/d785c0c): on ordered positive exact
rational coordinates, T_q(x)_i = q^w_i x_i with integer weights; T_p o T_q =
T_(p*q); T_1 = identity; T_q^-1 = T_(1/q); monomial prod x_i^a_i has scale
weight sum(a_i w_i) and is invariant exactly when that weight is zero. No
floating point. Standing: candidate; no geometry is claimed (CANON hmmm on
binding to Möbius/recursion).
"""
from fractions import Fraction as F

MODULE = "scale_action"
SPEC = "CANON.md:31-51 + module CONTRACTS (erin.eps.hovel@gmail.com)"

W = (1, -2, 0)
X = (F(2), F(5, 7), F(9))


def _raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return
    raise AssertionError(f"{fn.__name__}{args!r} did not fail closed")


def check(m):
    p = m.build_scale_action(W, F(3, 2))
    q = m.build_scale_action(W, 5)
    # hand-derived: 2*(3/2), (5/7)*(2/3)^2, 9*(3/2)^0
    assert p.apply(X) == (F(3), F(20, 63), F(9))
    assert all(type(v) is F for v in p.apply(X))
    # composition = sequential application, both computed against literals
    seq = q.apply(p.apply(X))
    assert seq == (F(15), F(4, 315), F(9)), seq
    pq = p.compose(q)
    assert pq.factor == F(15, 2) and pq.weights == W
    assert pq.apply(X) == (F(15), F(4, 315), F(9))
    # identity and inverse
    assert m.build_scale_action(W, 1).apply(X) == X
    assert p.inverse().factor == F(2, 3)
    assert p.inverse().apply((F(3), F(20, 63), F(9))) == X
    assert p.compose(p.inverse()).apply(X) == X
    # composition only for matching ordered weights
    _raises(m.ScaleActionError, p.compose, m.build_scale_action((0, -2, 1), 5))
    # monomial weight kernel: weight = sum(a_i * w_i)
    assert p.monomial_weight((2, 1, 7)) == 0      # 2*1 + 1*(-2) + 7*0
    assert p.monomial_weight((1, 0, 0)) == 1
    assert p.monomial_weight((0, 1, 0)) == -2
    assert p.is_invariant((2, 1, 7)) and p.is_invariant((0, 0, 1))
    assert not p.is_invariant((1, 0, 0)) and not p.is_invariant((1, 1, 0))
    assert m.monomial_value(X, (2, 1, 0)) == F(20, 7)
    assert m.monomial_value(p.apply(X), (2, 1, 0)) == F(20, 7)
    assert p.preserves_monomial(X, (2, 1, 7))
    assert not p.preserves_monomial(X, (1, 0, 0))
    # exactness: no floats, no nonpositive values
    _raises(m.ScaleActionError, m.build_scale_action, W, 1.5)
    _raises(m.ScaleActionError, m.build_scale_action, W, 0)
    _raises(m.ScaleActionError, p.apply, (0.5, F(1), F(1)))
    _raises(m.ScaleActionError, p.apply, (F(1), F(1)))
    # receipts observe the application and replay byte-identically
    rec = m.build_scale_action_record(W, F(3, 2), X)
    assert rec.target == (F(3), F(20, 63), F(9))
    data = rec.receipt_bytes()
    assert m.replay_scale_action_record(data).target == rec.target
    _raises(m.ScaleActionError, m.replay_scale_action_record,
            data.replace(b'"target":["3"', b'"target":["4"'))


def _float_apply(m):
    def apply(self, state):
        s = m._coerce_state(state, self.arity)
        return tuple(F(float(c) * float(self.factor) ** w) for c, w in zip(s, self.weights))
    m.MultiplicativeScaleAction.apply = apply


def _label_composition(m):
    def compose(self, other):
        return m.MultiplicativeScaleAction(self.weights, self.factor + other.factor)
    m.MultiplicativeScaleAction.compose = compose


def _unchecked_weights(m):
    def compose(self, other):
        return m.MultiplicativeScaleAction(other.weights, self.factor * other.factor)
    m.MultiplicativeScaleAction.compose = compose


def _sampled_invariance(m):
    # "invariant" decided by evaluating the monomial at one sample, factor 1
    def is_invariant(self, powers):
        sample = tuple(F(i + 2) for i in range(self.arity))
        return m.monomial_value(sample, powers) == m.monomial_value(
            m.build_scale_action(self.weights, 1).apply(sample), powers)
    m.MultiplicativeScaleAction.is_invariant = is_invariant


def _sign_flipped_weights(m):
    def apply(self, state):
        s = m._coerce_state(state, self.arity)
        return tuple(c * m._fraction_power(self.factor, -w) for c, w in zip(s, self.weights))
    m.MultiplicativeScaleAction.apply = apply


SUBSTITUTIONS = {
    "float multiplication": _float_apply,
    "composition label (p+q) not matching sequential application": _label_composition,
    "composition across mismatched weight vectors": _unchecked_weights,
    "invariance by numeric sampling instead of weight kernel": _sampled_invariance,
    "q^-w instead of q^w": _sign_flipped_weights,
}
