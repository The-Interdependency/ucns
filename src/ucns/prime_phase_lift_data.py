# === MODULE_BUILD ===
# id: ucns_prime_phase_lift_data
#   module_name: prime_phase_lift_data
#   module_kind: experiment
#   summary: constructs the exact P7 and P5 occurrence-turn, carrier-residue and node-generator ledgers from the rebuilt prime_primitives carrier geometry
#   owner: Erin Spencer
#   public_surface: P7_TURNS, P5_TURNS, P7_CARRIER_RESIDUES, P5_CARRIER_RESIDUES, P7_NODE_GENERATORS, P5_NODE_GENERATORS, GENERATORS, PhaseLiftDataError, exact_turn, node_points, turns_about_centers, orbit_positions, occurrence_turns, carrier_residues, node_generators, build_phase_lift_ledgers
#   internal_surface: exact Q(sqrt3) rotation stepping and exact angular order
#   auth_boundary: none
#   storage_boundary: none
#   network_boundary: none
#   user_data_boundary: none
#   admin_only: false
#   tests: checks/check_prime_phase_lift_data.py
#   rollout: rebuild approved by Erin Spencer 2026-12-08 (construction rule given by Erin); no frozen ledger remains
#   rollback: the frozen literal ledger is at c28141a and stays FAILED (no reproducing construction)
#   requires: ucns_prime_primitives_p7_p5
#   since: 2026-08-11
#   unresolved: centers are no longer exported here; consumers take exact centers from prime_primitives.ring_centers
# === END MODULE_BUILD ===

# === CONTRACTS ===
# id: prime_phase_lift_turns_are_node_angles
#   given: a carrier and a hypernode on it
#   then: the occurrence turn is the exact angle of the node about that carrier's center, found by exact 1/12-turn rotation in Q(sqrt3), never by floats or a table
# id: prime_phase_lift_residues_are_generator_powers
#   given: outer carrier R_i of P_p
#   then: its residue is g**i mod p with g = 3 for P7 and g = 2 for P5; C has residue 0
# id: prime_phase_lift_generators_follow_rotation_orbits
#   given: a hypernode
#   then: its generator is g**k mod p, where k counts 1/q-turn rotations about the origin from the lowest-angle member of its rotation orbit; the fixed origin node has k = 0
# id: prime_phase_lift_data_covers_every_p7_p5_hypernode
#   given: the P7 and P5 constructions
#   then: every primitive hypernode occurrence resolves to an exact carrier turn, residue lane and generator
# === END CONTRACTS ===
"""Exact phase-lift ledgers built from the prime_primitives construction.

Construction rule (Erin Spencer, 2026-12-08):
* turns are node angles about each carrier's center;
* residues are g**i mod p, with g = 3 for P7 and g = 2 for P5;
* node generators are g**k by rotation-orbit position.

Usage: ``build_phase_lift_ledgers(7)["turns"]["R0"]["P7_N11"] == Fraction(1, 6)``.
"""
from __future__ import annotations

from fractions import Fraction

from .prime_primitives import QSqrt3, carrier_complex, ring_centers

GENERATORS = {7: 3, 5: 2}
_STEPS = 12  # 1/12 turn is the finest rotation whose cosine and sine lie in Q(sqrt3)
_COS = QSqrt3(0, Fraction(1, 2))   # cos(1/12 turn) = sqrt3/2
_SIN = QSqrt3(Fraction(1, 2))      # sin(1/12 turn) = 1/2


class PhaseLiftDataError(ValueError):
    pass


def _rotate_back(v):
    """Rotate by -1/12 turn exactly."""
    x, y = v
    return (x * _COS + y * _SIN, y * _COS - x * _SIN)


def exact_turn(vector) -> Fraction:
    """Exact turn of a nonzero Q(sqrt3) vector by counting exact 1/12 rotations."""
    x, y = vector
    if x == QSqrt3(0) and y == QSqrt3(0):
        raise PhaseLiftDataError("zero vector has no turn")
    v = (QSqrt3.of(x), QSqrt3.of(y))
    for k in range(_STEPS):
        if v[1] == QSqrt3(0) and v[0].sign() > 0:
            return Fraction(k, _STEPS)
        v = _rotate_back(v)
    raise PhaseLiftDataError("angle is not a multiple of 1/12 turn")


