"""Spec check for src/ucns/prime_primitives.py, rebuilt from spec (approved by Erin, 2026-12-08).

Declared function: docs/UCNS_PRIME_PRIMITIVES.md (c3c00a8, Erin Spencer
<erin.eps.hovel@gmail.com>; deleted from main in d4bf032, read from d4bf032^).
* P7 is one central radius-one carrier plus six radius-one outer carriers on a
  regular unit hexagon. Pair counts are 12 unit vesica (d^2=1), 6 secant (d^2=3)
  and 3 tangent (d^2=4). There are 39 projected pair events on 13 hypernodes
  with arity spectrum {2^6, 3^6, 6^1}, and the origin is one arity-6 hypernode.
  There are 12 unit dyadic and 6 all-unit triadic restrictions, and q=6 is the
  equal spoke/rim order.
* P5 is a center plus four cardinal carriers. Pair counts are 4/4/2 with
  d^2 = 1/2/4. There are 18 events on 13 hypernodes with spectrum
  {2^12, 4^1}, and no all-unit triad.
Erin's ruling (2026-12-08): the values must come out of the construction, not
tables. Moved hypernodes, a changed ring table or swapped carrier labels must
change the result or fail, and a lookup-table substitute must be caught.

Every expected value below is hand-typed. The P7/P5 hypernode coordinates were
derived by hand from the circle geometry and cross-checked by an independent
float intersection on 2026-12-08.
"""
from fractions import Fraction as F
import dataclasses

MODULE = "prime_primitives"
SPEC = "docs/UCNS_PRIME_PRIMITIVES.md (c3c00a8, erin.eps.hovel@gmail.com) + Erin ruling 2026-12-08"

P7_NODES = {
    ("0", "-sqrt(3)"): ("R4", "R5"),
    ("-3/2", "-sqrt(3)/2"): ("R3", "R4"),
    ("-1/2", "-sqrt(3)/2"): ("C", "R3", "R5"),
    ("1/2", "-sqrt(3)/2"): ("C", "R0", "R4"),
    ("3/2", "-sqrt(3)/2"): ("R0", "R5"),
    ("-1", "0"): ("C", "R2", "R4"),
    ("0", "0"): ("R0", "R1", "R2", "R3", "R4", "R5"),
    ("1", "0"): ("C", "R1", "R5"),
    ("-3/2", "sqrt(3)/2"): ("R2", "R3"),
    ("-1/2", "sqrt(3)/2"): ("C", "R1", "R3"),
    ("1/2", "sqrt(3)/2"): ("C", "R0", "R2"),
    ("3/2", "sqrt(3)/2"): ("R0", "R1"),
    ("0", "sqrt(3)"): ("R1", "R2"),
}
P5_NODES = {
    ("-1", "-1"): ("R2", "R3"), ("1", "-1"): ("R0", "R3"),
    ("-1/2", "-sqrt(3)/2"): ("C", "R2"), ("1/2", "-sqrt(3)/2"): ("C", "R0"),
    ("-sqrt(3)/2", "-1/2"): ("C", "R3"), ("sqrt(3)/2", "-1/2"): ("C", "R3"),
    ("0", "0"): ("R0", "R1", "R2", "R3"),
    ("-sqrt(3)/2", "1/2"): ("C", "R1"), ("sqrt(3)/2", "1/2"): ("C", "R1"),
    ("-1/2", "sqrt(3)/2"): ("C", "R2"), ("1/2", "sqrt(3)/2"): ("C", "R0"),
    ("-1", "1"): ("R1", "R2"), ("1", "1"): ("R0", "R1"),
}


def _complex(m, centers):
    Q = m.QSqrt3
    exact = {k: (Q(F(x[0]), F(x[1])), Q(F(y[0]), F(y[1]))) for k, (x, y) in centers.items()}
    pairs, nodes = m.carrier_complex(exact)
    return ({(a, b): F(d) for a, b, d in pairs},
            {(p[0].text(), p[1].text()): tuple(c) for p, c in nodes})


def _rejects(m, make):
    try:
        make()
    except m.PrimitiveError:
        return
    raise AssertionError("a ledger that disagrees with the construction was accepted")


