"""Spec check for src/ucns/native_wave_candidate.py.

Declared function, from Erin's specs:
- docs/modular-orbit-wave-trace.md (archive/docs, erin.eps.hovel) names the
  next step: the exact lift of the visible-circle trace into the native Möbius
  carrier. One visible turn must reverse the local frame and two must restore
  complete state. Continuum degree d must stay distinct from d mod m.
- CANON.md: (t, e) ~ (t + n, (-1)^n e).
The module (written by Codex, so suspect) represents a native wave mode k as
the character exp(i*pi*k*u) of the complete two-turn coordinate
u = q + b in [0, 2), with phase k*u/2 mod 1. Even k = 2n is the pullback of
visible harmonic n. Odd k is deck-odd and cannot descend. The native covering
is F_d(u) = d*u mod 2.

Expected values are hand-worked literals plus an independent cmath evaluation
of exp(i*pi*k*u).
"""
from fractions import Fraction as F
import cmath
import math

MODULE = "native_wave_candidate"
SPEC = ("docs/modular-orbit-wave-trace.md 'next load-bearing step' (erin.eps.hovel) + CANON.md native "
        "quotient; module CONTRACTS (Codex, suspect)")


def _fails(m, make, why):
    try:
        make()
    except (m.NativeWaveError, TypeError, ValueError):
        return
    raise AssertionError(why)


def _char_phase(k, u):
    return (cmath.phase(cmath.exp(1j * math.pi * k * float(u))) / math.tau) % 1


def _close(a, b):
    a, b = float(a), float(b)
    return min(abs(a - b), 1 - abs(a - b)) < 1e-9


