"""Spec check for src/ucns/unicursal.py.

Declared function: docs/UNICURSAL_SHAPES.md (archive/docs; Erin Spencer
<erin.eps.hovel@gmail.com>, a4e694a) plus the module's CONTRACTS.
- For arity n >= 2, start a and stride s with gcd(n, s) = 1, the walk is
  v_k = (a + k*s) mod n, closing to a. Every index is visited once.
- Stride n-s reverses the walk. Non-coprime strides are not admitted (they
  are compounds).
- The circle projection of index j has bearing j/n turns, and the walk
  ordinal is not the bearing.
- The intrinsic field distance between distinct members is the same exact
  p*R. It is not the projected planar chord, and p is not capped at 1.
Expected walks below are worked out by hand.
"""
from fractions import Fraction as F
import math

MODULE = "unicursal"
SPEC = "docs/UNICURSAL_SHAPES.md (a4e694a, erin.eps.hovel@gmail.com) + CONTRACTS"


def _fails(m, make, why):
    try:
        make()
    except (m.UnicursalShapeError, ValueError):
        return
    raise AssertionError(why)


def check(m):
    from ucns.ordinal_affixiation import Carrier
    five = Carrier(tuple(f"v{i}" for i in range(5)), "example:five")
    star = m.build_unicursal_shape(five, stride=2)
    assert star.vertices == (0, 2, 4, 1, 3) and star.edges[-1] == (3, 0)
    assert star.turns == (F(0), F(2, 5), F(4, 5), F(1, 5), F(3, 5))   # bearing j/n, not walk ordinal
    rev = m.build_unicursal_shape(five, stride=3)
    assert rev.vertices == (0, 3, 1, 4, 2) and rev.vertices[1:] == tuple(reversed(star.vertices[1:]))
    seven = Carrier(tuple(f"s{i}" for i in range(7)), "example:seven")
    assert m.build_unicursal_shape(seven, stride=3, start=2).vertices == (2, 5, 1, 4, 0, 3, 6)
    nine = Carrier(tuple(f"n{i}" for i in range(9)), "example:nine")
    assert m.build_unicursal_shape(nine, stride=4).vertices == (0, 4, 8, 3, 7, 2, 6, 1, 5)
    twenty7 = Carrier(tuple(f"t{i}" for i in range(27)), "example:27")
    walk = m.build_unicursal_shape(twenty7, stride=13).vertices
    assert sorted(walk) == list(range(27)) and walk[:4] == (0, 13, 26, 12)
    binary = Carrier(("x", "y"), "example:two")
    b = m.build_unicursal_shape(binary, stride=1)
    assert b.vertices == (0, 1) and b.edges == ((0, 1), (1, 0))
    six = Carrier(tuple(f"h{i}" for i in range(6)), "example:six")
    _fails(m, lambda: m.build_unicursal_shape(six, stride=2), "non-coprime stride admitted as unicursal")
    _fails(m, lambda: m.build_unicursal_shape(six, stride=6), "noncanonical stride admitted")
    _fails(m, lambda: m.build_unicursal_shape(Carrier(("solo",), "one"), stride=1), "singleton coupling admitted")
    # field metric: equal p*R for every distinct pair, not the planar chord
    names = five.identities
    assert {star.pair_distance(a, c) for a in names for c in names if a != c} == {F(1, 2)}
    chord = lambda j, k: 2 * float(star.radius) * math.sin(math.pi * abs(j - k) / 5)  # noqa: E731
    assert abs(chord(0, 1) - chord(0, 2)) > 0.1  # chords differ; the field distance does not
    far = m.build_unicursal_shape(five, stride=2, coupling_scale=100)
    assert far.radius == 100 and far.pair_distance("v0", "v3") == 100
    assert m.build_unicursal_shape(five, stride=2, parent_radius=3, coupling_scale=F(1, 3)).radius == 1
    assert m.replay_unicursal_shape(star.record()) == star
    tampered = star.record()
    tampered["vertices"] = [0, 1, 2, 3, 4]
    _fails(m, lambda: m.replay_unicursal_shape(tampered), "tampered walk replayed")


def _orbit_order(m):
    """Walk read from the multiplicative orbit order instead of the stride action."""
    real = m.build_modular_orbit_geometry

    class G:
        def __init__(self, g):
            flat = [r for orbit in g.orbits for r in orbit]
            self.action = tuple(zip(range(len(flat)), flat))
    m.build_modular_orbit_geometry = lambda n, s: G(real(n, s))


def _noncoprime_admitted(m):
    m.gcd = lambda a, b: 1
    real = m.build_modular_orbit_geometry

    class G:
        def __init__(self, n, s):
            self.action = tuple((k, (k * s) % n) for k in range(n))
    m.build_modular_orbit_geometry = lambda n, s: G(n, s)


def _planar_chord_metric(m):
    def pair_distance(self, left, right):
        j, k = self.carrier.identities.index(left), self.carrier.identities.index(right)
        return F(2 * float(self.radius) * math.sin(math.pi * abs(j - k) / self.arity)).limit_denominator(10**6)
    m.UnicursalShape.pair_distance = pair_distance


def _walk_ordinal_turns(m):
    real = m.UnicursalShape.__post_init__

    def post(self):
        real(self)
        object.__setattr__(self, "turns", tuple(F(k, self.arity) for k in range(self.arity)))
    m.UnicursalShape.__post_init__ = post


def _capped_scale(m):
    m.UnicursalShape.radius = property(lambda self: self.parent_radius * min(self.coupling_scale, F(1)))


SUBSTITUTIONS = {
    "walk from multiplicative orbit order": _orbit_order,
    "non-coprime stride admitted": _noncoprime_admitted,
    "planar chord as the pair metric": _planar_chord_metric,
    "turns by walk ordinal instead of bearing": _walk_ordinal_turns,
    "coupling scale capped at one": _capped_scale,
}
