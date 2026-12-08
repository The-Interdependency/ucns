"""Spec check for src/ucns/gonal_boundary_trace.py.

Declared function: docs/modular-orbit-wave-trace.md (archive/docs; Erin
Spencer <erin.eps.hovel@gmail.com>, d9420d1/60e1808/ef98748) plus the module's
CONTRACTS.
- Gonal sample r sits at r/m turns, and harmonic n gives the exact phase
  (n*r mod m)/m.
- The pullback along r -> d*r mod m equals the trace of harmonic d*n, with
  time scaled t -> d*t. The continuum degree d must be explicit, because d and
  d+m give the same finite action but different harmonic and time scaling.

The phases are compared with the continuum mode exp(i n theta) sampled at
theta_r = 2 pi r/m, computed independently with cmath.
"""
from fractions import Fraction as F
import cmath
import math

MODULE = "gonal_boundary_trace"
SPEC = "docs/modular-orbit-wave-trace.md (erin.eps.hovel@gmail.com) + CONTRACTS"


def _fails(m, make, why):
    try:
        make()
    except m.GonalBoundaryTraceError:
        return
    raise AssertionError(why)


def _mode_phase(n, theta):
    return (cmath.phase(cmath.exp(1j * n * theta)) / math.tau) % 1


def check(m):
    import ucns.modular_orbit as mo
    t = m.build_circle_wave_mode_trace(9, 4)
    assert [s.boundary_turn for s in t.samples] == [F(r, 9) for r in range(9)]
    assert [s.phase_turn for s in t.samples] == [F(x, 9) for x in (0, 4, 8, 3, 7, 2, 6, 1, 5)]
    for mod, n in ((9, 4), (12, 5), (157, 3), (7, -2)):
        tr = m.build_circle_wave_mode_trace(mod, n)
        for s in tr.samples:
            got, want = float(s.phase_turn), _mode_phase(n, math.tau * s.residue / mod)
            assert min(abs(got - want), 1 - abs(got - want)) < 1e-9, "phase is not the sampled continuum mode"
    # the pullback is the trace of harmonic d*n, and d stays explicit
    geo = mo.build_modular_orbit_geometry(9, 2, range(1, 9))
    src = m.build_circle_wave_mode_trace(9, 1, range(1, 9))
    c2 = m.pullback_circle_wave_trace(src, geo, 2)
    c11 = m.pullback_circle_wave_trace(src, geo, 11)
    assert c2.action == c11.action == geo.action
    assert (c2.target.harmonic, c2.time_scale, c11.target.harmonic, c11.time_scale) == (2, 2, 11, 11)
    assert c2.finite_multiplier == c11.finite_multiplier == 2
    for c in (c2, c11):
        for r, target in c.action:
            assert src.phase_at(target) == c.target.phase_at(r)   # Gamma_n(d r) = Gamma_dn(r)
            theta = math.tau * r / 9   # continuum: u_n(d theta) = u_dn(theta)
            assert abs(cmath.exp(1j * c.covering_degree * theta) - cmath.exp(1j * c.target.harmonic * theta)) < 1e-9
    _fails(m, lambda: m.pullback_circle_wave_trace(src, geo, 3), "covering degree not congruent to a accepted")
    _fails(m, lambda: m.pullback_circle_wave_trace(src, geo, 0), "nonpositive degree accepted")
    _fails(m, lambda: m.CircleWaveCoveringTrace(src, c2.target, 2, 1, c2.action), "unmatched time scale accepted")
    bad = tuple(m.GonalBoundarySample(s.residue, s.boundary_turn, (s.phase_turn + F(1, 9)) % 1) for s in t.samples)
    _fails(m, lambda: m.CircleWaveModeTrace(9, 4, t.positions, bad), "wrong phase trace accepted")


def _additive_phase(m):
    m._phase_turn = lambda harmonic, residue, modulus: F((harmonic + residue) % modulus, modulus)


def _float_phase(m):
    m.GonalBoundarySample.__post_init__ = lambda self: None
    m.CircleWaveModeTrace.__post_init__ = lambda self: None
    m._phase_turn = lambda harmonic, residue, modulus: ((harmonic * residue) % modulus) / modulus


def _degree_collapsed(m):
    """Continuum degree silently replaced by the finite multiplier a = d mod m."""
    real = m.pullback_circle_wave_trace
    m.pullback_circle_wave_trace = lambda trace, geometry, d: real(trace, geometry, d % trace.modulus or trace.modulus)


def _time_unscaled(m):
    m.CircleWaveCoveringTrace.__post_init__ = lambda self: None
    real = m.pullback_circle_wave_trace

    def pull(trace, geometry, d):
        c = real(trace, geometry, d)
        object.__setattr__(c, "time_scale", 1)
        return c
    m.pullback_circle_wave_trace = pull


SUBSTITUTIONS = {
    "additive phase (n + r) instead of n*r": _additive_phase,
    "float phase turns": _float_phase,
    "continuum degree collapsed to a = d mod m": _degree_collapsed,
    "time not scaled with the covering": _time_unscaled,
}
