# === MODULE_BUILD ===
# id: ucns_prime_primitives_p7_p5
#   module_name: prime_primitives
#   module_kind: experiment
#   summary: constructs P7 first and P5 second from exact unit-circle carrier centers; pair relations, pair events, n-ary hypernodes and restrictions are computed from that construction; arithmetic primality stays separate from UCNS closed-primitive standing
#   owner: Erin Spencer
#   public_surface: QSqrt3, RelationKind, Hypernode, PrimePrimitive, is_arithmetic_prime, cycle_rank, dyadic_boundary, ring_centers, carrier_complex, build_prime_primitive, build_prime_seven, build_prime_five, family_certificate
#   internal_surface: exact Q(sqrt 3) arithmetic, exact unit-circle intersection, carrier incidence, deterministic hashing
#   auth_boundary: none
#   storage_boundary: none
#   network_boundary: none
#   user_data_boundary: none
#   admin_only: false
#   tests: checks/check_prime_primitives.py
#   rollout: nonselecting P7-first research artifact; lower-prime forms are restrictions, not construction parts
#   rollback: return this file to archive/src/ucns/prime_primitives.py
#   requires: none
#   since: 2026-08-11 (rebuilt from docs/UCNS_PRIME_PRIMITIVES.md on 2026-12-08, approved by Erin Spencer)
#   unresolved: P2 ontology, P3 artifact, smooth Möbius lift, phase field, physical event semantics, braid topology, spectral operator, zeta correspondence
# === END MODULE_BUILD ===

# === CONTRACTS ===
# id: prime_arithmetic_geometry_firewall
#   given: arithmetic primality and UCNS primitive standing are evaluated
#   then: the predicates remain separate and two remains arithmetic-prime
#   class: doctrine
#   since: 2026-08-11
#
# id: prime_two_cycle_boundary
#   given: K2 is tested under a closure axiom requiring a nontrivial relational cycle
#   then: its cycle rank is zero and it conditionally fails closed-primitive standing without changing arithmetic primality
#   class: doctrine
#   since: 2026-08-11
#
# id: prime_values_come_from_construction
#   given: a primitive is built or validated
#   then: pair distances, relation kinds, pair events, hypernode points and carrier sets are computed from exact carrier centers by exact unit-circle intersection; supplied ledgers that disagree with the construction fail closed, and inexact intersections fail closed instead of falling back to floats
#   class: correctness
#   since: 2026-12-08
#
# id: prime_p7_direct_exact_signature
#   given: P7 is constructed directly from one center plus six outer carriers
#   then: twenty-one pairs, thirty-nine projected pair events, and arity spectrum two-six three-six six-one reconcile exactly
#   class: correctness
#   since: 2026-08-11
#
# id: prime_p7_uniform_structural_relation
#   given: P7 spoke and adjacent-rim separations are measured
#   then: all twelve structural edges are unit-vesica relations and q equals six is the equal-spoke-rim ring order
#   class: correctness
#   since: 2026-08-11
#
# id: prime_p5_direct_exact_signature
#   given: P5 is constructed directly from one center plus four outer carriers
#   then: ten pairs, eighteen projected pair events, and arity spectrum two-twelve four-one reconcile exactly
#   class: correctness
#   since: 2026-08-11
#
# id: prime_restrictions_follow_construction
#   given: dyadic and triadic readouts are reported
#   then: they are derived restrictions and never treated as construction lineage
#   class: doctrine
#   since: 2026-08-11
# === END CONTRACTS ===

