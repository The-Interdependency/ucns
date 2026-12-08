"""Spec check for src/ucns/mobius_vesica.py (optional Möbius construction).

Checked only against its own declared Möbius function (Erin's 2026-12-08 ruling).

Declared function: the module's MSDMD CONTRACTS, plus
docs/MOBIUS_VESICA_CERTIFICATE.md sections 1-3. That doc was deleted from main
in d4bf032 and is read here from d4bf032^. Both are by Erin Spencer
<erin.eps.hovel@gmail.com>, commits d093e58/1a0ac38. The construction:
- two equal unit circles with centers one radius apart;
- strips X_i(t,u) = C_i(t) + u(cos a_i r_i + sin a_i z), with a_L = pi t and
  a_R = -pi s + pi/2 (opposite chirality, quarter-turn phase), w = 1/100;
- X(t+1,u) = X(t,-u) and X(t+2,u) = X(t,u);
- exactly two centerline contacts (0, +-sqrt3/2, 0) at turns (1/6,1/3) and
  (5/6,2/3);
- origin clearance lower bound r - d/2 - w = 49/100;
- boundary contacts reduce to P_w(x) = 4w x^3 + 4x^2 - 2w x - 3.
The four-contact COUNT is certified by mobius_certificates and is not claimed here.

Note: the module's MODULE_BUILD says ``requires: ucns_mobius_seed_of_life_candidate``,
but the module imports nothing. That requirement is an open question for Erin.
"""
from fractions import Fraction as F
import math

MODULE = "mobius_vesica"
SPEC = "MOBIUS_VESICA_CERTIFICATE.md (d4bf032^) + module CONTRACTS (erin.eps.hovel@gmail.com)"
SQ3 = math.sqrt(3.0)


def _d(p, q):
    return math.dist((p.x, p.y, p.z), (q.x, q.y, q.z))


def check(m):
    v = m.build_mobius_vesica()
    L, R = v.left, v.right
    # centerline circles: unit radius, centers at -1/2 and +1/2 (exact)
    assert (L.center_x, R.center_x, L.radius, R.radius) == (F(-1, 2), F(1, 2), F(1), F(1))
    assert L.chirality.value == 1 and R.chirality.value == -1
    assert (L.phase_turns, R.phase_turns, L.half_width) == (F(0), F(1, 4), F(1, 100))
    # exactly the two hand-derived centerline contacts
    contacts = v.centerline_contacts
    assert [(c.left_turn, c.right_turn, c.y_sqrt3_coefficient) for c in contacts] == [
        (F(1, 6), F(1, 3), F(1, 2)), (F(5, 6), F(2, 3), F(-1, 2))]
    for c, y in zip(contacts, (SQ3 / 2, -SQ3 / 2)):
        for band, turn in ((L, c.left_turn), (R, c.right_turn)):
            p = band.centerline_point(turn)
            assert abs(p.x) < 1e-12 and abs(p.y - y) < 1e-12 and p.z == 0.0
    # off-contact turns are not contacts (the circles really separate)
    assert _d(L.centerline_point(F(0)), R.centerline_point(F(1, 2))) > 0.5
    # Möbius seam: one turn reverses breadth, two restore; not a cylinder
    w = 0.01
    for band in (L, R):
        for k in range(24):
            t = k / 24 + 0.013
            for u in (-w, -w / 3, w / 2, w):
                assert _d(band.surface_point(t + 1, u), band.surface_point(t, -u)) < 1e-12
                assert _d(band.surface_point(t + 2, u), band.surface_point(t, u)) < 1e-12
            assert _d(band.surface_point(t + 1, w), band.surface_point(t, w)) > 1e-3, "orientable band"
            # the one boundary curve passes to the opposite edge after one turn
            assert _d(band.boundary_point(t + 1), band.surface_point(t, -w)) < 1e-12
    # origin clearance: exact bound, and sampled surface respects it
    assert v.parameters.null_clearance_lower_bound == F(49, 100)
    worst = min(math.dist((0, 0, 0), (p.x, p.y, p.z))
                for band in (L, R) for k in range(720) for u in (-w, 0.0, w)
                for p in (band.surface_point(k / 360, u),))
    assert worst >= 0.49
    # boundary-contact polynomial: literal coefficients, and its roots in
    # (-1,1) give real boundary contacts on s = 1/2 - t (mod 2)
    assert v.boundary_contact_polynomial() == (F(-3), F(-1, 50), F(4), F(1, 25))
    import numpy as np
    roots = [r.real for r in np.roots([0.04, 4, -0.02, -3]) if abs(r.imag) < 1e-12 and -1 < r.real < 1]
    assert len(roots) == 2
    hits = 0
    for x in roots:
        for t in (math.acos(x) / math.pi, 2 - math.acos(x) / math.pi):
            s = (0.5 - t) % 2
            hits += v.boundary_contact_residual(t, s) < 1e-9
    assert hits == 4, f"expected four boundary contacts on the viable branch, got {hits}"
    # declared boundary of the family
    for bad in (dict(right_chirality=m.TwistChirality.POSITIVE), dict(center_distance=F(2)),
                dict(half_width=0.01)):
        try:
            m.MobiusVesicaParameters(**bad)
        except m.MobiusVesicaError:
            pass
        else:
            raise AssertionError(f"inadmissible parameters accepted: {bad}")


def _untwisted(m):
    def surface_point(self, turn, breadth):
        t, u = float(turn), float(breadth)
        theta = math.tau * t
        twist = math.tau * float(self.phase_turns)  # no twist: a cylinder
        core = self.centerline_point(t)
        return m.Point3(core.x + u * math.cos(twist) * math.cos(theta),
                        core.y + u * math.cos(twist) * math.sin(theta), u * math.sin(twist))
    m.MobiusBandEmbedding.surface_point = surface_point


def _full_twist(m):
    def surface_point(self, turn, breadth):
        t, u = float(turn), float(breadth)
        theta = math.tau * t
        twist = self.chirality.value * math.tau * t + math.tau * float(self.phase_turns)
        core = self.centerline_point(t)
        return m.Point3(core.x + u * math.cos(twist) * math.cos(theta),
                        core.y + u * math.cos(twist) * math.sin(theta), u * math.sin(twist))
    m.MobiusBandEmbedding.surface_point = surface_point


def _projected_contacts(m):
    def centerline_contacts(self):
        return (m.CenterlineContact("TOP", F(0), F(1, 2), F(1, 2)),
                m.CenterlineContact("BOTTOM", F(1, 2), F(0), F(-1, 2)))
    m.MobiusVesica.centerline_contacts = property(centerline_contacts)


def _clearance_without_width(m):
    m.MobiusVesicaParameters.null_clearance_lower_bound = property(
        lambda self: self.radius - self.center_distance / 2)


def _same_chirality_allowed(m):
    original = m.MobiusVesicaParameters.__post_init__

    def post(self):
        if self.left_chirality is self.right_chirality:
            return
        original(self)
    m.MobiusVesicaParameters.__post_init__ = post


SUBSTITUTIONS = {
    "untwisted ribbon (cylinder)": _untwisted,
    "full twist (orientable annulus)": _full_twist,
    "contacts at the wrong turns (label instead of geometry)": _projected_contacts,
    "origin clearance ignoring the band width": _clearance_without_width,
    "same-chirality dyad admitted": _same_chirality_allowed,
}
