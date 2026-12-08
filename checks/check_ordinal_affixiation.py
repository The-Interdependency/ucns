"""Spec check for src/ucns/ordinal_affixiation.py (Recovery ledger U-4).

Declared function (module MSDMD CONTRACTS ordinal_exact_placement,
ordinal_recursive_recovery, ordinal_equidistant_initial_field; CANON.md:117-121;
AGENTS.md "UCHC affixiation consumes the native ordinal disc stack..."; all
Erin Spencer <erin.eps.hovel@gmail.com>, commit 0c22371): in a closed
construction of n ordered participants, occurrence i (zero-based) is placed at
exact radius R/2**(n-i) and at its unchanged exact carrier turn index/arity.
Closed constructions keep their interiors, order and multiplicity; frames are
local; no cross-frame lift.

Construction-performance point: the check recovers order and identity from the
geometric placements alone (halving exponent and carrier turn), with the
participant list shuffled away. A construction that stored order only as a list
index and attached a decorative radius would fail.

Caveat: CANON.md:117-121 cites Erin's 2026-11-24 radius-halving clarification
from conversation, not a repo artifact (Recovery: hmmm). Native Möbius lift is
declared unresolved by the module and is not claimed.
"""
from fractions import Fraction as F
import random

MODULE = "ordinal_affixiation"
SPEC = "module CONTRACTS + CANON.md:117-121 (erin.eps.hovel@gmail.com)"


def _raises(exc, fn, *args, **kw):
    try:
        fn(*args, **kw)
    except exc:
        return
    raise AssertionError(f"{fn.__name__} did not refuse {args!r}")


def _order_from_geometry(m, construction, carrier):
    """Rebuild the ordered identities from shuffled placement records only."""
    records = [construction.placement(i).record() for i in range(len(construction.participants))]
    random.Random(7).shuffle(records)
    exps = [r["radius"]["power_of_two_denominator"] for r in records]
    assert len(set(exps)) == len(exps), "placements are not geometrically ordered"
    records.sort(key=lambda r: -r["radius"]["power_of_two_denominator"])
    out = []
    for r in records:
        num, den = r["turn"]
        index = F(num, den) * len(carrier.identities)
        assert index.denominator == 1
        out.append(carrier.identities[int(index)])
    return tuple(out)


def check(m):
    c = m.Carrier(("A", "B", "C", "D"), "check-v1")
    assert [c.turn(x) for x in "ABCD"] == [F(0), F(1, 4), F(1, 2), F(3, 4)]
    word = m.affixiate("ABCD", tuple(m.Participant.atom(c, x) for x in "ABCD"),
                       origin="SPACE", relation="ordered", source="check")
    assert [word.placement(i).radius() for i in range(4)] == [F(1, 16), F(1, 8), F(1, 4), F(1, 2)]
    assert [word.placement(i).radius(F(1, 3)) for i in range(4)] == [F(1, 48), F(1, 24), F(1, 12), F(1, 6)]
    assert [word.placement(i).turn for i in range(4)] == [F(0), F(1, 4), F(1, 2), F(3, 4)]
    assert all(type(word.placement(i).radius()) is F for i in range(4))
    # repeated identities: same turn, distinct radii
    aba = m.affixiate("ABA", tuple(m.Participant.atom(c, x) for x in "ABA"),
                      origin="SPACE", relation="ordered", source="check")
    assert [(aba.placement(i).turn, aba.placement(i).radius()) for i in range(3)] == [
        (F(0), F(1, 8)), (F(1, 4), F(1, 4)), (F(0), F(1, 2))]
    # order and multiplicity are carried by the placements themselves
    assert _order_from_geometry(m, word, c) == ("A", "B", "C", "D")
    assert _order_from_geometry(m, aba, c) == ("A", "B", "A")
    dcba = m.affixiate("DCBA", tuple(m.Participant.atom(c, x) for x in "DCBA"),
                       origin="SPACE", relation="ordered", source="check")
    assert _order_from_geometry(m, dcba, c) == ("D", "C", "B", "A")
    # closed constructions keep their local interiors; no re-halving, no flattening
    ab = m.affixiate("AB", (m.Participant.atom(c, "A"), m.Participant.atom(c, "B")),
                     origin="SPACE", relation="ordered", source="check")
    outer_c = m.Carrier(("AB", "C"), "outer-v1")
    outer = m.affixiate("AB C", (m.Participant.closed(outer_c, ab), m.Participant.atom(outer_c, "C")),
                        origin="SPACE", relation="ordered", source="check")
    assert outer.recover() == ("A", "B", "C")
    assert outer.placement(0).radius() == F(1, 4) and outer.placement(1).radius() == F(1, 2)
    inner = outer.participants[0].interior
    assert inner is ab and [inner.placement(i).radius() for i in range(2)] == [F(1, 4), F(1, 2)]
    twice = m.affixiate("AB AB", (m.Participant.closed(outer_c, ab),) * 2,
                        origin="SPACE", relation="pair", source="check")
    assert twice.recover() == ("A", "B", "A", "B")
    # initial equidistant field
    assert c.initial_distance("A", "C", 5) == 5 and c.initial_distance("B", "B") == 0
    # exactness and refusals
    _raises(ValueError, word.placement(0).radius, 0.5)
    _raises(ValueError, c.index, "Z")
    _raises(ValueError, m.Carrier, ("A", "A"), "dup")


def _equal_radius(m):
    def placement(self, ordinal):
        return m.Placement(self.participants[ordinal], 1)
    m.Construction.placement = placement


def _reversed_halving(m):
    def placement(self, ordinal):
        return m.Placement(self.participants[ordinal], ordinal + 1)
    m.Construction.placement = placement


def _float_radius(m):
    def radius(self, frame_radius=1):
        return F(float(m._positive(frame_radius)) * 0.5 ** self.exponent)
    m.Placement.radius = radius


def _label_turn(m):
    def turn(self, identity):
        self.index(identity)
        return F(ord(identity[0]) % len(self.identities), len(self.identities))
    m.Carrier.turn = turn


def _flattened_closure(m):
    original = m.Participant.closed.__func__

    def closed(cls, carrier, interior):
        original(cls, carrier, interior)
        return cls(carrier, interior.identity)  # interior dropped, label kept
    m.Participant.closed = classmethod(closed)


SUBSTITUTIONS = {
    "equal radius for every occurrence (order only in list index)": _equal_radius,
    "reversed halving (newest smallest)": _reversed_halving,
    "float radius arithmetic": _float_radius,
    "turn from a code-point label instead of carrier position": _label_turn,
    "closed interior flattened to its label": _flattened_closure,
}
