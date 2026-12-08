"""Spec check for src/ucns/prime_phase_lift_data.py (rebuilt, approved by Erin).

Declared function: Erin Spencer's 2026-12-08 ruling (3:20/3:30 PM PT): build
the ledgers from the rebuilt prime_primitives:
- turns are node angles about each carrier's center;
- residues are g**i mod p, with g = 3 for P7 and g = 2 for P5;
- node generators are g**k by rotation-orbit position.
Nothing frozen may remain; the check must catch the literal tables.
Expected values are worked out by hand from the unit-circle geometry.
"""
import subprocess
import types
from fractions import Fraction as F
from pathlib import Path

MODULE = "prime_phase_lift_data"
SPEC = "Erin Spencer ruling 2026-12-08 (turns = node angles, g**i mod p, g**k by orbit position) + prime_primitives"
ROOT = Path(__file__).resolve().parents[1]


def check(m):
    from ucns.prime_primitives import QSqrt3 as Q, build_prime_seven, build_prime_five
    h = F(1, 2)
    r3 = Q(0, h)                               # sqrt3/2
    # exact turns of exact vectors (not floats, not a table)
    assert m.exact_turn((Q(1), Q(0))) == 0
    assert m.exact_turn((Q(h), r3)) == F(1, 6)
    assert m.exact_turn((Q(0, -2), Q(2))) == F(5, 12)          # (-2sqrt3, 2)
    assert m.exact_turn((Q(0), Q(-3))) == F(3, 4)
    for bad in [(Q(1), Q(1)), (Q(0), Q(0))]:                  # 1/8 turn leaves Q(sqrt3)-steps
        try:
            m.exact_turn(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("non-1/12 or zero angle accepted")
    # two unit circles one apart: nodes (1/2, -+sqrt3/2)
    pair = {"A": (Q(0), Q(0)), "B": (Q(1), Q(0))}
    assert m.turns_about_centers(pair) == {"A": {"N01": F(1, 6), "N00": F(5, 6)},
                                           "B": {"N01": F(1, 3), "N00": F(2, 3)}}
    # orbit positions on a square orbit plus a diagonal orbit and the origin
    pts = [(Q(2), Q(0)), (Q(0), Q(2)), (Q(-2), Q(0)), (Q(0), Q(-2)),
           (Q(-1), Q(-1)), (Q(1), Q(1)), (Q(-1), Q(1)), (Q(1), Q(-1)), (Q(0), Q(0))]
    assert m.orbit_positions(pts, 4) == {0: 0, 1: 1, 2: 2, 3: 3, 4: 2, 5: 0, 6: 1, 7: 3, 8: 0}
    # P7: C carries the inner hexagon at k/6; R0 = (1, 0) sees 1/6..5/6
    t7 = m.P7_TURNS
    assert sorted(t7["C"].values()) == [F(k, 6) for k in range(6)]
    assert sorted(t7["R0"].values()) == [F(k, 6) for k in range(1, 6)]
    assert t7["R0"]["P7_N06"] == F(1, 2)                       # origin seen from R0
    # P5: C sees {1,2,4,5,7,8,10,11}/12; R0 sees 1/4,1/3,1/2,2/3,3/4
    t5 = m.P5_TURNS
    assert sorted(t5["C"].values()) == [F(k, 12) for k in (1, 2, 4, 5, 7, 8, 10, 11)]
    assert sorted(t5["R0"].values()) == [F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4)]
    # every hypernode occurrence of the primitive is covered, on the right carriers
    for prim, turns in ((build_prime_seven(), t7), (build_prime_five(), t5)):
        occ = {(c, n.node_id) for n in prim.hypernodes for c in n.carriers}
        assert occ == {(c, node) for c, row in turns.items() for node in row}
    # residues: 3**i mod 7 and 2**i mod 5 (by hand)
    assert m.P7_CARRIER_RESIDUES == {"C": 0, "R0": 1, "R1": 3, "R2": 2, "R3": 6, "R4": 4, "R5": 5}
    assert m.P5_CARRIER_RESIDUES == {"C": 0, "R0": 1, "R1": 2, "R2": 4, "R3": 3}
    # generators: inner hexagon node at turn j/6 on C gets 3**j mod 7; origin gets 1
    g7 = m.P7_NODE_GENERATORS
    assert [g7[n] for n, _t in sorted(t7["C"].items(), key=lambda kv: kv[1])] == [1, 3, 2, 6, 4, 5]
    assert g7["P7_N06"] == 1 and m.P5_NODE_GENERATORS["P5_N06"] == 1
    assert sorted(g7.values()) == [1, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6]
    assert sorted(m.P5_NODE_GENERATORS.values()) == [1, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4]
    # the ledgers are produced by the construction: change g or the centers, and they follow
    assert m.node_generators(7) == g7 and m.occurrence_turns(5) == t5
    saved = dict(m.GENERATORS)
    try:
        m.GENERATORS[7] = 5                                   # another primitive root mod 7
        assert m.carrier_residues(7) == {"C": 0, "R0": 1, "R1": 5, "R2": 4, "R3": 6, "R4": 2, "R5": 3}
        assert sorted(m.node_generators(7).values()) == sorted(g7.values())
        g = m.node_generators(7)
        assert [g[n] for n, _t in sorted(t7["C"].items(), key=lambda kv: kv[1])] == [1, 5, 4, 6, 2, 3]
    finally:
        m.GENERATORS.clear()
        m.GENERATORS.update(saved)
    real = m.ring_centers
    try:
        def turned(q):                                        # whole construction turned 1/12
            c, s = (Q(0, h), Q(h))
            return {k: (x * c - y * s, x * s + y * c) for k, (x, y) in real(q).items()}
        m.ring_centers = turned
        assert sorted(m.occurrence_turns(7)["C"].values()) == [F(2 * k + 1, 12) for k in range(6)]
    finally:
        m.ring_centers = real


