"""Spec check for src/ucns/mobius_certificates.py (optional Möbius construction).

Checked only against its own declared function (Erin's 2026-12-08 ruling). The
certificate observes and verifies the vesica; per the invariant it may verify
but must not stand in for the geometry.

Declared function: the module's MSDMD CONTRACTS, plus
docs/MOBIUS_VESICA_CERTIFICATE.md (deleted from main in d4bf032, read from
d4bf032^). Both by Erin Spencer <erin.eps.hovel@gmail.com>, commit 510706e.
Exact rational Sturm arithmetic proves P_w has exactly two roots in (-1,1). Each
root gives two physical boundary contacts, four in total. The witnesses come
from the vesica's own boundary curves, and the certificate keeps physical,
centerline and projected contacts as separate fields.

Independent observation: a dense scan of the two boundary curves, refined
locally, finds exactly four zero-distance contacts and no others. The
certifier's root counting is tested on polynomials with known roots,
including a near-double root that sampling would miss.
"""
from fractions import Fraction as F
import math

MODULE = "mobius_certificates"
SPEC = "MOBIUS_VESICA_CERTIFICATE.md (d4bf032^) + module CONTRACTS (erin.eps.hovel@gmail.com)"


def _boundary_contacts(v, n=600):
    import numpy as np
    L = np.array([[p.x, p.y, p.z] for p in (v.left.boundary_point(2 * i / n) for i in range(n))])
    R = np.array([[p.x, p.y, p.z] for p in (v.right.boundary_point(2 * i / n) for i in range(n))])
    D = np.linalg.norm(L[:, None, :] - R[None, :, :], axis=2)
    found = []
    for i, j in zip(*np.nonzero(D < 0.02)):
        if D[i, j] <= D[[(i - 1) % n, i, (i + 1) % n]][:, [(j - 1) % n, j, (j + 1) % n]].min():
            t, s, h = 2 * i / n, 2 * j / n, 2 / n
            for _ in range(14):  # local zoom refinement
                best = min(((t + a * h / 10, s + b * h / 10) for a in range(-10, 11) for b in range(-10, 11)),
                           key=lambda ts: v.boundary_contact_residual(*ts))
                t, s, h = best[0], best[1], h / 5
            found.append((t % 2, s % 2, v.boundary_contact_residual(t, s)))
    return found


def check(m):
    import ucns.mobius_vesica as mv  # restored dependency
    # Sturm counting on known polynomials, ascending coefficients
    cases = [
        ((F(1, 3), F(-1, 2), F(-11, 6), F(1)), 2),   # (x-1/3)(x+1/2)(x-2) -> roots 1/3, -1/2 in (-1,1)
        ((F(1), F(0), F(1)), 0),                     # x^2 + 1
        ((F(-1, 1000000), F(0), F(1)), 2),           # x^2 - 1e-6: roots +-1/1000
        ((F(1, 4), F(-1), F(1)), 1),                 # (x-1/2)^2: one distinct root
    ]
    for poly, want in cases:
        got = m.count_real_roots(poly, F(-1), F(1))
        assert got == want, f"count_real_roots{poly} = {got}, expected {want}"
    seq = m.sturm_sequence((F(-3), F(-1, 50), F(4), F(1, 25)))
    assert all(type(c) is F for p in seq for c in p), "Sturm chain is not exact"
    intervals = m.isolate_real_roots((F(1, 3), F(-1, 2), F(-11, 6), F(1)), F(-1), F(1))
    assert len(intervals) == 2
    for iv in intervals:
        assert any(iv.lower < r < iv.upper for r in (F(1, 3), F(-1, 2)))
    # the default certificate
    cert = m.certify_mobius_vesica()
    assert cert.sturm.root_count == 2 and cert.centerline_contact_count == 2
    assert cert.boundary_physical_contact_count == 4
    assert max(w.residual for w in cert.witnesses) < 1e-9
    # independent observation of the boundary curves: exactly four contacts
    v = mv.build_mobius_vesica()
    minima = _boundary_contacts(v)
    observed = [x for x in minima if x[2] < 1e-9]
    assert len(observed) == 4, f"observed contacts: {observed}"
    assert all(r > 1e-3 for _, _, r in minima if r >= 1e-9), "an unresolved near-contact exists"

    for t, s, _ in observed:
        assert any(abs((t - w.left_turn + 1) % 2 - 1) < 1e-4 and abs((s - w.right_turn + 1) % 2 - 1) < 1e-4
                   for w in cert.witnesses), "certificate witness disagrees with observed geometry"
    # witnesses are tied to geometry: a displaced right band must not certify
    displaced = mv.MobiusVesica(
        parameters=v.parameters, left=v.left,
        right=mv.MobiusBandEmbedding(slot=mv.VesicaBand.RIGHT, center_x=F(1, 2), radius=F(1),
                                     half_width=F(1, 100), chirality=mv.TwistChirality.NEGATIVE,
                                     phase_turns=F(1, 4)))
    original = mv.MobiusBandEmbedding.boundary_point
    try:
        mv.MobiusBandEmbedding.boundary_point = (
            lambda self, t: original(self, t) if self.slot is mv.VesicaBand.LEFT
            else mv.Point3(original(self, t).x, original(self, t).y, original(self, t).z + 0.05))
        try:
            m.certify_mobius_vesica(displaced)
        except m.CertificateError:
            pass
        else:
            raise AssertionError("certificate issued for boundaries that do not meet")
    finally:
        mv.MobiusBandEmbedding.boundary_point = original
    payload = cert.payload
    assert isinstance(payload, dict)


def _sampled_root_count(m):
    def count_real_roots(poly, lower, upper):
        xs = [float(lower) + (float(upper) - float(lower)) * k / 200 for k in range(1, 200)]
        vals = [sum(float(c) * x ** i for i, c in enumerate(poly)) for x in xs]
        return sum(1 for a, b in zip(vals, vals[1:]) if a * b < 0)
    m.count_real_roots = count_real_roots


def _labelled_count(m):
    m.count_real_roots = lambda poly, lower, upper: 2


def _float_sturm(m):
    original = m.sturm_sequence
    m.sturm_sequence = lambda poly: tuple(tuple(float(c) for c in p) for p in original(poly))


def _witness_without_geometry(m):
    original = m._build_witnesses

    def build(vesica, intervals):
        from dataclasses import replace
        return tuple(replace(w, residual=0.0) for w in original(vesica, intervals))
    m._build_witnesses = build


SUBSTITUTIONS = {
    "root count by float sampling": _sampled_root_count,
    "root count asserted as a label (always 2)": _labelled_count,
    "Sturm chain in floating point": _float_sturm,
    "witness residuals not taken from the geometry": _witness_without_geometry,
}
