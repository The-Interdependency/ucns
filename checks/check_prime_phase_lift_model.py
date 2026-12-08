"""Spec check for src/ucns/prime_phase_lift_model.py (import switched to ring_centers).

Declared function: docs/UCNS_P7_PHASE_LIFT.md (778bdaa, Erin Spencer
<erin.eps.hovel@gmail.com>; at d4bf032^):
- phase family Phi_C(t) = omega*t, Phi_Ri(t) = i*k/p (mod 1);
- strip half-width w = 1/100; clearance = min event gap - 2w; origin void
  lower bound = min |origin height| - w;
- lifted height is a periodic piecewise-linear interpolation through the
  exact event lanes;
- breadth frame 2*pi*(t/2 + Phi_i(t)), giving X(t+1,u) = X(t,-u) and
  X(t+2,u) = X(t,u) (binary64 residuals below 3e-15);
- projected coincidence and strict braid order are typed separately.
Centers come from prime_primitives.ring_centers (Erin, 2026-12-08). The heights
used here are hand-chosen test lanes (2c-7)/20 + j/1000, not the lift law, which
belongs to prime_phase_lift.
"""
from fractions import Fraction as F
import math

MODULE = "prime_phase_lift_model"
SPEC = "docs/UCNS_P7_PHASE_LIFT.md (778bdaa, erin.eps.hovel) + Erin ruling 2026-12-08 (ring_centers)"
LABELS7 = ["C"] + [f"R{i}" for i in range(6)]


def _candidate(m, prime=7, omega=3, k=3):
    from ucns.prime_primitives import build_prime_primitive
    from ucns.prime_phase_lift_data import occurrence_turns
    prim = build_prime_primitive(prime)
    turns = occurrence_turns(prime)
    labels = ["C"] + [f"R{i}" for i in range(prime - 1)]
    law = m.PhaseLaw(prime, omega, F(k, prime), F(1, prime), 0, 0)
    nodes = []
    for j, h in enumerate(prim.hypernodes):
        occ = tuple(m.LiftOccurrence(c, turns[c][h.node_id], law.phase(c, turns[c][h.node_id]), 1,
                                     F(2 * labels.index(c) - 7, 20) + F(j, 1000)) for c in h.carriers)
        nodes.append(m.LiftHypernode(h.node_id, h.point, occ))
    return m.PrimePhaseLiftCandidate(prim, law, tuple(nodes), (), 3)