def _angle_less(p, q) -> bool:
    """Exact counter-clockwise order from the positive x-axis (no angle values)."""
    def half(v):
        return 0 if v[1].sign() > 0 or (v[1] == QSqrt3(0) and v[0].sign() > 0) else 1
    hp, hq = half(p), half(q)
    if hp != hq:
        return hp < hq
    return (p[0] * q[1] - p[1] * q[0]).sign() > 0


def _rotation(steps_of_twelfth):
    """Exact (cos, sin) of steps/12 turn, built by exact rotation of (1, 0)."""
    x, y = QSqrt3(1), QSqrt3(0)
    for _ in range(steps_of_twelfth % _STEPS):
        x, y = x * _COS - y * _SIN, x * _SIN + y * _COS
    return x, y


def node_points(centers):
    """Hypernode ids and exact points of unit circles on ``centers`` (prime_primitives order)."""
    _pairs, nodes = carrier_complex(centers)
    return tuple((f"N{i:02d}", p, carriers) for i, (p, carriers) in enumerate(nodes))


def turns_about_centers(centers):
    """{carrier: {node: exact turn of node about the carrier center}}, sorted by turn."""
    out = {}
    nodes = node_points(centers)
    for label, center in centers.items():
        row = sorted((exact_turn((p[0] - center[0], p[1] - center[1])), node)
                     for node, p, carriers in nodes if label in carriers)
        out[label] = {node: turn for turn, node in row}
    return out


def orbit_positions(points, q):
    """{point index: k} where k counts exact 1/q-turn rotations about the origin
    from the lowest-angle member of the point's rotation orbit (origin: k = 0)."""
    if q < 1 or _STEPS % q:
        raise PhaseLiftDataError("1/q turn must be a multiple of 1/12 turn")
    c, s_ = _rotation(_STEPS // q)
    zero = QSqrt3(0)
    points = [(QSqrt3.of(x), QSqrt3.of(y)) for x, y in points]
    present = set(points)

    def rotate(p):
        return (p[0] * c - p[1] * s_, p[0] * s_ + p[1] * c)

    out = {}
    for i, p in enumerate(points):
        if p == (zero, zero):
            out[i] = 0
            continue
        orbit, cur = [p], rotate(p)
        while cur != p:
            if cur not in present:
                raise PhaseLiftDataError("rotation does not preserve the point set")
            orbit.append(cur)
            cur = rotate(cur)
        base = orbit[0]
        for member in orbit[1:]:
            if _angle_less(member, base):
                base = member
        k, cur = 0, base
        while cur != p:
            cur, k = rotate(cur), k + 1
        out[i] = k
    return out


def _check_prime(prime):
    if prime not in GENERATORS:
        raise PhaseLiftDataError("only P7 and P5 are declared")


def occurrence_turns(prime):
    _check_prime(prime)
    table = turns_about_centers(ring_centers(prime - 1))
    return {label: {f"P{prime}_{node}": t for node, t in row.items()} for label, row in table.items()}


def carrier_residues(prime):
    _check_prime(prime)
    g = GENERATORS[prime]
    return {label: 0 if label == "C" else pow(g, int(label[1:]), prime)
            for label in ring_centers(prime - 1)}


def node_generators(prime):
    _check_prime(prime)
    nodes = node_points(ring_centers(prime - 1))
    k = orbit_positions([p for _n, p, _c in nodes], prime - 1)
    g = GENERATORS[prime]
    return {f"P{prime}_{node}": pow(g, k[i], prime) for i, (node, _p, _c) in enumerate(nodes)}


def build_phase_lift_ledgers(prime):
    return {"turns": occurrence_turns(prime), "carrier_residues": carrier_residues(prime),
            "node_generators": node_generators(prime)}


P7_TURNS = occurrence_turns(7)
P5_TURNS = occurrence_turns(5)
P7_CARRIER_RESIDUES = carrier_residues(7)
P5_CARRIER_RESIDUES = carrier_residues(5)
P7_NODE_GENERATORS = node_generators(7)
P5_NODE_GENERATORS = node_generators(5)

__all__ = ["P7_TURNS", "P5_TURNS", "P7_CARRIER_RESIDUES", "P5_CARRIER_RESIDUES",
           "P7_NODE_GENERATORS", "P5_NODE_GENERATORS", "GENERATORS", "PhaseLiftDataError",
           "exact_turn", "node_points", "turns_about_centers", "orbit_positions", "occurrence_turns", "carrier_residues", "node_generators",
           "build_phase_lift_ledgers"]
