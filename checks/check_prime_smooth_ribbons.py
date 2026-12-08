"""Spec check for src/ucns/prime_smooth_ribbons.py (import switched to ring_centers).

Declared function: docs/UCNS_P7_SMOOTH_RIBBON_CERTIFICATE.md (c8b00fd, Erin
Spencer <erin.eps.hovel@gmail.com>; at d4bf032^):
- flat step S(s) = e^(-1/s)/(e^(-1/s)+e^(-1/(1-s))), 0 <= S' <= 2; every event
  height reproduced exactly, no overshoot; speed majorant sqrt((2pi)^2+Mz^2);
- Lipschitz box cover of every pair torus, guard 1e-12, target 9/100:
  P7 21 pairs, 6173 boxes, depth 20, min leaf 0.09000514999975501;
  P5 10 pairs, 4340 boxes, depth 20, min leaf 0.09000862353779256;
- ribbons separated by > 7/100; tangent pairs P7 (R0,R3),(R1,R4),(R2,R5),
  P5 (R0,R2),(R1,R3), epsilon 1/100, distance 201/100, clearance 3/50, lk 0;
- linking matrices L7 (rank 6, nullity 1, det 0, +1 x12, 0 x9, 1 component,
  cycle rank 6) and L5 (rank 2, nullity 3, det 0, +1 x2, 0 x8, 3 comps, rank 0).
Centers come from prime_primitives.ring_centers (Erin, 2026-12-08).
"""
from fractions import Fraction as F
import math

MODULE = "prime_smooth_ribbons"
SPEC = "docs/UCNS_P7_SMOOTH_RIBBON_CERTIFICATE.md (c8b00fd, erin.eps.hovel) + Erin ruling 2026-12-08 (ring_centers)"
L7 = ((0, 1, 1, 1, 1, 1, 1), (1, 0, 0, 0, 0, 0, 0), (1, 0, 0, 1, 1, 0, 0), (1, 0, 1, 0, 1, 1, 0),
      (1, 0, 1, 1, 0, 1, 1), (1, 0, 0, 1, 1, 0, 0), (1, 0, 0, 0, 1, 0, 0))
L5 = ((0, 0, 0, 0, 0), (0, 0, 0, 0, 0), (0, 0, 0, 1, 0), (0, 0, 1, 0, 1), (0, 0, 0, 1, 0))


