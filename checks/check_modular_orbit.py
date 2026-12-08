"""Spec check for src/ucns/modular_orbit.py.

Declared function: archive/CANON.md "Modular orbit geometry" (lines 188-216,
Erin Spencer <erin.eps.hovel@gmail.com>, 6ff5f95/ef98748) plus the module's
MSDMD CONTRACTS. T_{a,m}(x) = a*x mod m on a declared carrier S that is
nonempty, closed and bijective. Output: exact action edges, disjoint cycles,
periods and exact normalized circle positions r/m turns. A non-bijective map
is a functional graph and is never relabelled as cycle geometry.

Erin's ruling (2026-12-08): "the modulo m is the number of steps around the
circle". So residue r is r steps of 1/m turn. The action is checked as circle
geometry: the target's turn must equal a times the source's turn, reduced
mod one full turn.

Codex's 0c8e9fc lines (tuple/bool record admission) are suspect and are not
part of this check.
"""
from fractions import Fraction as F

MODULE = "modular_orbit"
SPEC = "archive/CANON.md:188-216 (erin.eps.hovel@gmail.com) + CONTRACTS + Erin ruling 2026-12-08"


def _fails(m, make, why):
    try:
        make()
    except m.ModularOrbitError:
        return
    raise AssertionError(why)


def check(m):
    g = m.build_modular_orbit_geometry(9, 2)
    assert g.orbits == ((0,), (1, 2, 4, 8, 7, 5), (3, 6)) and g.periods == (1, 6, 2)
    assert [p.turn for p in g.embedding] == [F(r, 9) for r in range(9)]
    assert g.turn_of(4) == F(4, 9) and g.target(8) == 7
    # the action is multiplication of circle turns by a, mod one turn, on many carriers
    for mod, a in ((9, 2), (7, 3), (12, 5), (12, 7), (157, 2), (10, 9)):
        geo = m.build_modular_orbit_geometry(mod, a)
        for r in geo.positions:
            assert geo.turn_of(geo.target(r)) == (a * geo.turn_of(r)) % 1
        # each cycle closes after its period steps around the circle
        for orbit, period in zip(geo.orbits, geo.periods):
            assert pow(a, period, mod) * orbit[0] % mod == orbit[0] and len(orbit) == period
    # hand-derived cycles
    assert m.build_modular_orbit_geometry(7, 3).orbits == ((0,), (1, 3, 2, 6, 4, 5))
    assert m.build_modular_orbit_geometry(12, 5).orbits == ((0,), (1, 5), (2, 10), (3,), (4, 8), (6,), (7, 11), (9,))
    assert m.build_modular_orbit_geometry(10, 9).orbits == ((0,), (1, 9), (2, 8), (3, 7), (4, 6), (5,))
    sub = m.build_modular_orbit_geometry(9, 2, positions=(3, 6))
    assert sub.orbits == ((3, 6),) and sub.embedding[1].turn == F(2, 3)
    assert m.build_modular_orbit_geometry(9, 11).multiplier == 2  # a reduced mod m
    # functional graphs are not relabelled as cycles
    _fails(m, lambda: m.build_modular_orbit_geometry(9, 3), "non-bijective map accepted as cycles")
    _fails(m, lambda: m.build_modular_orbit_geometry(9, 2, positions=(1, 2)), "carrier not closed accepted")
    _fails(m, lambda: m.build_modular_orbit_geometry(9, 2, positions=(9,)), "noncanonical residue accepted")
    _fails(m, lambda: m.build_modular_orbit_geometry(1, 1), "modulus 1 accepted")
    # contradictory direct records fail closed
    good = m.build_modular_orbit_geometry(7, 3)
    import dataclasses
    _fails(m, lambda: dataclasses.replace(good, embedding=tuple(
        m.CircularResiduePosition(p.residue, F(p.residue, 8)) for p in good.embedding)), "wrong r/m accepted")
    _fails(m, lambda: dataclasses.replace(good, orbits=((0,), (1, 2, 3, 4, 5, 6))), "wrong cycle order accepted")
    d = good.as_dict()
    assert set(d) == {"modulus", "multiplier", "positions", "action", "orbits", "periods", "embedding"}


def _additive(m):
    real = m.build_modular_orbit_geometry

    def build(modulus, multiplier, positions=None):
        g = real(modulus, 1, positions)  # identity-safe carrier, then relabel as x + a
        action = tuple((s, (s + multiplier) % modulus) for s in g.positions)
        return _Fake(g, action)
    m.build_modular_orbit_geometry = build


class _Fake:
    def __init__(self, g, action):
        self.__dict__.update({k: getattr(g, k) for k in ("modulus", "positions", "embedding", "orbits", "periods")})
        self.multiplier, self.action = g.multiplier, action
        self.embedding = g.embedding

    def target(self, r):
        return dict(self.action)[r]

    def turn_of(self, r):
        return dict((p.residue, p.turn) for p in self.embedding)[r]

    def as_dict(self):
        return {}


def _float_turns(m):
    m.CircularResiduePosition.__post_init__ = lambda self: None
    real = m.build_modular_orbit_geometry

    def build(modulus, multiplier, positions=None):
        g = real(modulus, multiplier, positions)
        object.__setattr__(g, "embedding", tuple(
            m.CircularResiduePosition(p.residue, p.residue / modulus) for p in g.embedding))
        return g
    m.build_modular_orbit_geometry = build


def _steps_off_by_one(m):
    """Circle divided into m-1 steps instead of m."""
    m.ModularOrbitGeometry.__post_init__ = lambda self: None
    real = m.build_modular_orbit_geometry

    def build(modulus, multiplier, positions=None):
        g = real(modulus, multiplier, positions)
        object.__setattr__(g, "embedding", tuple(
            m.CircularResiduePosition(p.residue, F(p.residue, modulus + 1)) for p in g.embedding))
        return g
    m.build_modular_orbit_geometry = build


def _functional_graph_relabelled(m):
    real = m.build_modular_orbit_geometry

    def build(modulus, multiplier, positions=None):
        try:
            return real(modulus, multiplier, positions)
        except m.ModularOrbitError:
            return real(modulus, 1, positions)
    m.build_modular_orbit_geometry = build


def _sorted_orbits(m):
    """Cycles reported as sorted residue sets (cycle order lost)."""
    real = m.build_modular_orbit_geometry

    def build(modulus, multiplier, positions=None):
        g = real(modulus, multiplier, positions)
        object.__setattr__(g, "orbits", tuple(tuple(sorted(o)) for o in g.orbits))
        return g
    m.build_modular_orbit_geometry = build


SUBSTITUTIONS = {
    "additive step x+a in place of multiplication": _additive,
    "float circle positions": _float_turns,
    "circle divided into the wrong number of steps": _steps_off_by_one,
    "functional graph relabelled as cycle geometry": _functional_graph_relabelled,
    "cycles as sorted sets (order lost)": _sorted_orbits,
}
