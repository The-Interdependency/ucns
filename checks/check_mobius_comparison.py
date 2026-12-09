"""Spec check for src/ucns/mobius_comparison.py (optional Möbius construction).

Checked only against its own declared Möbius function (Erin's 2026-12-08 ruling).

Declared function (module MSDMD CONTRACTS and docs/native-mobius-comparison.md
lines 60-120; Erin Spencer <erin.eps.hovel@gmail.com>, commit ee3df86): on the
native framed root loop, the complete-state coordinate q = p + [frame reversed]
is a bijection onto Q/2Z; the comparison D(a,b) = (q(b)-q(a)) mod 2 transports a
to b by the unchanged native motion law (A_D(a) = b), is invariant under common
motion, composes, inverts, has D(a,a) = 0, negates under chart reversal, and its
frame part is measured AFTER transport over the visible arc (seam correction),
with the carry cocycle chi(a,c) = chi(a,b) chi(b,c) (-1)^floor(d_ab + d_bc).
Endpoints give D modulo 2 only; no winding or cross-origin alignment is claimed.

Depends on restored src/ucns/direct_mobius.py.
"""
from fractions import Fraction as F
import math

MODULE = "mobius_comparison"
SPEC = "docs/native-mobius-comparison.md:60-120 + module CONTRACTS (erin.eps.hovel@gmail.com)"


def check(m):
    import ucns.direct_mobius as dm  # restored dependency
    P, R = dm.NativeMobiusFrame.POSITIVE, dm.NativeMobiusFrame.REVERSED
    S = lambda p, f=P: dm.NativeMobiusState(F(p), f)  # noqa: E731
    D = lambda a, b: m.compare_native_mobius(a, b).relative_turns  # noqa: E731

    # hand-derived comparisons
    table = [
        (S(F(3, 4)), S(F(1, 4)), F(3, 2)),        # crosses the seam, same frames
        (S(F(1, 4)), S(F(1, 4), R), F(1)),        # same phase, frame reversed
        (S(F(1, 4)), S(F(3, 4)), F(1, 2)),
        (S(F(1, 4), R), S(F(3, 4)), F(3, 2)),
        (S(F(3, 4), R), S(F(1, 4)), F(1, 2)),     # seam crossing flips R to P
        (S(F(0)), S(F(0)), F(0)),
    ]
    for a, b, want in table:
        got = D(a, b)
        assert got == want, f"D({a.phase_turns},{a.frame.name} -> {b.phase_turns},{b.frame.name}) = {got}, spec {want}"
        rel = m.compare_native_mobius(a, b)
        assert rel.transport(a) == b, "transport does not reach the complete target"
        assert type(got) is F

    grid = [S(F(k, 6), f) for k in range(6) for f in (P, R)]
    for a in grid:
        assert D(a, a) == 0
        for b in grid:
            ab = m.compare_native_mobius(a, b)
            assert ab.transport(a) == b
            assert D(b, a) == (-D(a, b)) % 2 and m.compare_native_mobius(b, a) == ab.inverse()
            for u in (F(1, 3), 1, F(-5, 2)):
                assert D(a.advance(u), b.advance(u)) == D(a, b), "not invariant under common motion"
            # chart reversal: q -> -q, so D -> -D mod 2
            qa = a.phase_turns + (1 if a.frame is R else 0)
            qb = b.phase_turns + (1 if b.frame is R else 0)
            ra, rb = dm.native_mobius_state(-qa), dm.native_mobius_state(-qb)
            assert D(ra, rb) == (-D(a, b)) % 2, "chart reversal is not covariant"
            for c in grid[::3]:
                bc = m.compare_native_mobius(b, c)
                ac = m.compare_native_mobius(a, c)
                assert ab.then(bc) == ac, "composition disagrees"
                d_ab, d_bc = ab.phase_turns, bc.phase_turns
                carry = -1 if math.floor(d_ab + d_bc) % 2 else 1
                assert ac.frame_sign == ab.frame_sign * bc.frame_sign * carry, "carry cocycle fails"

    for bad in (0.5, F(2), F(-1, 3), True):
        try:
            m.NativeMobiusComparison(bad)
        except m.MobiusComparisonError:
            pass
        else:
            raise AssertionError(f"inexact or noncanonical {bad!r} accepted")


def _visible_circle(m):
    def compare(source, target):
        return m.NativeMobiusComparison((target.phase_turns - source.phase_turns) % 1)
    m.compare_native_mobius = compare


def _naive_frame_product(m):
    def compare(source, target):
        d = (target.phase_turns - source.phase_turns) % 1
        return m.NativeMobiusComparison(d + (0 if source.frame is target.frame else 1))
    m.compare_native_mobius = compare


def _float_difference(m):
    def compare(source, target):
        q = lambda s: float(s.phase_turns) + (1.0 if s.frame.name == "REVERSED" else 0.0)  # noqa: E731
        return m.NativeMobiusComparison(F((q(target) - q(source)) % 2.0))
    m.compare_native_mobius = compare


def _label_transport(m):
    def transport(self, source):
        frame = source.frame.flipped() if self.frame_sign < 0 else source.frame
        return type(source)((source.phase_turns + self.phase_turns) % 1, frame)
    m.NativeMobiusComparison.transport = transport


def _composition_without_carry(m):
    def then(self, after):
        phase = (self.phase_turns + after.phase_turns) % 1
        sign = self.frame_sign * after.frame_sign
        return m.NativeMobiusComparison(phase + (1 if sign < 0 else 0))
    m.NativeMobiusComparison.then = then


SUBSTITUTIONS = {
    "visible-circle phase difference (frame dropped)": _visible_circle,
    "naive endpoint frame product, no seam correction": _naive_frame_product,
    "float coordinate difference": _float_difference,
    "transport by frame label instead of native motion law": _label_transport,
    "composition of split signs without the carry": _composition_without_carry,
}