def _literal_tables(mod):
    src = subprocess.run(["git", "show", "c28141a:src/ucns/prime_phase_lift_data.py"],
                         cwd=ROOT, capture_output=True, text=True, check=True).stdout
    frozen = types.ModuleType("frozen")
    exec(compile(src, "frozen", "exec"), frozen.__dict__)
    for name in ("P7_TURNS", "P5_TURNS", "P7_CARRIER_RESIDUES", "P5_CARRIER_RESIDUES",
                 "P7_NODE_GENERATORS", "P5_NODE_GENERATORS"):
        setattr(mod, name, getattr(frozen, name))
    mod.occurrence_turns = lambda p: frozen.P7_TURNS if p == 7 else frozen.P5_TURNS
    mod.carrier_residues = lambda p: frozen.P7_CARRIER_RESIDUES if p == 7 else frozen.P5_CARRIER_RESIDUES
    mod.node_generators = lambda p: frozen.P7_NODE_GENERATORS if p == 7 else frozen.P5_NODE_GENERATORS


def _float_turns(mod):
    import math

    def turn(v):
        x, y = (float(c.a) + float(c.b) * math.sqrt(3) for c in v)
        return F(math.atan2(y, x) / (2 * math.pi) % 1).limit_denominator(1 << 20) if (x, y) != (0, 0) else 1 / 0
    mod.exact_turn = turn


def _residue_is_index(mod):
    mod.carrier_residues = lambda p: {lab: 0 if lab == "C" else int(lab[1:]) + 1
                                      for lab in mod.ring_centers(p - 1)}


def _generator_by_sort_index(mod):
    def gens(p):
        nodes = mod.node_points(mod.ring_centers(p - 1))
        return {f"P{p}_{n}": pow(mod.GENERATORS[p], i % (p - 1), p) for i, (n, _x, _c) in enumerate(nodes)}
    mod.node_generators = gens


def _turns_about_origin(mod):
    def turns(centers):
        out = {}
        for label in centers:
            row = sorted((mod.exact_turn(p) if p != (mod.QSqrt3(0), mod.QSqrt3(0)) else F(0), n)
                         for n, p, cs in mod.node_points(centers) if label in cs)
            out[label] = {n: t for t, n in row}
        return out
    mod.turns_about_centers = turns


def _highest_angle_base(mod):
    real = mod._angle_less
    mod._angle_less = lambda p, q: real(q, p)


SUBSTITUTIONS = {
    "frozen literal tables (c28141a)": _literal_tables,
    "float atan2 turns": _float_turns,
    "residue = carrier index, not g**i": _residue_is_index,
    "generator by sort index, not orbit position": _generator_by_sort_index,
    "turn about the origin, not the carrier center": _turns_about_origin,
    "orbit base = highest angle": _highest_angle_base,
}
