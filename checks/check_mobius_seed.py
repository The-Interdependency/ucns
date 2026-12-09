"""Spec check for src/ucns/mobius_seed.py (optional Möbius construction).

Checked only against its own declared Möbius function (Erin's ruling: Möbius is
an option ucns provides).

Declared function:
* docs/MOBIUS_SEED_OF_LIFE_V1.md (eae0776, Erin Spencer
  <erin.eps.hovel@gmail.com>; deleted from main in d4bf032, read from history),
  sections III-VIII;
* the source note docs/speculation/recursive-hypertoroidal-interference/
  SOURCE_NOTE.txt on agent/mobius-seed-of-life-v1 (bdc9d34, same author),
  section 4.

Checked here:
- Seven unit carriers: center O plus six ring centers C_k = (cos k pi/3, sin k pi/3).
- The W7 wheel structural graph, all 21 pairs (12 vesica d^2=1, 6 secant d^2=3,
  3 tangent d^2=4), 39 projected events and 13 nodes.
- NULL at the origin with six ring occurrences; it is not a vertex and not
  Structural Null.
- An anti-aligned first dyad (opposite chirality, half-turn seam displacement)
  and incremental outer phase.
- The surface law X(t+1,b) = X(t,-b), X(t+2,b) = X(t,b).
- NULL lanes H(sqrt3/5)(-1,+2,-2,+1,+3,-3), an origin margin of
  (4 sqrt3 - 1)/100, and alternating over/under at both events of every
  structural pair.
- Four boundary-relation events per structural pair are kept as declared,
  unrealized relation events.

Erin's ruling (2026-12-08, "idk"): the 1/12 outer phase increment is an
UNCONFIRMED parameter. This check never asserts 1/12. It asserts only that the
outer phases increase, and it re-runs the whole construction under three other
increment schedules (1/6, 1/24, 1/7) to show nothing depends on that choice.

Lift heights and the void are recomputed independently from the doc's formulas
in floats. Expected exact values are hand-typed.
"""
from fractions import Fraction as F
import dataclasses
import math

MODULE = "mobius_seed"
SPEC = "MOBIUS_SEED_OF_LIFE_V1.md (eae0776) + SOURCE_NOTE.txt (bdc9d34), erin.eps.hovel@gmail.com; 1/12 unconfirmed"

H, W = 1 / 5, 1 / 100
S3 = math.sqrt(3)


def _rejects(m, make):
    try:
        make()
    except m.MobiusSeedError:
        return
    raise AssertionError("construction accepted a geometrically wrong ledger")


def _z(k, t):
    """Doc section V/VII centerline height, written independently (k=None: center)."""
    beta = 0.0 if k is None else -(S3 / 5) * math.cos(k * math.pi / 3)
    return H * (math.sin(4 * math.pi * t) + beta)


def _with_increment(m, seed, step):
    bands = tuple(
        b if b.slot is m.BandSlot.CENTER else
        dataclasses.replace(b, twist_phase_turns=(F(1, 2) + b.slot.ring_index * step) % 1)
        for b in seed.bands
    )
    return m.MobiusSeedOfLife(bands, seed.nodes, seed.relations)


def _surface_and_void(m, seed):
    # 360-degree seam reversal and 720-degree return on every band
    for band in seed.bands:
        for t in (0.0, 0.13, 0.5, 0.77):
            for b in (W, W / 3):
                p0 = seed.surface_point(band.slot, t, b)
                p1 = seed.surface_point(band.slot, t + 1, -b)
                p2 = seed.surface_point(band.slot, t + 2, b)
                q1 = seed.surface_point(band.slot, t + 1, b)
                assert p0.distance_to(p1) < 1e-12, "one turn is not the seam at reversed breadth"
                assert p0.distance_to(p2) < 1e-12, "two turns do not return"
                assert p0.distance_to(q1) > 1e-4, "one turn returns without reversal"
    # the origin void, observed by dense sampling of all seven surfaces
    nearest = min(
        math.dist((0, 0, 0), (p.x, p.y, p.z))
        for band in seed.bands for i in range(1200)
        for b in (-W, -W / 2, 0.0, W / 2, W)
        for p in (seed.surface_point(band.slot, i / 1200, b),)
    )
    assert nearest > 0.05, f"surfaces approach the origin ({nearest})"


