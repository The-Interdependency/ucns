"""Spec check for src/ucns/carrier.py (directed twofold carrier candidate).

Declared function (docs/chapter-1.md sections 1.1-1.2, lines 26-78 and 97;
module MSDMD CONTRACTS; Erin Spencer <erin.eps.hovel@gmail.com>, commits
5ddb1c8/55a4c77/52ce683; 20 lines by github-actions[bot] in 3a31f5f): one
unique coordinate-free Structural Null at zero breadth; radius a = 1 - e^-B;
non-null angles live on R/4piZ (720 deg); visible projection is mod 2pi with
exactly two lifted representatives, the second one visible lap AHEAD (deck
translation), not antipodal; a 360 deg deck translation implies no negation,
reflection, parity or frame inversion; two laps restore the lifted point;
algebraic zero is not Structural Null.

This is a non-Möbius candidate (Chapter 1: "comparison evidence, not the EDCM
answer"); it carries no Möbius obligation under Erin's 2026-12-08 ruling. It is
a real-valued (float) representation by declaration; no exactness is claimed.
"""
import math
import numbers

MODULE = "carrier"
SPEC = "docs/chapter-1.md:26-78,97 + module CONTRACTS (erin.eps.hovel@gmail.com)"
TAU = 2 * math.pi


def _close(a, b, tol=1e-12):
    return abs(a - b) <= tol


def _raises(exc, fn, *args):
    try:
        fn(*args)
    except exc:
        return
    raise AssertionError(f"{fn.__name__}{args!r} was accepted")


def check(m):
    null = m.carrier_from_breadth(0)
    assert null is m.STRUCTURAL_NULL, "zero breadth must give the unique Structural Null"
    assert not isinstance(null, numbers.Number) and null != 0
    assert not hasattr(null, "angle") and not hasattr(null, "breadth")
    assert m.project(null) is null and m.deck_translate(null) is null
    assert m.lifted_preimages(null) == (null,)
    # radial map a = 1 - exp(-B): hand values
    assert m.radius_from_breadth(0) == 0
    assert _close(m.radius_from_breadth(math.log(2)), 0.5)
    assert _close(m.radius_from_breadth(math.log(4)), 0.75)
    assert 0 < m.radius_from_breadth(1e3) < 1
    # 720 deg lifted period, 360 deg visible period
    p = m.LiftedCarrierPoint(1.0, 5 * math.pi)
    assert _close(p.angle, math.pi) and _close(p.project().angle, math.pi)
    q = m.LiftedCarrierPoint(1.0, 3 * math.pi)          # one lap ahead of pi on the lift
    assert _close(q.angle, 3 * math.pi) and _close(q.project().angle, math.pi)
    # deck translation: same visible point, distinct lifted point, no reflection
    a = m.LiftedCarrierPoint(2.0, math.pi / 3)
    d = m.deck_translate(a)
    assert d.breadth == a.breadth
    assert _close(d.angle, math.pi / 3 + TAU)
    assert m.same_visible_position(m.project(a), m.project(d))
    assert not m.same_lifted_position(a, d)
    assert m.same_lifted_position(a, m.deck_translate(d))   # two laps restore
    # branch law: two preimages, the second one lap ahead (not antipodal)
    pre = m.lifted_preimages(m.project(a))
    assert len(pre) == 2
    assert _close(pre[0].angle, math.pi / 3) and _close(pre[1].angle, math.pi / 3 + TAU)
    assert all(m.same_visible_position(x.project(), m.project(a)) for x in pre)
    # API exposes no orientation algebra
    for attr in ("frame", "sign", "parity", "chirality", "negate", "reflect"):
        assert not hasattr(a, attr), f"carrier point invents {attr}"
    # non-null requires positive finite breadth
    _raises(ValueError, m.LiftedCarrierPoint, 0.0)
    _raises(ValueError, m.LiftedCarrierPoint, -1.0)
    _raises(ValueError, m.carrier_from_breadth, float("inf"))
    assert m.carrier_from_breadth(1e-9) is not m.STRUCTURAL_NULL


def _visible_circle(m):
    m.LIFTED_PERIOD = m.VISIBLE_PERIOD


def _antipodal_representative(m):
    def lifted_preimages(point):
        if point is m.STRUCTURAL_NULL:
            return (m.STRUCTURAL_NULL,)
        first = m.LiftedCarrierPoint(point.breadth, point.angle)
        return (first, first.rotate(math.pi))
    m.lifted_preimages = lifted_preimages


def _reflecting_deck(m):
    def deck_translate(self):
        return m.LiftedCarrierPoint(self.breadth, -self.angle + m.VISIBLE_PERIOD)
    m.LiftedCarrierPoint.deck_translate = deck_translate


def _numeric_zero_null(m):
    original = m.carrier_from_breadth

    def carrier_from_breadth(breadth, angle=0.0):
        return 0.0 if float(breadth) == 0.0 else original(breadth, angle)
    m.carrier_from_breadth = carrier_from_breadth


def _other_radial_map(m):
    m.radius_from_breadth = lambda b: float(b) / (1.0 + float(b))


SUBSTITUTIONS = {
    "plain visible circle (lifted period 360 deg)": _visible_circle,
    "second representative antipodal (+180 deg)": _antipodal_representative,
    "deck translation as reflection": _reflecting_deck,
    "Structural Null as numeric zero": _numeric_zero_null,
    "radius B/(1+B) instead of 1-exp(-B)": _other_radial_map,
}
