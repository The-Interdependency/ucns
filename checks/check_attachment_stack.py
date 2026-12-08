"""Spec check for src/ucns/attachment_stack.py (rebuilt, approved by Erin).

Declared function: CANON.md Unicode scalar section and "Declared recursive
frame completion" (Erin Spencer <erin.eps.hovel@gmail.com>, 3008770/a8d400f/
1edfa59): a scalar contributes its unit vector at its SPACE-relative bearing;
a closed child contributes its whole additive resultant; each frame
multiplies the sum by its declared radius; "the actual geometric sum
participates in the next addition"; "a zero result remains a complete
construction". Ordinal rays give the placed endpoint (R/2**(n-i)).
Erin's 2026-12-08 ruling: the 17-glyph probe must equal zero; floats and a
formal symbol sum must both be caught. Expected values are worked out by hand.
Recovery ledger U-3 supplies the probe: U+0020 + j*0x10000 (j = 0..16) sit at
turns j/17, and their unit vectors sum to zero.
"""
from fractions import Fraction as F
import cmath
import math

MODULE = "attachment_stack"
SPEC = "CANON.md scalar disc stack + recursive frame completion (erin.eps.hovel) + Erin ruling 2026-12-08"
N = 0x110000
P17 = [chr(0x20 + j * 0x10000) for j in range(17)]
WEST = chr(0x88020)                     # turn 1/2


def _s(m, glyphs, radius=1, name="t"):
    return m.stack(name, tuple(m.Scalar(g) if isinstance(g, str) else g for g in glyphs),
                   relation="check", source="check", radius=radius)


def _unit(m, turn, c=1):
    return m.Point(((m.Direction(F(turn)), F(c)),))


def check(m):
    zero = m.Point()
    p17 = _s(m, P17)
    assert p17.additive_resultant == zero and p17.additive_resultant.is_zero()
    assert len(p17.additive_resultant.terms) == 17      # the construction keeps its operands
    assert not p17.endpoint.is_zero()                    # placed endpoint differs from resultant
    # West equals the sum of the 16 non-SPACE probe glyphs (that sum is -1)
    assert _s(m, [WEST]).additive_resultant == _s(m, P17[1:]).additive_resultant
    assert _s(m, P17[1:]).additive_resultant != zero
    # (zeta - 1)**3 = z^3 - 3z^2 + 3z - 1 with zeta = zeta_N: magnitude ~1.8e-16, NOT zero
    tiny = [chr(0x23)] + [chr(0x22 + 0x88000)] * 3 + [chr(0x21)] * 3 + [WEST]
    t = _s(m, tiny).additive_resultant
    assert not t.is_zero() and t != zero
    # full 2**16-gon of unit vectors cancels; dropping one vertex does not
    gon = [((m.Direction(F(j, 1 << 16)), F(1))) for j in range(1 << 16)]
    assert m.Point(tuple(gon)).is_zero() and not m.Point(tuple(gon[1:])).is_zero()
    # 16 of the 17 plus a quarter turn is not zero; east + north + west == north
    quarter = chr(0x20 + 0x44000)      # turn 1/4
    assert _s(m, [" ", quarter, WEST]).additive_resultant == _s(m, [quarter]).additive_resultant
    assert _s(m, P17[:16] + [quarter]).additive_resultant != zero
    # general exact vectors: cube roots cancel; zeta6 + zeta6^5 == 1; half turn == -1
    assert (_unit(m, 0) + _unit(m, F(1, 3)) + _unit(m, F(2, 3))).is_zero()
    assert _unit(m, F(1, 6)) + _unit(m, F(5, 6)) == _unit(m, 0)
    assert _unit(m, F(1, 2)) == _unit(m, 0, -1)
    assert _unit(m, F(1, 5)) + _unit(m, F(4, 5)) != _unit(m, 0)
    assert (_unit(m, 0) + _unit(m, F(1, 10)) + _unit(m, F(2, 5))) != zero
    # recursion: a closed zero child contributes zero; whole resultants, scaled by frame radius
    child = m.Closed(p17, "root-endpoint-v1")
    a = _s(m, [child, "A"], radius=3).additive_resultant
    assert a == _unit(m, F(0x41 - 0x20, N), 3)
    two = _s(m, [m.Closed(_s(m, ["A"], radius=2), "exit-heading-v1"), WEST], radius=5).additive_resultant
    assert two == _unit(m, F(0x21, N), 10) + _unit(m, F(1, 2), 5)
    rep = _s(m, [child, child]).additive_resultant
    assert rep.is_zero() and len(rep.terms) == 17       # repeated zero children stay zero
    # ordinal rays: R/2**(n-i), views recover rays
    w = _s(m, "abcd")
    assert [r.radius for r in w.rays] == [F(1, 16), F(1, 8), F(1, 4), F(1, 2)]
    assert m.recover_common(m.attached_view(m.common_view(w))) == w.rays
    # an exact zero join endpoint is detected exactly (no prime-order shortcut needed)
    east, west = _s(m, [" "]), _s(m, [WEST])
    j = m.join("ew", east, west, relation="r", source="s")
    assert j.endpoint_nonzero() is False and j.endpoint.is_zero()     # 1/2 east + 1/2 west
    k = m.join("eq", east, _s(m, [quarter]), relation="r", source="s")
    assert k.endpoint_nonzero() is True
    # floats are not admitted as coefficients
    try:
        m.Point(((m.Direction(F(0)), 0.5),))
    except ValueError:
        pass
    else:
        raise AssertionError("float coefficient admitted")