def check(m):
    Q = m.QSqrt3
    # exact field sanity (sqrt 3 squared is 3; ordering of a + b sqrt3)
    s3 = Q(0, 1)
    assert s3 * s3 == Q(3) and Q(F(-174, 100), 1) < Q(0) and Q(0) < Q(F(-173, 100), 1)

    # --- the construction on configurations no lookup table carries ---------
    # (a) unit vesica: centers (0,0), (1,0) -> (1/2, +-sqrt3/2)
    pairs, nodes = _complex(m, {"A": ((0, 0), (0, 0)), "B": ((1, 0), (0, 0))})
    assert pairs == {("A", "B"): 1}
    assert nodes == {("1/2", "-sqrt(3)/2"): ("A", "B"), ("1/2", "sqrt(3)/2"): ("A", "B")}
    # (b) tangent: (0,0), (2,0) -> single point (1,0)
    pairs, nodes = _complex(m, {"A": ((0, 0), (0, 0)), "B": ((2, 0), (0, 0))})
    assert pairs == {("A", "B"): 4} and nodes == {("1", "0"): ("A", "B")}
    # (c) secant d^2 = 2: (0,0), (1,1) -> (1,0), (0,1)
    pairs, nodes = _complex(m, {"A": ((0, 0), (0, 0)), "B": ((1, 0), (1, 0))})
    assert pairs == {("A", "B"): 2} and nodes == {("1", "0"): ("A", "B"), ("0", "1"): ("A", "B")}
    # (d) disjoint: (0,0), (3,0)
    pairs, nodes = _complex(m, {"A": ((0, 0), (0, 0)), "B": ((3, 0), (0, 0))})
    assert pairs == {("A", "B"): 9} and nodes == {}
    # (e) triple point: three circles through the origin, centers 120 degrees apart
    pairs, nodes = _complex(m, {"A": ((1, 0), (0, 0)),
                                "B": ((F(-1, 2), 0), (0, F(1, 2))),
                                "D": ((F(-1, 2), 0), (0, F(-1, 2)))})
    assert set(pairs.values()) == {3}
    assert nodes == {("0", "0"): ("A", "B", "D"), ("1/2", "sqrt(3)/2"): ("A", "B"),
                     ("1/2", "-sqrt(3)/2"): ("A", "D"), ("-1", "0"): ("B", "D")}
    # (f) an intersection outside Q(sqrt3) fails closed (no float fallback)
    _rejects(m, lambda: _complex(m, {"A": ((0, 0), (0, 0)), "B": ((F(1, 3), 0), (0, 0))}))

    # --- P7 ------------------------------------------------------------------
    p7 = m.build_prime_seven()
    assert {k: (x.text(), y.text()) for k, x, y in p7.centers} == {
        "C": ("0", "0"), "R0": ("1", "0"), "R1": ("1/2", "sqrt(3)/2"), "R2": ("-1/2", "sqrt(3)/2"),
        "R3": ("-1", "0"), "R4": ("-1/2", "-sqrt(3)/2"), "R5": ("1/2", "-sqrt(3)/2")}
    assert p7.relation_counts == {"unit-vesica": 12, "secant": 6, "tangent": 3}
    assert sorted(F(d) for *_, d in p7.pair_distance_squared) == [1] * 12 + [3] * 6 + [4] * 3
    assert p7.pair_event_count == 39 == p7.hypernode_pair_count
    assert {n.point: n.carriers for n in p7.hypernodes} == P7_NODES
    assert p7.arity_spectrum == {"2": 6, "3": 6, "6": 1}
    assert len(p7.unit_pairs) == 12 and len(p7.unit_triangles) == 6 and p7.structural_cycle_rank == 6
    unit = {tuple(sorted(p)) for p in p7.unit_pairs}
    assert all(tuple(sorted(e)) in unit for e in p7.structural_pairs)  # all 12 wheel edges unit
    cert = m.family_certificate()
    assert cert["p7_unique_equal_relation_theorem"]["constructed_rim_distance_squared"] == {"q6": "1", "q4": "2"}

    # --- P5 ------------------------------------------------------------------
    p5 = m.build_prime_five()
    assert p5.relation_counts == {"unit-vesica": 4, "secant": 4, "tangent": 2}
    assert sorted(F(d) for *_, d in p5.pair_distance_squared) == [1] * 4 + [2] * 4 + [4] * 2
    assert p5.pair_event_count == 18 == p5.hypernode_pair_count
    assert {n.point: n.carriers for n in p5.hypernodes} == P5_NODES
    assert p5.arity_spectrum == {"2": 12, "4": 1} and len(p5.unit_triangles) == 0
    assert m.is_arithmetic_prime(2) and m.dyadic_boundary()["cycle_rank"] == 0

    # --- the three earlier probes must now fail ------------------------------
    moved = tuple(dataclasses.replace(n, point=("5", "5")) if n.point != ("0", "0") else n for n in p7.hypernodes)
    _rejects(m, lambda: dataclasses.replace(p7, hypernodes=moved))
    table = {1: 1, 2: 2, 3: 4}
    tabled = tuple((a, b, 1 if a == "C" else table[min(abs(int(a[1:]) - int(b[1:])), 6 - abs(int(a[1:]) - int(b[1:])))])
                   for a, b, _ in p7.pair_distance_squared)
    _rejects(m, lambda: dataclasses.replace(p7, pair_distance_squared=tabled))
    swap = {"R0": "R3", "R3": "R0"}
    swapped = tuple(dataclasses.replace(n, carriers=tuple(sorted(swap.get(c, c) for c in n.carriers))) for n in p7.hypernodes)
    _rejects(m, lambda: dataclasses.replace(p7, hypernodes=swapped))
    # moving a carrier center changes everything derived from it
    bent = tuple((k, x + (F(1, 10) if k == "R0" else 0), y) for k, x, y in p7.centers)
    _rejects(m, lambda: dataclasses.replace(p7, centers=bent))
    # the payload now carries the construction, so geometry is in the hash
    assert p7.payload()["construction"]["hypernodes"][6] == ["P7_N06", ["0", "0"], ["R0", "R1", "R2", "R3", "R4", "R5"]]


