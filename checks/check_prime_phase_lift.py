"""Spec check for src/ucns/prime_phase_lift.py.

Declared function: docs/UCNS_P7_PHASE_LIFT.md (778bdaa, Erin Spencer
<erin.eps.hovel@gmail.com>; at d4bf032^):
- search Phi_C = omega*t, Phi_Ri = i*k/p; admissible iff every node has
  distinct phases; rank by min cyclic gap, then min |omega|, positive omega,
  smallest k. P7: omega 3, k 3, gap 1/7, 174 candidates / 144 admissible.
  P5: omega 3, k 4, gap 1/5, 84 / 72.
- lift: carrier residue times inverse node generator in F_p, centered, times
  lane spacing 1/10; min event separation 1/10; clearance 2/25; P7 origin
  lanes {+-1, +-2, +-3}/10; origin void 9/100.
- seam residuals below 3e-15.
- linking readouts derived after the lift. P7: +1 x12, 0 x6, 3 tangent
  unresolved; nonzero graph 12 edges, 1 component, cycle rank 6.
  P5: +1 x2, 0 x6, 2 tangent; 2 edges, 3 components, rank 0.
Ledgers come from the rebuilt prime_phase_lift_data construction.
"""
from fractions import Fraction as F

MODULE = "prime_phase_lift"
SPEC = "docs/UCNS_P7_PHASE_LIFT.md (778bdaa, erin.eps.hovel)"


def check(m):
    law7, law5 = m.select_phase_law(7), m.select_phase_law(5)
    assert (law7.center_winding, law7.outer_step, law7.minimum_gap, law7.candidates, law7.admissible) == (3, F(3, 7), F(1, 7), 174, 144)
    assert (law5.center_winding, law5.outer_step, law5.minimum_gap, law5.candidates, law5.admissible) == (3, F(4, 5), F(1, 5), 84, 72)
    c7, c5 = m.build_prime_seven_phase_lift(), m.build_prime_five_phase_lift()
    for c in (c7, c5):
        assert c.minimum_height_gap == F(1, 10) and c.event_ribbon_clearance == F(2, 25)
        assert c.origin_void_lower_bound == F(9, 100)
        for node in c.hypernodes:                       # distinct phases and lanes at every node
            assert node.minimum_phase_gap > 0 and node.minimum_height_gap > 0
        one, two = c.seam_residuals()
        assert one < 3e-15 and two < 3e-15
    # P7 origin: generator 1, residues 3**i mod 7 = 1,3,2,6,4,5 centered -> lanes
    lanes = {o.carrier: o.height for o in c7.origin.occurrences}
    assert lanes == {"R0": F(1, 10), "R1": F(3, 10), "R2": F(2, 10), "R3": F(-1, 10), "R4": F(-3, 10), "R5": F(-2, 10)}
    # an inner-ring node with generator 3: residue r * 3**-1 = r * 5 mod 7, centered
    n10 = next(n for n in c7.hypernodes if n.node_id == "P7_N10")
    expect = {"C": 0, "R0": 5 * 1 % 7, "R1": 5 * 3 % 7, "R2": 5 * 2 % 7}
    for o in n10.occurrences:
        r = expect[o.carrier]
        assert o.residue == r and o.height == F(r if r <= 3 else r - 7, 10)
    assert c7.link_summary == {"regular_linking_number_counts": {"0": 6, "1": 12}, "nonzero_link_pairs": 12,
                               "tangent_pairs_unresolved": 3,
                               "nonzero_link_graph": {"edges": 12, "components": 1, "cycle_rank": 6}}
    assert c5.link_summary == {"regular_linking_number_counts": {"0": 6, "1": 2}, "nonzero_link_pairs": 2,
                               "tangent_pairs_unresolved": 2,
                               "nonzero_link_graph": {"edges": 2, "components": 3, "cycle_rank": 0}}
    # links are read from the lift: mirror every lane and every nonzero link flips sign
    saved = m.LANE_SPACING
    try:
        m.LANE_SPACING = -saved
        mirrored = m.build_prime_seven_phase_lift().link_summary
        assert mirrored["regular_linking_number_counts"] == {"-1": 12, "0": 6}
    finally:
        m.LANE_SPACING = saved
    cert = m.phase_lift_family_certificate()
    assert "no proof of the Riemann hypothesis" in cert["nonclaims"] and cert["research_order"] == [7, 5]


def _fixed_law(mod):
    mod.select_phase_law = lambda prime: mod.PhaseLaw(prime, 3, F(3, prime), F(1, prime), 0, 0)


def _no_inverse(mod):
    real_pow = pow
    mod.pow = lambda base, exp, modulus: base % modulus if exp == -1 else real_pow(base, exp, modulus)


def _uncentered(mod):
    mod._centered = lambda residue, prime: residue


def _links_ignore_height(mod):
    def pairs(primitive, nodes):
        out = []
        for left, right, _ in primitive.pair_distance_squared:
            common = sorted((n for n in nodes if {left, right} <= {o.carrier for o in n.occurrences}), key=lambda n: n.node_id)
            signs = [mod._orientation(n.occurrence(left).turn, n.occurrence(right).turn) for n in common]
            regular = len(common) == 2 and all(signs)
            out.append(mod.PairLinkReadout(left, right, tuple(n.node_id for n in common), sum(signs) // 2 if regular else None))
        return tuple(out)
    mod._pairs = pairs


def _rank_by_winding_first(mod):
    real_max = max
    mod.max = lambda items: real_max(items, key=lambda t: (t[1], t[0], t[2], t[3]))


SUBSTITUTIONS = {
    "fixed phase law (no search)": _fixed_law,
    "generator not inverted in F_p": _no_inverse,
    "residues not centered": _uncentered,
    "linking ignores lift heights": _links_ignore_height,
    "ranking ignores the phase-gap priority": _rank_by_winding_first,
}
