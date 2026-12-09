"""Spec check for src/ucns/ordinal_placement.py (split out of attachment_stack).

Declared function: CANON.md, the Unicode scalar section (Erin Spencer
<erin.eps.hovel@gmail.com>, a8d400f/1edfa59, recording Erin's 2026-11-24
clarification): in a closed stack of length n, occurrence i (zero-based) has
parent-frame radius R/2**(n-i); unaffixiated bearings share the initial
radius; bearings are turn(c) = ((ord(c)-0x20) mod 0x110000)/0x110000.
Erin's 2026-12-08 ruling ("do both") approves splitting this placement out.
The heading rule (composed vs carrier) is NOT in CANON, so both must be named
and neither may be chosen implicitly. Expected values are worked out by hand.
"""
from fractions import Fraction as F
import cmath
import math

MODULE = "ordinal_placement"
SPEC = "CANON.md Unicode scalar section (a8d400f/1edfa59, erin.eps.hovel) + Erin ruling 2026-12-08"
N = 0x110000


def _refused(make, why):
    try:
        make()
    except (TypeError, ValueError):
        return
    raise AssertionError(why)


def check(m):
    p = m.place_scalars("abcd", heading="carrier")
    assert [r.radius for r in p.rays] == [F(1, 16), F(1, 8), F(1, 4), F(1, 2)]
    assert [r.depth for r in p.rays] == [4, 3, 2, 1]
    assert [r.turn for r in p.rays] == [F(65, N), F(66, N), F(67, N), F(68, N)]
    assert [r.heading for r in p.rays] == [F(65, N), F(66, N), F(67, N), F(68, N)]
    c = m.place_scalars("abcd", heading="composed")
    assert [r.heading for r in c.rays] == [F(65, N), F(131, N), F(198, N), F(266, N)]
    assert [r.radius for r in c.rays] == [F(1, 16), F(1, 8), F(1, 4), F(1, 2)]
    # bearings are scalar ordinals, not UTF-8 bytes: e-diaeresis is 0xEB
    assert m.place_scalars("\u00eb", heading="carrier").rays[0].turn == F(0xEB - 0x20, N)
    assert m.place_scalars(" \U00088020", heading="carrier").rays[1].turn == F(1, 2)
    # declared radius scales every ray; one occurrence takes R/2
    assert [r.radius for r in m.place_scalars("ab", radius=3, heading="carrier").rays] == [F(3, 4), F(3, 2)]
    assert m.place_scalars("x", heading="carrier").rays[0].radius == F(1, 2)
    # appending halves every earlier radius and deepens it by one
    q = p.append_turn(F(69, N))
    assert [r.radius for r in q.rays] == [F(1, 32), F(1, 16), F(1, 8), F(1, 4), F(1, 2)]
    assert [r.depth for r in q.rays] == [5, 4, 3, 2, 1]
    assert m.ordinal_radius(F(5, 7), 6, 2) == F(5, 112)
    # endpoint dominance: newest R/2 beats R/2 - R/2**n
    assert p.endpoint_dominance() == (F(1, 2), F(7, 16)) and p.endpoint_nonzero() is True
    worst = m.place_turns((F(1, 2),) * 7 + (F(0),), heading="carrier")
    assert worst.endpoint_dominance() == (F(1, 2), F(127, 256)) and worst.endpoint_nonzero()
    end = sum(float(r.radius) * cmath.exp(2j * math.pi * float(r.heading)) for r in worst.rays)
    assert abs(end - (1 / 2 - 127 / 256)) < 1e-12    # independent: 1/256 east
    # fail closed: unnamed rule, floats, empty, surrogates
    _refused(lambda: m.place_scalars("ab", heading=None), "heading rule chosen implicitly")
    _refused(lambda: m.place_turns((0.25,), heading="carrier"), "float turn admitted")
    _refused(lambda: m.place_turns((F(1, 4),), radius=1.0, heading="carrier"), "float radius admitted")
    _refused(lambda: m.place_turns((), heading="carrier"), "empty placement admitted")
    _refused(lambda: m.place_scalars("\ud800", heading="carrier"), "surrogate admitted")
    _refused(lambda: m.ordinal_radius(1, 3, 3), "ordinal outside frame admitted")


def _equal_radius(mod):
    mod.ordinal_radius = lambda radius, n, i: F(radius)


def _reversed_halving(mod):
    mod.ordinal_radius = lambda radius, n, i: F(radius) / (1 << (i + 1))


def _float_radius(mod):
    mod.ordinal_radius = lambda radius, n, i: float(radius) / 2 ** (n - i)


def _depth_is_ordinal(mod):
    orig = mod.place_turns

    def place(turns, *, radius=F(1), heading):
        p = orig(turns, radius=radius, heading=heading)
        rays = tuple(mod.PlacedRay(r.ordinal, r.ordinal + 1, r.radius, r.turn, r.heading) for r in p.rays)
        return mod.OrdinalPlacement(p.radius, p.heading_rule, rays)
    mod.place_turns = place


def _implicit_composed(mod):
    orig = mod.place_turns
    mod.place_turns = lambda turns, *, radius=F(1), heading=None: orig(turns, radius=radius, heading="composed")


def _utf8_byte_bearing(mod):
    mod.unicode_scalar_turn = lambda ch: F((ch.encode("utf-8")[0] - 0x20) % N, N)


def _append_without_rehalving(mod):
    def append(self, turn):
        n = len(self.rays)
        new = mod.PlacedRay(n, 1, self.radius / (1 << (n + 1)), F(turn), F(turn))
        return mod.OrdinalPlacement(self.radius, self.heading_rule, self.rays + (new,))
    mod.OrdinalPlacement.append_turn = append


SUBSTITUTIONS = {
    "equal radii (no ordinal halving)": _equal_radius,
    "reversed halving R/2**(i+1)": _reversed_halving,
    "float radii": _float_radius,
    "depth = ordinal + 1": _depth_is_ordinal,
    "composed heading chosen implicitly": _implicit_composed,
    "UTF-8 first byte as bearing": _utf8_byte_bearing,
    "append keeps old radii": _append_without_rehalving,
}