def check(m):
    seed = m.build_mobius_seed_of_life()
    Q = m.Qsqrt3
    by = seed.band_by_slot
    # carriers
    hand = {0: (1, 0), 1: (F(1, 2), F(1, 2)), 2: (F(-1, 2), F(1, 2)), 3: (-1, 0), 4: (F(-1, 2), F(-1, 2)), 5: (F(1, 2), F(-1, 2))}
    for k, (x, ys3) in hand.items():
        c = by[m.RING_SLOTS[k]].center
        assert c.x == Q(F(x), F(0))
        assert c.y == (Q(F(0), F(0)) if k in (0, 3) else Q(F(0), F(ys3)))
    assert by[m.BandSlot.CENTER].center == m.ORIGIN_2
    assert seed.radius == 1 and seed.lift_amplitude == F(1, 5) and seed.half_width == F(1, 100)
    # pair ledger and nodes
    assert len(seed.relations) == 21 and seed.pairwise_projection_event_count == 39 and len(seed.nodes) == 13
    assert sorted(r.center_distance_squared for r in seed.relations) == [1] * 12 + [3] * 6 + [4] * 3
    assert all(r.center_distance_squared == 1 for r in seed.structural_relations)
    null = seed.node_by_id["NULL"]
    assert null.point == m.ORIGIN_2 and set(null.incident_slots) == set(m.RING_SLOTS)
    assert not null.is_vertex and not null.is_structural_null
    assert seed.declared_structural_boundary_event_count == 48
    assert all(r.declared_boundary_relation_events == 4 for r in seed.structural_relations)
    assert all("not verified" in r.boundary_realization_standing for r in seed.structural_relations)
    # dyad and outer phase (increment itself unconfirmed: only monotone growth is asserted)
    centre, first = by[m.BandSlot.CENTER], by[m.RING_SLOTS[0]]
    assert centre.chirality.value == -first.chirality.value, "dyad twists are not anti-aligned"
    assert all(by[s].chirality == first.chirality for s in m.RING_SLOTS)
    assert (first.twist_phase_turns - centre.twist_phase_turns) % 1 == F(1, 2)
    phases = [by[s].twist_phase_turns for s in m.RING_SLOTS]
    unwrapped = [phases[0]] + [p if p > phases[0] else p + 1 for p in phases[1:]]
    assert all(b > a for a, b in zip(unwrapped, unwrapped[1:])), "outer phase is not incremental"
    # lanes and margin
    assert seed.null_lane_heights_exact() == tuple(Q(F(0), F(n, 25)) for n in (-1, 2, -2, 1, 3, -3))
    assert seed.origin_contact_margin_exact() == Q(F(-1, 100), F(4, 100))
    for slot, turn, height in seed.lifted_occurrences("NULL"):
        assert abs(height.rational + height.sqrt3 * S3 - _z(slot.ring_index, float(turn))) < 1e-12
    # alternating over/under on structural pairs, from the doc formula
    for r in seed.structural_relations:
        diffs = [_z(r.left.ring_index, float(e.left_turn)) - _z(r.right.ring_index, float(e.right_turn)) for e in r.events]
        assert abs(diffs[0]) > 1e-9 and abs(diffs[1]) > 1e-9 and (diffs[0] > 0) != (diffs[1] > 0)
    _surface_and_void(m, seed)
    # independence from the unconfirmed 1/12 increment
    for step in (F(1, 6), F(1, 24), F(1, 7)):
        alt = _with_increment(m, seed, step)
        assert alt.null_lane_heights_exact() == seed.null_lane_heights_exact()
        assert alt.origin_contact_margin_exact() == seed.origin_contact_margin_exact()
        _surface_and_void(m, alt)
    # geometry, not labels: wrong ledgers fail closed
    moved = tuple(dataclasses.replace(n, point=n.point + n.point) if n.node_id == "PETAL_2" else n for n in seed.nodes)
    _rejects(m, lambda: m.MobiusSeedOfLife(seed.bands, moved, seed.relations))
    bent = tuple(dataclasses.replace(b, center=b.center + b.center) if b.slot is m.RING_SLOTS[4] else b for b in seed.bands)
    _rejects(m, lambda: m.MobiusSeedOfLife(bent, seed.nodes, seed.relations))
    shifted = tuple(
        dataclasses.replace(r, events=(dataclasses.replace(r.events[0], left_turn=(r.events[0].left_turn + F(1, 6)) % 1),) + r.events[1:])
        if r.relation_id == "STRUCTURAL:CENTER-RING_0" else r for r in seed.relations)
    _rejects(m, lambda: m.MobiusSeedOfLife(seed.bands, seed.nodes, shifted))


# ------------------------------------------------------------- substitutions

def _surface(m, twist_of_t):
    def surface_point(self, slot, turn, breadth):
        band = self.band_by_slot[slot]
        t, b = float(turn), float(breadth)
        theta = math.tau * t
        twist = twist_of_t(band, t)
        core = self.centerline_point(slot, t)
        radial, vertical = b * math.cos(twist), b * math.sin(twist)
        return m.Point3(core.x + radial * math.cos(theta), core.y + radial * math.sin(theta), core.z + vertical)
    m.MobiusSeedOfLife.surface_point = surface_point


def _untwisted(m):
    _surface(m, lambda band, t: math.tau * float(band.twist_phase_turns))


def _full_twist(m):
    _surface(m, lambda band, t: band.chirality.value * math.tau * t + math.tau * float(band.twist_phase_turns))


def _same_chirality(m):
    real = m._build_bands
    m._build_bands = lambda: tuple(dataclasses.replace(b, chirality=m.TwistChirality.POSITIVE) for b in real())


def _flat_lift(m):
    m._outer_braid_bias = lambda index: m.ZERO_Q3


def _petal_by_label(m):
    real = m._build_nodes
    m._build_nodes = lambda: tuple(
        dataclasses.replace(n, point=m._ring_centers()[int(n.node_id[-1])]) if n.node_id.startswith("PETAL") else n
        for n in real())


def _drop_incidental(m):
    real = m._build_relations
    m._build_relations = lambda: tuple(r for r in real() if r.standing is not m.PairStanding.INCIDENTAL_TANGENCY)


def _float_projection(m):
    real = m._unit_circle_exact

    def unit(turn):
        p = real(turn)
        fx, fy = p.to_float()
        return m.ExactPoint2(m.Qsqrt3(F(fx)), m.Qsqrt3(F(fy)))
    m._unit_circle_exact = unit


SUBSTITUTIONS = {
    "untwisted (cylinder) bands": _untwisted,
    "full-twist bands": _full_twist,
    "same chirality for the dyad": _same_chirality,
    "flat lift (no braid lanes)": _flat_lift,
    "petal nodes placed by label": _petal_by_label,
    "silently dropped incidental pairs": _drop_incidental,
    "float projection instead of exact Q(sqrt3)": _float_projection,
}
