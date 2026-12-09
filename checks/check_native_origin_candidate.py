"""Spec check for src/ucns/native_origin_candidate.py.

Declared function, from Erin's CANON.md, "Möbius origin and return":
- Structural Null is singular and not numeric zero. A coordinate-free intrinsic
  null is one jurisdictional candidate: coordinate, frame and placement belong
  to an ambient carrier, not to null.
- The native framed quotient is (t, e) ~ (t + n, (-1)^n e). A 360-degree
  visible return changes the local frame; 720 degrees restores complete state.
The module (written by Codex, so suspect) declares in its CONTRACTS an ambient
record from the unchanged null singleton to an explicitly supplied phase,
holding either both native lifts (the fiber) or one explicitly chosen lift.
That is checked here only as far as CANON supports it.

Motion is replayed independently on the complete coordinate u = q + b mod 2
(b = 0 positive, b = 1 reversed), never through NativeMobiusState.advance.
"""
from fractions import Fraction as F

MODULE = "native_origin_candidate"
SPEC = "CANON.md 'Möbius origin and return' (Erin) + module CONTRACTS (Codex, suspect)"

PHASES = sorted({F(n, d) for d in range(1, 18) for n in range(d)})
DELTAS = (F(-7, 3), -1, F(-1, 2), 0, F(1, 2), 1, F(7, 3))


def _u(phase, frame_value):
    return phase + (1 if frame_value == "reversed-local-frame" else 0)


def _replay(phase, frame_value, delta):
    u = (_u(phase, frame_value) + delta) % 2
    b = u.numerator // u.denominator
    return u - b, ("reversed-local-frame" if b else "positive-local-frame")


def _fails(m, make, why):
    try:
        make()
    except (m.NativeOriginCandidateError, TypeError, ValueError):
        return
    raise AssertionError(why)


def check(m):
    import ucns.carrier as carrier
    import ucns.direct_mobius as dm
    null = m.STRUCTURAL_NULL
    assert null is carrier.STRUCTURAL_NULL, "source is not the intrinsic null singleton"
    P, R = dm.NativeMobiusFrame.POSITIVE, dm.NativeMobiusFrame.REVERSED
    for q in PHASES:
        fiber = m.NativeOriginAttachmentCandidate(null, q, None)
        lifts = fiber.native_lifts
        assert len(lifts) == 2 and {s.frame for s in lifts} == {P, R}, "fiber collapsed to one frame"
        assert all(s.phase_turns == q for s in lifts)
        for frame in (P, R):
            single = m.NativeOriginAttachmentCandidate(null, q, frame)
            assert [(s.phase_turns, s.frame) for s in single.native_lifts] == [(q, frame)]
            for d in DELTAS:
                moved = single.advance(d)
                want = _replay(q, frame.value, d)
                assert (moved.visible_phase, moved.frame.value) == want, f"motion {q},{frame.value},{d} != {want}"
                assert moved.advance(-d) == single, "inverse motion does not restore the record"
                assert moved.null_token is null
            one = single.advance(1)
            assert one.visible_phase == q and one.frame is not frame, "one visible turn kept the frame"
            assert single.advance(2) == single, "two turns did not restore complete state"
            assert single.advance(-1).frame is not frame
        for d in DELTAS:
            moved = fiber.advance(d)
            assert moved.frame is None, "fiber turned into a selected lift under motion"
            assert moved.visible_phase == (q + d) % 1
        assert fiber.advance(1) == fiber, "fiber is not invariant as a set under one turn"
        # a half turn moves every pointing: geometry does not select an origin
        assert fiber.advance(F(1, 2)).visible_phase != q
        assert m.NativeOriginAttachmentCandidate(null, q, P).advance(F(1, 2)).visible_phase != q
    # literal witnesses worked by hand from (t, e) ~ (t+n, (-1)^n e)
    c = m.NativeOriginAttachmentCandidate(null, F(1, 3), P)
    assert (c.advance(F(7, 3)).visible_phase, c.advance(F(7, 3)).frame) == (F(2, 3), P)
    assert (c.advance(F(-1, 2)).visible_phase, c.advance(F(-1, 2)).frame) == (F(5, 6), R)
    assert (c.advance(F(-7, 3)).visible_phase, c.advance(F(-7, 3)).frame) == (F(0), P)   # 1/3 - 7/3 = -2: two whole turns, frame restored
    # null itself is untouched: no coordinate or frame fields appear on it
    assert not any(hasattr(null, a) for a in ("phase_turns", "frame", "visible_phase", "carrier_position"))
    d = m.NativeOriginAttachmentCandidate(null, F(1, 4), None).as_dict()
    assert d["frame_option"] == "fiber" and d["origin_selected_by_geometry"] is False
    assert d["native_lifts"] == [{"phase_turns": "1/4", "frame": "positive-local-frame"},
                                 {"phase_turns": "1/4", "frame": "reversed-local-frame"}]
    # fail closed
    class Lookalike:
        def __eq__(self, other):
            return True
        __hash__ = object.__hash__
    _fails(m, lambda: m.NativeOriginAttachmentCandidate(Lookalike(), F(0), None), "equal-looking null accepted")
    _fails(m, lambda: m.NativeOriginAttachmentCandidate(0, F(0), None), "numeric zero accepted as null")
    _fails(m, lambda: m.NativeOriginAttachmentCandidate(dm.STRUCTURAL_NULL_ORIGIN, F(0), None),
           "legacy carrier_position=0 identity converted automatically")
    _fails(m, lambda: m.NativeOriginAttachmentCandidate(null, 0.25, None), "float phase accepted")
    _fails(m, lambda: m.NativeOriginAttachmentCandidate(null, F(1), None), "noncanonical phase 1 accepted")
    _fails(m, lambda: m.NativeOriginAttachmentCandidate(null, F(-1, 3), None), "negative phase accepted")
    _fails(m, lambda: m.NativeOriginAttachmentCandidate(null, F(0), "positive-local-frame"), "string frame accepted")
    _fails(m, lambda: m.NativeOriginAttachmentCandidate(null, F(0), True), "bool frame accepted")
    _fails(m, lambda: m.native_visible_fiber(0.5), "float phase admitted to the fiber")
    _fails(m, lambda: c.advance(True), "boolean displacement accepted")
    _fails(m, lambda: c.advance(0.5), "float displacement accepted")
    try:
        c.visible_phase = F(0)
    except (AttributeError, TypeError):
        pass
    else:
        raise AssertionError("record is mutable")