def check(m):
    assert m.HALF_WIDTH == F(1, 100) and m.LANE_SPACING == F(1, 10)
    c = _candidate(m)
    law = c.phase_law
    assert law.phase("C", F(1, 6)) == F(1, 2) and law.phase("C", F(5, 6)) == F(1, 2)
    assert law.phase("R2", F(1, 3)) == F(6, 7) and law.phase("R2", F(0)) == F(6, 7)
    assert law.phase("R5", F(1, 2)) == F(1, 7)
    assert m._min_gap([F(0), F(6, 7)]) == F(1, 7)          # cyclic gap wraps
    # origin of P7 is one arity-six node
    assert c.origin.arity == 6 and {o.carrier for o in c.origin.occurrences} == set(LABELS7[1:])
    # gaps: different carriers differ by >= 1/10 minus the j/1000 offsets, same node same j
    assert c.minimum_height_gap == F(1, 10)
    assert c.event_ribbon_clearance == F(2, 25)
    assert c.origin_void_lower_bound == F(1, 20) - F(6, 1000) - F(1, 100)   # lane c=3 at -1/20 + 6/1000
    # periodic piecewise-linear lift through the knots of carrier R0
    knots = sorted((o.turn, o.height) for n in c.hypernodes for o in n.occurrences if o.carrier == "R0")
    (t0, z0), (t1, z1) = knots[0], knots[1]
    assert c.lift("R0", t0) == z0
    assert c.lift("R0", (t0 + t1) / 2) == (z0 + z1) / 2
    tl, zl = knots[-1]
    assert c.lift("R0", F(0)) == zl + (1 - tl) / (t0 + 1 - tl) * (z0 - zl)   # wraps through 1
    assert c.lift("R0", t0 + 1) == z0
    # centerlines sit on exact ring centers
    x, y, z = c.centerline_point("R1", F(0))
    assert abs(x - 1.5) < 1e-15 and abs(y - math.sqrt(3) / 2) < 1e-15 and z == float(c.lift("R1", F(0)))
    c5 = _candidate(m, prime=5, omega=3, k=4)
    x, y, _ = c5.centerline_point("R1", F(1, 4))
    assert abs(x) < 1e-15 and abs(y - 2) < 1e-15
    x, y, _ = c5.centerline_point("R2", F(1, 2))
    assert abs(x + 2) < 1e-15 and abs(y) < 1e-15
    # Moebius seam: one turn reverses breadth, two turns return
    one, two = c.seam_residuals()
    assert one < 3e-15 and two < 3e-15
    one5, two5 = c5.seam_residuals()
    assert one5 < 3e-15 and two5 < 3e-15
    # breadth bound and typed semantics
    try:
        c.surface_point("C", F(0), F(1, 50))
    except m.PhaseLiftError:
        pass
    else:
        raise AssertionError("breadth beyond half width admitted")
    assert m.EventSemantic.PROJECTED_COINCIDENCE != m.EventSemantic.STRICT_BRAID_ORDER
    s = c.summary()
    assert s["physical_centerline_contacts_claimed"] == 0 and s["physical_boundary_contacts_claimed"] == 0


def _p7_centers_everywhere(mod):
    real = mod.ring_centers
    mod.ring_centers = lambda q: real(6)


def _untwisted(mod):
    def surface(self, carrier, turn, breadth):
        x, y, z = self.centerline_point(carrier, turn)
        theta = math.tau * float(turn)
        frame = math.tau * float(self.phase_law.unwrapped(carrier, turn))
        radial = float(breadth) * math.cos(frame)
        return x + radial * math.cos(theta), y + radial * math.sin(theta), z + float(breadth) * math.sin(frame)
    mod.PrimePhaseLiftCandidate.surface_point = surface


def _full_twist(mod):
    def surface(self, carrier, turn, breadth):
        x, y, z = self.centerline_point(carrier, turn)
        theta = math.tau * float(turn)
        frame = math.tau * float(turn + self.phase_law.unwrapped(carrier, turn))
        radial = float(breadth) * math.cos(frame)
        return x + radial * math.cos(theta), y + radial * math.sin(theta), z + float(breadth) * math.sin(frame)
    mod.PrimePhaseLiftCandidate.surface_point = surface


def _step_lift(mod):
    def lift(self, carrier, turn):
        knots, target = self._knots(carrier), turn % 1
        below = [z for t, z in knots if t <= target]
        return below[-1] if below else knots[-1][1]
    mod.PrimePhaseLiftCandidate.lift = lift


def _winding_on_outer(mod):
    mod.PhaseLaw.unwrapped = lambda self, carrier, turn: self.center_winding * turn


def _clearance_without_width(mod):
    mod.PrimePhaseLiftCandidate.event_ribbon_clearance = property(lambda self: self.minimum_height_gap - mod.HALF_WIDTH)


def _linear_gap(mod):
    def gap(values):
        o = sorted(values)
        return F(0) if len(set(o)) != len(o) else min(b - a for a, b in zip(o, o[1:]))
    mod._min_gap = gap


SUBSTITUTIONS = {
    "P7 centers used for P5": _p7_centers_everywhere,
    "untwisted band (no t/2)": _untwisted,
    "full twist (t, not t/2)": _full_twist,
    "step lift instead of piecewise-linear": _step_lift,
    "center winding applied to outer carriers": _winding_on_outer,
    "clearance ignores one half-width": _clearance_without_width,
    "phase gap without cyclic wrap": _linear_gap,
}