"""Direct P7 and P5 projected prime-primitive research candidates.

Rebuilt from docs/UCNS_PRIME_PRIMITIVES.md (Erin Spencer). Every carrier is a
radius-one circle. The centers are constructed exactly in Q(sqrt 3):

* P7: the six outer centers are built by the unit-vesica step. Each next center
  is the counterclockwise intersection of the central circle with the circle on
  the previous center, starting from (1, 0). No trigonometric table is used.
* P5: the four outer centers are the cardinal directions, built by exact
  quarter-turns of (1, 0).

Pair distances, relation kinds, projected pair events, hypernode points and
carrier sets are then computed by exact unit-circle intersection and incidence.

Standard arithmetic primality is not redefined. The exact conditional result
about two is only that K2 has cycle rank zero and fails a *declared* closure
criterion requiring a nontrivial relational cycle.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from enum import Enum
from fractions import Fraction
import hashlib
import itertools
import json
import math
from typing import Mapping

SOURCE_NAME = "Möbius Strips and Quantum Geometry.txt"
SOURCE_SHA256 = "dc3a94ca5070ffff8f2a246f48db77192b08f521e721bc7c2a011aa05ddeb9a1"
SCHEMA_VERSION = "0.2.0"


class PrimitiveError(ValueError):
    pass


# ---------------------------------------------------------------- exact field

@dataclass(frozen=True, slots=True)
class QSqrt3:
    """Exact number a + b*sqrt(3) with rational a, b."""

    a: Fraction = Fraction(0)
    b: Fraction = Fraction(0)

    def __post_init__(self) -> None:
        for value in (self.a, self.b):
            if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
                raise PrimitiveError("Q(sqrt3) parts must be exact rationals")
        object.__setattr__(self, "a", Fraction(self.a))
        object.__setattr__(self, "b", Fraction(self.b))

    @staticmethod
    def of(value: "QSqrt3 | int | Fraction") -> "QSqrt3":
        return value if isinstance(value, QSqrt3) else QSqrt3(Fraction(value))

    def __add__(self, other: "QSqrt3 | int | Fraction") -> "QSqrt3":
        o = QSqrt3.of(other)
        return QSqrt3(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self) -> "QSqrt3":
        return QSqrt3(-self.a, -self.b)

    def __sub__(self, other: "QSqrt3 | int | Fraction") -> "QSqrt3":
        return self + (-QSqrt3.of(other))

    def __rsub__(self, other: "QSqrt3 | int | Fraction") -> "QSqrt3":
        return QSqrt3.of(other) - self

    def __mul__(self, other: "QSqrt3 | int | Fraction") -> "QSqrt3":
        o = QSqrt3.of(other)
        return QSqrt3(self.a * o.a + 3 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def sign(self) -> int:
        a, b = self.a, self.b
        sa, sb = (a > 0) - (a < 0), (b > 0) - (b < 0)
        if sa == sb or sb == 0:
            return sa
        if sa == 0:
            return sb
        # opposite signs: compare a^2 with 3 b^2 (never equal: sqrt 3 is irrational)
        return sa if a * a > 3 * b * b else sb

    def __lt__(self, other: "QSqrt3 | int | Fraction") -> bool:
        return (self - other).sign() < 0

    def rational(self) -> Fraction:
        if self.b:
            raise PrimitiveError("value is not rational")
        return self.a

    def text(self) -> str:
        def coeff(b: Fraction) -> str:
            sign = "-" if b < 0 else ""
            n, d = abs(b.numerator), b.denominator
            return f"{sign}{'' if n == 1 else f'{n}*'}sqrt(3){'' if d == 1 else f'/{d}'}"
        if not self.b:
            return str(self.a)
        if not self.a:
            return coeff(self.b)
        tail = coeff(self.b)
        return f"{self.a}{tail if tail.startswith('-') else '+' + tail}"


def _sqrt_rational(r: Fraction) -> QSqrt3:
    """Exact square root inside Q(sqrt 3), or fail closed."""
    if r < 0:
        raise PrimitiveError("negative radicand")
    for scale, make in ((1, lambda s: QSqrt3(s)), (3, lambda s: QSqrt3(0, s))):
        q = r / scale
        n, d = math.isqrt(q.numerator), math.isqrt(q.denominator)
        if n * n == q.numerator and d * d == q.denominator:
            return make(Fraction(n, d))
    raise PrimitiveError(f"intersection leaves Q(sqrt3): sqrt({r})")


Point = tuple[QSqrt3, QSqrt3]


def _distance_squared(p: Point, q: Point) -> QSqrt3:
    dx, dy = q[0] - p[0], q[1] - p[1]
    return dx * dx + dy * dy


def _intersect(c1: Point, c2: Point) -> tuple[Point, ...]:
    """Exact intersection points of the unit circles centered at c1 and c2."""
    d2 = _distance_squared(c1, c2).rational()  # irrational d^2 has no exact sqrt here
    if d2 == 0:
        raise PrimitiveError("coincident carriers")
    if d2 > 4:
        return ()
    ux, uy = c2[0] - c1[0], c2[1] - c1[1]
    mx, my = c1[0] + ux * Fraction(1, 2), c1[1] + uy * Fraction(1, 2)
    if d2 == 4:
        return ((mx, my),)
    k = _sqrt_rational(1 / d2 - Fraction(1, 4))
    return ((mx - k * uy, my + k * ux), (mx + k * uy, my - k * ux))


def _carriers_through(point: Point, centers: Mapping[str, Point]) -> tuple[str, ...]:
    return tuple(sorted(label for label, c in centers.items() if _distance_squared(point, c) == QSqrt3(1)))


def _sort_key(point: Point):
    class _Key:
        __slots__ = ("p",)

        def __init__(self, p: Point) -> None:
            self.p = p

        def __lt__(self, other: "_Key") -> bool:
            if self.p[1] != other.p[1]:
                return self.p[1] < other.p[1]
            return self.p[0] < other.p[0]
    return _Key(point)


# ---------------------------------------------------------------- construction

class RelationKind(str, Enum):
    UNIT_VESICA = "unit-vesica"
    SECANT = "secant"
    TANGENT = "tangent"


def relation_kind(distance_squared: Fraction) -> RelationKind | None:
    if distance_squared == 1:
        return RelationKind.UNIT_VESICA
    if 0 < distance_squared < 4:
        return RelationKind.SECANT
    if distance_squared == 4:
        return RelationKind.TANGENT
    return None


def ring_centers(outer_order: int) -> dict[str, Point]:
    """Central carrier C plus an outer ring of unit-distance centers, built exactly."""
    origin: Point = (QSqrt3(0), QSqrt3(0))
    start: Point = (QSqrt3(1), QSqrt3(0))
    if outer_order == 6:
        # unit-vesica step: next center = CCW intersection of circle(C) with circle(previous)
        def step(p: Point) -> Point:
            options = _intersect(origin, p)
            ccw = [q for q in options if (p[0] * q[1] - p[1] * q[0]).sign() > 0]
            return ccw[0]
    elif outer_order == 4:
        def step(p: Point) -> Point:
            return (-p[1], p[0])  # exact quarter-turn
    else:
        raise PrimitiveError("only the declared P7 (q=6) and P5 (q=4) rings are constructed")
    centers: dict[str, Point] = {"C": origin}
    current = start
    for i in range(outer_order):
        centers[f"R{i}"] = current
        current = step(current)
    if current != start:
        raise PrimitiveError("outer ring does not close")
    return centers


def carrier_complex(centers: Mapping[str, Point]):
    """Compute the exact pair ledger and hypernodes of unit circles on ``centers``.

    Returns ``(pairs, nodes)`` where ``pairs`` is a tuple of ``(a, b, d2)``
    and ``nodes`` is a tuple of ``(point, carriers)`` sorted by (y, x).
    """
    labels = list(centers)
    pairs = []
    points: list[Point] = []
    for a, b in itertools.combinations(labels, 2):
        d2 = _distance_squared(centers[a], centers[b]).rational()
        pairs.append((a, b, int(d2) if d2.denominator == 1 else d2))
        for p in _intersect(centers[a], centers[b]):
            if p not in points:
                points.append(p)
    nodes = tuple((p, _carriers_through(p, centers)) for p in sorted(points, key=_sort_key))
    return tuple(pairs), nodes


def is_arithmetic_prime(n: int) -> bool:
    if isinstance(n, bool) or not isinstance(n, int):
        raise PrimitiveError("n must be an integer and nonboolean")
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    return all(n % d for d in range(3, math.isqrt(n) + 1, 2))


def cycle_rank(vertices: int, edges: int, components: int = 1) -> int:
    rank = edges - vertices + components
    if min(vertices, edges, components, rank) < 0:
        raise PrimitiveError("invalid graph counts")
    return rank


@dataclass(frozen=True, slots=True)
class Hypernode:
    node_id: str
    point: tuple[str, str]
    carriers: tuple[str, ...]

    @property
    def arity(self) -> int:
        return len(self.carriers)

    @property
    def pair_count(self) -> int:
        return self.arity * (self.arity - 1) // 2


def _structural(outer_order: int) -> tuple[tuple[str, str], ...]:
    return tuple(("C", f"R{i}") for i in range(outer_order)) + tuple(
        (f"R{i}", f"R{(i + 1) % outer_order}") for i in range(outer_order)
    )


@dataclass(frozen=True, slots=True)
class PrimePrimitive:
    prime: int
    name: str
    outer_order: int
    pair_distance_squared: tuple[tuple[str, str, object], ...]
    hypernodes: tuple[Hypernode, ...]
    structural_pairs: tuple[tuple[str, str], ...]
    unit_triangles: tuple[tuple[str, str, str], ...]
    centers: tuple[tuple[str, QSqrt3, QSqrt3], ...]

    def __post_init__(self) -> None:
        if not is_arithmetic_prime(self.prime) or self.outer_order != self.prime - 1:
            raise PrimitiveError("invalid prime label or outer order")
        centers = {label: (x, y) for label, x, y in self.centers}
        if set(centers) != {"C", *(f"R{i}" for i in range(self.outer_order))}:
            raise PrimitiveError("carrier centers must be C and the outer ring")
        if centers["C"] != (QSqrt3(0), QSqrt3(0)):
            raise PrimitiveError("central carrier must sit at the origin")
        # every value is re-derived from the construction; disagreement fails closed
        pairs, nodes = carrier_complex(centers)
        if tuple(sorted(self.pair_distance_squared)) != tuple(sorted(pairs)):
            raise PrimitiveError("pair ledger disagrees with the carrier construction")
        expected_nodes = tuple(
            Hypernode(f"P{self.prime}_N{i:02d}", (p[0].text(), p[1].text()), carriers)
            for i, (p, carriers) in enumerate(nodes)
        )
        if self.hypernodes != expected_nodes:
            raise PrimitiveError("hypernodes disagree with the carrier construction")
        if self.structural_pairs != _structural(self.outer_order):
            raise PrimitiveError("structural pairs are the wheel spokes and rims")
        unit = {tuple(sorted((a, b))) for a, b, d2 in pairs if d2 == 1}
        triangles = tuple(
            t for t in itertools.combinations(sorted(centers), 3)
            if all(tuple(sorted(e)) in unit for e in itertools.combinations(t, 2))
        )
        if tuple(sorted(self.unit_triangles)) != triangles:
            raise PrimitiveError("unit triangles disagree with the carrier construction")
        if self.pair_event_count != self.hypernode_pair_count:
            raise PrimitiveError("global event ledgers disagree")
        origin = [node for node in self.hypernodes if node.point == ("0", "0")]
        if len(origin) != 1 or origin[0].arity != self.outer_order:
            raise PrimitiveError("origin must be one outer-orbit hypernode")

    @property
    def relation_counts(self) -> dict[str, int]:
        counts = Counter(
            kind.value for _, _, d2 in self.pair_distance_squared
            if (kind := relation_kind(Fraction(d2))) is not None
        )
        return {kind.value: counts[kind.value] for kind in RelationKind}

    @property
    def pair_event_count(self) -> int:
        """Projected pair events: exact intersection points counted per carrier pair."""
        centers = {label: (x, y) for label, x, y in self.centers}
        return sum(len(_intersect(centers[a], centers[b])) for a, b, _ in self.pair_distance_squared)

    @property
    def hypernode_pair_count(self) -> int:
        return sum(node.pair_count for node in self.hypernodes)

    @property
    def arity_spectrum(self) -> dict[str, int]:
        counts = Counter(node.arity for node in self.hypernodes)
        return {str(k): counts[k] for k in sorted(counts)}

    @property
    def unit_pairs(self) -> tuple[tuple[str, str], ...]:
        return tuple((a, b) for a, b, d2 in self.pair_distance_squared if d2 == 1)

    @property
    def structural_cycle_rank(self) -> int:
        return cycle_rank(self.prime, len(self.structural_pairs))

    def payload(self) -> dict[str, object]:
        result: dict[str, object] = {
            "prime": self.prime,
            "arithmetic_prime": True,
            "ucns_standing": "direct-projected-candidate",
            "name": self.name,
            "carrier_count": self.prime,
            "outer_order": self.outer_order,
            "relation_counts": self.relation_counts,
            "pair_event_count": self.pair_event_count,
            "hypernode_count": len(self.hypernodes),
            "arity_spectrum": self.arity_spectrum,
            "origin": {
                "arity": self.outer_order,
                "pairwise_flattening": self.outer_order * (self.outer_order - 1) // 2,
                "standing": "one projected n-ary hypernode",
            },
            "structural_cycle_rank": self.structural_cycle_rank,
            "unit_pair_restrictions": len(self.unit_pairs),
            "unit_triangle_restrictions": len(self.unit_triangles),
            "construction": {
                "centers": {label: [x.text(), y.text()] for label, x, y in self.centers},
                "pair_distance_squared": [[a, b, str(d2)] for a, b, d2 in self.pair_distance_squared],
                "hypernodes": [[n.node_id, list(n.point), list(n.carriers)] for n in self.hypernodes],
            },
            "construction_lineage": "exact unit-circle centers; pairs, events and hypernodes computed; restrictions derived afterward",
            "mobius_lift": "unresolved; one-turn reversal and two-turn return required",
        }
        canonical = json.dumps(result, sort_keys=True, separators=(",", ":"))
        result["payload_sha256"] = hashlib.sha256(canonical.encode()).hexdigest()
        return result


def dyadic_boundary() -> dict[str, object]:
    return {
        "number": 2,
        "arithmetic_prime": is_arithmetic_prime(2),
        "relation_graph": "K2",
        "cycle_rank": cycle_rank(2, 1),
        "has_nontrivial_relational_cycle": False,
        "mobius_two_turn_return": True,
        "conditional_result": "not a closed primitive if positive relational cycle rank is required",
        "proof_boundary": "not a proof that 2 is nonprime in conventional arithmetic",
    }


_NAMES = {
    7: "Möbius prime-seven Seed projected primitive",
    5: "Möbius prime-five central-ring projected primitive",
}


def build_prime_primitive(prime: int) -> PrimePrimitive:
    if prime not in _NAMES:
        raise PrimitiveError("only P7 and P5 are declared constructions")
    q = prime - 1
    centers = ring_centers(q)
    pairs, nodes = carrier_complex(centers)
    hypernodes = tuple(
        Hypernode(f"P{prime}_N{i:02d}", (p[0].text(), p[1].text()), carriers)
        for i, (p, carriers) in enumerate(nodes)
    )
    unit = {tuple(sorted((a, b))) for a, b, d2 in pairs if d2 == 1}
    triangles = tuple(
        t for t in itertools.combinations(sorted(centers), 3)
        if all(tuple(sorted(e)) in unit for e in itertools.combinations(t, 2))
    )
    return PrimePrimitive(
        prime, _NAMES[prime], q, pairs, hypernodes, _structural(q), triangles,
        tuple((label, x, y) for label, (x, y) in centers.items()),
    )


def build_prime_seven() -> PrimePrimitive:
    return build_prime_primitive(7)


def build_prime_five() -> PrimePrimitive:
    return build_prime_primitive(5)


def rim_distance_squared(outer_order: int) -> Fraction:
    centers = ring_centers(outer_order)
    return _distance_squared(centers["R0"], centers["R1"]).rational()


def family_certificate() -> dict[str, object]:
    p7, p5 = build_prime_seven(), build_prime_five()
    result: dict[str, object] = {
        "schema": "ucns.prime-primitives",
        "schema_version": SCHEMA_VERSION,
        "authority": "Erin Spencer",
        "selection_effect": "none",
        "research_order": [7, 5],
        "source": {"name": SOURCE_NAME, "sha256": SOURCE_SHA256, "lines": [5, 6, 13, 14, 15, 16, 17]},
        "dyadic_boundary": dyadic_boundary(),
        "p7": p7.payload(),
        "p5": p5.payload(),
        "p7_unique_equal_relation_theorem": {
            "equation": "2*sin(pi/q)=1",
            "integer_domain": "q>=3",
            "unique_solution": 6,
            "constructed_rim_distance_squared": {"q6": str(rim_distance_squared(6)), "q4": str(rim_distance_squared(4))},
            "uniqueness_argument": "2*sin(pi/q) is strictly decreasing for q>=2, so q=6 is its only solution",
            "carrier_cardinality": 7,
        },
        "next": "construct a P7-native seam-compatible phase and lift on carriers and hypernodes; lift P5 afterward under the same protocol",
        "nonclaims": ["no arithmetic redefinition", "no full 3D Möbius embedding", "no zeta theorem", "no Riemann-hypothesis proof"],
    }
    canonical = json.dumps(result, sort_keys=True, separators=(",", ":"))
    result["payload_sha256"] = hashlib.sha256(canonical.encode()).hexdigest()
    return result