def _formal_sum(mod):                     # archived behaviour: syntactic terms, antipode folding
    def add(points):
        terms = []
        for point in points:
            for d, q in point.terms:
                if d.turn >= F(1, 2):
                    d, q = mod.Direction(d.turn - F(1, 2), d.endpoints), -q
                terms.append((d, q))
        return mod.Point(tuple(terms))
    mod._add_points = add
    mod.Point.is_zero = lambda self: not self.terms
    mod.Point.__eq__ = lambda self, other: self.terms == other.terms


def _float_exact_zero(mod):
    def is_zero(self):
        return sum(float(q) * cmath.exp(2j * math.pi * float(d.turn)) for d, q in self.terms) == 0
    mod.Point.is_zero = is_zero


def _float_tolerance(mod):
    def is_zero(self):
        return abs(sum(float(q) * cmath.exp(2j * math.pi * float(d.turn)) for d, q in self.terms)) < 1e-9
    mod.Point.is_zero = is_zero


def _drop_phi17(mod):
    orig = mod._reduce_exponent
    mod._reduce_exponent = lambda p, q, j: ((j, 1),) if p != 2 else orig(p, q, j)


def _child_endpoint_not_resultant(mod):
    orig = mod.DiskStack.__post_init__

    def post(self):
        orig(self)
        if self._scalar_sum is not None:
            terms = []
            for part in self.participants:
                if isinstance(part, mod.Scalar):
                    terms.append((mod.Direction(part.turn), F(1)))
                else:
                    terms.extend(part.interior.endpoint.terms)
            object.__setattr__(self, "_scalar_sum", mod.Point(tuple(terms)).scaled(self.radius))
    mod.DiskStack.__post_init__ = post


def _unscaled_frame(mod):
    orig = mod.DiskStack.__post_init__

    def post(self):
        orig(self)
        if self._scalar_sum is not None:
            object.__setattr__(self, "_scalar_sum", self._scalar_sum.scaled(1 / self.radius))
    mod.DiskStack.__post_init__ = post


def _equal_radii(mod):
    mod.ordinal_radius = lambda radius, n, i: F(radius) / 2


SUBSTITUTIONS = {
    "formal symbol sum (archived antipode folding)": _formal_sum,
    "float sum, exact == 0": _float_exact_zero,
    "float sum with 1e-9 tolerance": _float_tolerance,
    "power basis missing the Phi_17 relation": _drop_phi17,
    "closed child contributes endpoint, not resultant": _child_endpoint_not_resultant,
    "frame radius not applied": _unscaled_frame,
    "no ordinal halving": _equal_radii,
}
