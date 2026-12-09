"""Spec check for src/ucns/direct_mobius.py (Recovery ledger U-8).

Möbius is an option UCNS provides (Erin's ruling, 2026-12-08). This file is
checked only against its own declared Möbius function.

Declared function (CANON.md:178-186 and the module's MSDMD CONTRACTS
native_mobius_one_turn_reverses_frame, native_mobius_two_turns_restore_complete_state,
native_mobius_motion_is_exactly_invertible; Erin Spencer
<erin.eps.hovel@gmail.com>, commit d4bf032): the framed root-loop quotient
(t, e) ~ (t + n, (-1)^n e) on exact rational turns. One visible turn keeps the
phase and reverses the local frame; two turns restore the complete state;
exact motion is invertible.

The frame must be carried by seam crossings of the actual motion
(floor of phase + displacement), not by a label on the displacement.

Not covered (declared hmmm in CANON.md:166-176): Structural Null's origin
attachment. The check only confirms the module keeps that origin fixed and
attaches nothing else to it.
"""
from fractions import Fraction as F

MODULE = "direct_mobius"
SPEC = "CANON.md:178-186 + module CONTRACTS (erin.eps.hovel@gmail.com)"


def check(m):
    P, R = m.NativeMobiusFrame.POSITIVE, m.NativeMobiusFrame.REVERSED
    S = m.NativeMobiusState

    def at(phase, frame=P):
        return S(F(phase), frame)

    # (start phase, start frame, displacement) -> (phase, frame); hand-derived
    table = [
        (F(1, 3), P, 1, F(1, 3), R),        # 360 deg: same phase, frame reversed
        (F(1, 3), P, 2, F(1, 3), P),        # 720 deg: complete return
        (F(1, 3), R, 1, F(1, 3), P),
        (F(1, 2), P, F(1, 2), F(0), R),     # half step that crosses the seam
        (F(1, 3), P, F(-1, 3), F(0), P),    # lands on the seam without crossing
        (F(1, 3), P, F(-1, 2), F(5, 6), R), # backward crossing
        (F(0), P, F(5, 2), F(1, 2), P),     # two crossings
        (F(0), P, F(7, 2), F(1, 2), R),     # three crossings
        (F(2, 3), P, F(2, 3), F(1, 3), R),  # fractional parts carry over the seam
        (F(1, 7), P, F(-15, 7), F(0), P),   # 1/7 - 15/7 = -2: two backward crossings
    ]
    for phase, frame, move, want_phase, want_frame in table:
        got = at(phase, frame).advance(move)
        assert type(got.phase_turns) is F, "phase is not exact"
        assert (got.phase_turns, got.frame) == (want_phase, want_frame), (
            f"{phase},{frame.name} +{move}: got {got.phase_turns},{got.frame.name}; "
            f"spec gives {want_phase},{want_frame.name}")

    s = at(F(1, 3))
    one, two = s.advance(1), s.advance(2)
    assert one.visible_key == s.visible_key and one.complete_key != s.complete_key
    assert two.complete_key == s.complete_key

    # exact invertibility, including motions that cross the seam
    for start in (F(0), F(1, 3), F(5, 6)):
        for frame in (P, R):
            for move in (F(1, 5), F(-7, 3), 3, F(11, 4), F(-1, 1000003)):
                st = at(start, frame)
                assert st.advance(move).advance(-move) == st

    # composition of motions is motion by the sum (path, not label, decides)
    st = at(F(1, 4))
    assert st.advance(F(1, 2)).advance(F(1, 2)) == st.advance(1)
    assert st.advance(F(3, 4)).advance(F(1, 4)) == st.advance(1)

    # floats are refused, not rounded
    for bad in (0.5, True):
        try:
            st.advance(bad)
        except m.DirectMobiusError:
            pass
        else:
            raise AssertionError(f"inexact motion {bad!r} accepted")

    assert m.native_mobius_state(1).frame is R and m.native_mobius_state(2).frame is P
    # Structural Null origin stays fixed; nothing more is claimed (hmmm)
    assert m.STRUCTURAL_NULL_ORIGIN.carrier_position == 0
    try:
        m.StructuralNullIdentity(carrier_position=1)
    except m.DirectMobiusError:
        pass
    else:
        raise AssertionError("Structural Null origin was movable")


def _visible_circle(m):
    def advance(self, turns):
        total = self.phase_turns + m._coerce_turns(turns)
        return m.NativeMobiusState(total - (total.numerator // total.denominator), self.frame)
    m.NativeMobiusState.advance = advance


def _flip_every_call(m):
    def advance(self, turns):
        total = self.phase_turns + m._coerce_turns(turns)
        return m.NativeMobiusState(total - (total.numerator // total.denominator), self.frame.flipped())
    m.NativeMobiusState.advance = advance


def _label_on_displacement(m):
    def advance(self, turns):
        d = m._coerce_turns(turns)
        total = self.phase_turns + d
        whole = d.numerator // d.denominator  # winding read off the request, not the path
        frame = self.frame.flipped() if whole % 2 else self.frame
        return m.NativeMobiusState(total - (total.numerator // total.denominator), frame)
    m.NativeMobiusState.advance = advance


def _float_phase(m):
    import math

    def advance(self, turns):
        total = float(self.phase_turns) + float(m._coerce_turns(turns))
        whole = math.floor(total)
        frame = self.frame.flipped() if whole % 2 else self.frame
        return m.NativeMobiusState(F(total - whole), frame)
    m.NativeMobiusState.advance = advance


def _any_crossing_flips(m):
    def advance(self, turns):
        total = self.phase_turns + m._coerce_turns(turns)
        whole = total.numerator // total.denominator
        frame = self.frame.flipped() if whole else self.frame  # 720 deg treated as flip
        return m.NativeMobiusState(total - whole, frame)
    m.NativeMobiusState.advance = advance


SUBSTITUTIONS = {
    "plain visible circle (no frame change)": _visible_circle,
    "frame toggled on every motion": _flip_every_call,
    "frame read from the displacement label, not seam crossings": _label_on_displacement,
    "float phase arithmetic": _float_phase,
    "any crossing flips (720 deg not a return)": _any_crossing_flips,
}