def check(m):
    # flat step, by hand: S(1/4) = e^-4 / (e^-4 + e^-4/3), S(1/2) = 1/2
    assert abs(m.flat_step(0.25) - math.exp(-4) / (math.exp(-4) + math.exp(-4 / 3))) < 1e-15
    assert m.flat_step(0.5) == 0.5 and m.flat_step(0.0) == 0.0 and m.flat_step(1.0) == 1.0
    for k in range(1, 200):
        s = k / 200
        d = m.flat_step_derivative(s)
        num = (m.flat_step(s + 1e-7) - m.flat_step(s - 1e-7)) / 2e-7
        assert 0 <= d <= 2 and abs(d - num) < 1e-6
    rib7, rib5 = m.build_smooth_prime_seven(), m.build_smooth_prime_five()
    for rib in (rib7, rib5):
        assert rib.maximum_event_height_residual == 0.0
        for field in rib.fields:
            lo, hi = float(field.minimum_value), float(field.maximum_value)
            assert all(lo - 1e-15 <= field.evaluate(F(k, 997)) <= hi + 1e-15 for k in range(997))   # no overshoot (binary64 ulp)
            mz = max(2 * abs(b - a) / (t2 - t1) for (t1, a), (t2, b) in
                     zip(field.knots, field.knots[1:] + ((field.knots[0][0] + 1, field.knots[0][1]),)))
            assert field.maximum_derivative_bound == mz
            assert rib.speed_upper_bound(field.carrier) >= math.hypot(2 * math.pi, float(mz))
        one, two = rib.seam_residuals()
        assert one < 3e-15 and two < 3e-15
    # exact centers: P7 R1 at (1/2, sqrt3/2), P5 R1 at (0, 1)
    c7, c5 = rib7.centers(), rib5.centers()
    assert abs(c7["R1"][0] - 0.5) < 1e-15 and abs(c7["R1"][1] - math.sqrt(3) / 2) < 1e-15
    assert c5["R1"] == (0.0, 1.0) and c5["R3"] == (0.0, -1.0)
    # independent sampled sanity: no sampled pair of P7 centerlines comes within 9/100
    pts = {c: [rib7.centerline_point(c, F(k, 240)) for k in range(240)] for c in rib7.carriers}
    near = min(math.dist(p, q) for a in pts for b in pts if a < b for p in pts[a] for q in pts[b])
    assert near > 0.09
    for cert, pairs, boxes, leaf, tangents, matrix, stats in (
        (m.certify_smooth_prime_seven(), 21, 6173, 0.09000514999975501, ("R0::R3", "R1::R4", "R2::R5"), L7,
         (6, 1, 0, {"0": 9, "1": 12}, 1, 6)),
        (m.certify_smooth_prime_five(), 10, 4340, 0.09000862353779256, ("R0::R2", "R1::R3"), L5,
         (2, 3, 0, {"0": 8, "1": 2}, 3, 0))):
        assert len(cert.pair_certificates) == pairs and cert.total_boxes_evaluated == boxes
        assert cert.maximum_subdivision_depth == 20 and cert.minimum_leaf_lower_bound == leaf
        assert m.RIBBON_SEPARATION_LOWER_BOUND == F(7, 100)
        assert tuple(t.pair_id for t in cert.tangent_regularizations) == tangents
        for t in cert.tangent_regularizations:
            assert t.post_translation_projected_center_distance == F(201, 100)
            assert t.minimum_ribbon_clearance_during_isotopy == F(3, 50) and t.linking_number == 0
            assert abs(math.hypot(*t.translation_unit_vector) - 1) < 1e-12
        lm = cert.linking_matrix
        assert lm.matrix == matrix
        assert (lm.rank, lm.nullity, lm.determinant, dict(lm.value_counts),
                lm.nonzero_component_count, lm.nonzero_cycle_rank) == stats
    # the certificate reads geometry: lanes pulled to 1/20 apart cannot be certified at 9/100
    import ucns.prime_phase_lift as pl
    saved = pl.LANE_SPACING
    try:
        pl.LANE_SPACING = F(1, 20)
        squeezed = m._build_smooth(pl.build_prime_five_phase_lift())
        try:
            m._certify_pair_separation(squeezed, "C", "R0")
        except m.SmoothRibbonError:
            pass
        else:
            raise AssertionError("squeezed ribbons certified at 9/100")
    finally:
        pl.LANE_SPACING = saved


def _linear_lift(mod):
    mod.flat_step = lambda x: min(1.0, max(0.0, float(x)))
    mod.flat_step_derivative = lambda x: 1.0 if 0 < float(x) < 1 else 0.0


def _speed_without_lift(mod):
    mod.SmoothPrimeRibbon.speed_upper_bound = lambda self, carrier: 2 * math.pi


def _no_guard(mod):
    mod.ROUND_OFF_BUFFER = 0.0


def _p7_centers_everywhere(mod):
    real = mod.ring_centers
    mod.ring_centers = lambda q: real(6)


def _wide_isotopy(mod):
    mod.TANGENT_REGULARIZATION_EPSILON = F(1, 10)


def _sample_only_boxes(mod):
    mod.SmoothPrimeRibbon.speed_upper_bound = lambda self, carrier: 0.0


SUBSTITUTIONS = {
    "piecewise-linear lift kept (no flat step)": _linear_lift,
    "speed majorant without the lift term": _speed_without_lift,
    "binary64 guard dropped": _no_guard,
    "P7 centers used for P5": _p7_centers_everywhere,
    "isotopy epsilon beyond the clearance": _wide_isotopy,
    "boxes accepted on the center sample alone": _sample_only_boxes,
}