def check(m):
    import ucns.direct_mobius as dm
    import ucns.gonal_boundary_trace as gbt
    P, R = dm.NativeMobiusFrame.POSITIVE, dm.NativeMobiusFrame.REVERSED
    S = dm.NativeMobiusState
    # hand literals
    assert m.NativeWaveMode(3).phase_at(S(F(1, 4), R)) == F(7, 8)      # u=5/4, 15/8
    assert m.NativeWaveMode(-1).phase_at(S(F(1, 3), P)) == F(5, 6)     # u=1/3, -1/6
    assert m.NativeWaveMode(0).phase_at(S(F(2, 5), R)) == 0
    assert m.NativeWaveMode(4).phase_at(S(F(3, 8), R)) == F(3, 4)      # 2*(11/8) = 11/4
    phases = sorted({F(n, d) for d in range(1, 12) for n in range(d)})
    deltas = (F(-7, 3), -1, F(-1, 2), 0, F(1, 2), 1, F(7, 3))
    for k in range(-5, 6):
        mode = m.NativeWaveMode(k)
        assert mode.visible_harmonic == (k // 2 if k % 2 == 0 else None)
        for q in phases:
            ps, rs = S(q, P), S(q, R)
            a, b = mode.phase_at(ps), mode.phase_at(rs)
            assert isinstance(a, F) and isinstance(b, F)
            assert _close(a, _char_phase(k, q)) and _close(b, _char_phase(k, q + 1)), "not exp(i pi k u)"
            if k % 2:
                assert (b - a) % 1 == F(1, 2), "odd mode does not separate the two lifts"
            else:
                assert a == b == (k // 2 * q) % 1, "even mode is not the visible harmonic"
            for s in (ps, rs):
                assert mode.phase_at(s.advance(1)) == (mode.phase_at(s) + F(k, 2)) % 1
                assert mode.phase_at(s.advance(2)) == mode.phase_at(s)
                for d in deltas:
                    assert mode.phase_at(s.advance(d)) == (mode.phase_at(s) + k * F(d) / 2) % 1
            for deg in range(1, 8):
                for s in (ps, rs):
                    image = m.native_covering_state(s, deg)
                    u = q + (1 if s.frame is R else 0)
                    v = (deg * u) % 2
                    assert (image.phase_turns, image.frame) == (v % 1, R if v >= 1 else P), "F_d is not d*u mod 2"
                    assert mode.phase_at(image) == mode.pullback(deg).phase_at(s), "pullback law broken"
    assert m.NativeWaveMode(2).pullback(3) == m.NativeWaveMode(6)
    assert m.NativeWaveMode(-3).pullback(5) == m.NativeWaveMode(-15)
    # mod-9 alias: degrees 2 and 11 share the visible action but not the native frame
    s = dm.native_mobius_state(F(1, 9))
    two, eleven = m.native_covering_state(s, 2), m.native_covering_state(s, 11)
    assert (two.phase_turns, two.frame) == (F(2, 9), P)
    assert (eleven.phase_turns, eleven.frame) == (F(2, 9), R)
    for r in range(9):
        a2 = m.native_covering_state(dm.native_mobius_state(F(r, 9)), 2).phase_turns
        a11 = m.native_covering_state(dm.native_mobius_state(F(r, 9)), 11).phase_turns
        assert a2 == a11 == F(2 * r % 9, 9)
    # lifting the restored visible trace: both frames, original phase, deck-even
    trace = gbt.build_circle_wave_mode_trace(9, 4)
    lift = m.lift_visible_wave_trace(trace)
    assert lift.mode == m.NativeWaveMode(8)
    samples = lift.samples
    assert len(samples) == 18
    for r in range(9):
        here = [(st, ph) for res, st, ph in samples if res == r]
        assert {st.frame for st, _ in here} == {P, R}, "lift selected one native frame"
        assert all(st.phase_turns == F(r, 9) for st, _ in here)
        assert all(ph == trace.phase_at(r) for _, ph in here), "lift changed the visible phase"
    assert [ph for res, st, ph in samples if st.frame is P] == [F(x, 9) for x in (0, 4, 8, 3, 7, 2, 6, 1, 5)]
    d = lift.as_dict()
    assert d["mode"] == 8 and d["visible_harmonic"] == 4 and d["odd_sector_selected"] is False
    # fail closed
    _fails(m, lambda: m.NativeWaveMode(True), "bool mode accepted")
    _fails(m, lambda: m.NativeWaveMode(1.0), "float mode accepted")
    _fails(m, lambda: m.native_covering_state(s, 0), "degree 0 accepted")
    _fails(m, lambda: m.native_covering_state(s, -2), "negative degree accepted")
    _fails(m, lambda: m.native_covering_state(s, True), "bool degree accepted")
    _fails(m, lambda: m.NativeWaveMode(1).phase_at((F(1, 3), P)), "tuple accepted as a native state")
    _fails(m, lambda: m.NativeWaveMode(1).pullback(0), "pullback degree 0 accepted")
    _fails(m, lambda: m.lift_visible_wave_trace("trace"), "non-trace source accepted")


def _frame_ignored(m):
    m._complete_coordinate = lambda state: state.phase_turns


def _no_halving(m):
    m.NativeWaveMode.phase_at = lambda self, state: (self.k * m._complete_coordinate(state)) % 1


def _covering_mod_one(m):
    m.native_covering_state = lambda state, degree: m.native_mobius_state((degree * state.phase_turns) % 1)


def _lift_one_frame(m):
    m.native_visible_fiber = lambda phase: (m.NativeMobiusState(phase, m.NativeMobiusFrame.POSITIVE),)


def _odd_descends(m):
    m.NativeWaveMode.visible_harmonic = property(lambda self: self.k // 2)


def _additive_pullback(m):
    m.NativeWaveMode.pullback = lambda self, degree: m.NativeWaveMode(self.k + degree)


def _lift_mode_harmonic(m):
    m.NativeWaveTraceCandidate.mode = property(lambda self: m.NativeWaveMode(self.source.harmonic))


def _float_phase(m):
    m.NativeWaveMode.phase_at = lambda self, state: float(self.k * m._complete_coordinate(state) / 2) % 1


SUBSTITUTIONS = {
    "frame ignored (u = visible phase only)": _frame_ignored,
    "phase k*u mod 1 (no two-turn halving)": _no_halving,
    "covering on the visible circle only (d*q mod 1)": _covering_mod_one,
    "lift keeps one default frame": _lift_one_frame,
    "odd modes descend to a visible harmonic": _odd_descends,
    "pullback k + d instead of k*d": _additive_pullback,
    "lift mode = visible harmonic instead of 2n": _lift_mode_harmonic,
    "float phases": _float_phase,
}