def _fiber_collapsed(m):
    """frame=None silently means the positive frame."""
    m.native_visible_fiber = lambda phase: (m.NativeMobiusState(phase, m.NativeMobiusFrame.POSITIVE),)


def _visible_motion_only(m):
    """Ordinary mod-1 circle motion: the frame never flips."""
    def advance(self, delta):
        if isinstance(delta, bool) or not isinstance(delta, (int, F)):
            raise m.NativeOriginCandidateError("x")
        return m.NativeOriginAttachmentCandidate(self.null_token, (self.visible_phase + delta) % 1, self.frame)
    m.NativeOriginAttachmentCandidate.advance = advance


def _frame_mod4_sign(m):
    """Frame from the sign of cos(pi t) style parity on the wrong period (flip every half turn)."""
    def advance(self, delta):
        total = self.visible_phase + delta
        halves = (2 * total).numerator // (2 * total).denominator
        frame = self.frame
        if frame is not None and halves % 2:
            frame = frame.flipped()
        return m.NativeOriginAttachmentCandidate(self.null_token, total % 1, frame)
    m.NativeOriginAttachmentCandidate.advance = advance


def _equality_null(m):
    """Null admitted by equality instead of identity."""
    real = m.NativeOriginAttachmentCandidate.__post_init__

    def post(self):
        object.__setattr__(self, "null_token", m.STRUCTURAL_NULL)
        real(self)
    m.NativeOriginAttachmentCandidate.__post_init__ = post


def _float_phase(m):
    m._validate_phase = lambda phase: None


def _origin_selected(m):
    """A geometry-selected origin: every pointing snaps back to phase 0."""
    real = m.NativeOriginAttachmentCandidate.advance

    def advance(self, delta):
        moved = real(self, delta)
        return m.NativeOriginAttachmentCandidate(self.null_token, F(0), moved.frame)
    m.NativeOriginAttachmentCandidate.advance = advance


SUBSTITUTIONS = {
    "fiber collapsed to a default positive frame": _fiber_collapsed,
    "plain mod-1 circle motion (no frame flip)": _visible_motion_only,
    "frame flips every half turn": _frame_mod4_sign,
    "equal-looking / legacy null coerced to the singleton": _equality_null,
    "float or noncanonical phases admitted": _float_phase,
    "origin snapped to a geometry-selected phase 0": _origin_selected,
}