# ------------------------------------------------------------- substitutions

def _lookup_table(m):
    """Answers from a frozen table for the known P7/P5 inputs; nothing computed."""
    real = m.carrier_complex
    frozen = {}
    for q in (6, 4):
        c = m.ring_centers(q)
        frozen[tuple(sorted(c.items(), key=lambda kv: kv[0]))] = real(c)

    def table(centers):
        key = tuple(sorted(centers.items(), key=lambda kv: kv[0]))
        if key not in frozen:
            return (), ()
        return frozen[key]
    m.carrier_complex = table


def _ring_step_table(m):
    """Pair distances from the archived ring-step table instead of the centers."""
    real = m._distance_squared
    steps = {0: 0, 1: 1, 2: 3, 3: 4}

    def dist(p, q):
        d = real(p, q)
        return m.QSqrt3(steps.get(int(d.a), d.a)) if d.b == 0 and d.a.denominator == 1 else d
    m._distance_squared = dist


def _float_intersection(m):
    import math
    real = m._intersect

    def inter(c1, c2):
        out = []
        for x, y in real(c1, c2):
            fx = float(x.a) + float(x.b) * math.sqrt(3)
            fy = float(y.a) + float(y.b) * math.sqrt(3)
            out.append((m.QSqrt3(F(fx)), m.QSqrt3(F(fy))))
        return tuple(out)
    m._intersect = inter


def _pairwise_only(m):
    """Hypernode carriers = the generating pair only (n-ary node flattened)."""
    def carrier_complex(centers):
        import itertools
        pairs, nodes, seen = [], [], set()
        for a, b in itertools.combinations(list(centers), 2):
            d2 = m._distance_squared(centers[a], centers[b]).rational()
            pairs.append((a, b, int(d2) if d2.denominator == 1 else d2))
            for p in m._intersect(centers[a], centers[b]):
                if p not in seen:
                    seen.add(p)
                    nodes.append((p, (a, b)))
        return tuple(pairs), tuple(sorted(nodes, key=lambda n: m._sort_key(n[0])))
    m.carrier_complex = carrier_complex


def _validation_off(m):
    m.PrimePrimitive.__post_init__ = lambda self: None


def _archived_literal_module(m):
    """The whole archived (table/literal) prime_primitives in place of the rebuild."""
    import importlib.util
    from pathlib import Path
    path = Path(__file__).resolve().parents[1] / "archive" / "src" / "ucns" / "prime_primitives.py"
    if not path.exists():  # archived copy left the tree with the rebuild; use git history
        import subprocess
        src = subprocess.run(["git", "show", "c28141a:src/ucns/prime_primitives.py"], capture_output=True,
                             text=True, check=True, cwd=path.parents[3]).stdout
        ns: dict = {"__name__": "ucns.prime_primitives_archived"}
        import sys, types
        mod = types.ModuleType(ns["__name__"])
        sys.modules[ns["__name__"]] = mod
        exec(compile(src, "archived_prime_primitives.py", "exec"), mod.__dict__)
    else:
        spec = importlib.util.spec_from_file_location("archived_pp", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    for name in dir(mod):
        if not name.startswith("__"):
            setattr(m, name, getattr(mod, name))


SUBSTITUTIONS = {
    "lookup table for the known P7/P5 inputs": _lookup_table,
    "ring-step distance table instead of centers": _ring_step_table,
    "float intersection points": _float_intersection,
    "pairwise-only carriers (n-ary node flattened)": _pairwise_only,
    "construction validation removed (probes accepted)": _validation_off,
    "archived literal module": _archived_literal_module,
}
