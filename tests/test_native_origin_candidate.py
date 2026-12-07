# ratios: loc_comments=83:34 imports_exports=7:4 calls_definitions=45:4
# === CHECKS ===
# id: check_native_origin_explicit_ambient_data
#   proves: native_origin_candidate_requires_explicit_ambient_data
#   call: self::test_explicit_inputs_fail_closed
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
#
# id: check_native_origin_null_and_immutability
#   proves: native_origin_candidate_requires_explicit_ambient_data
#   call: self::test_null_and_records_remain_immutable
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
#
# id: check_native_origin_exact_motion
#   proves: native_origin_candidate_replays_exact_motion
#   call: self::test_all_declared_origin_motion_witnesses
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
#
# id: check_native_origin_nonselection
#   proves: native_origin_candidate_does_not_derive_pointing
#   call: self::test_translation_counterexample_and_candidate_standing
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
# === END CHECKS ===

from dataclasses import FrozenInstanceError
from fractions import Fraction
import json

import pytest

from ucns.carrier import STRUCTURAL_NULL
from ucns.direct_mobius import (
    NativeMobiusFrame,
    STRUCTURAL_NULL_ORIGIN,
)
from ucns.native_origin_candidate import (
    NativeOriginAttachmentCandidate,
    NativeOriginCandidateError,
    native_visible_fiber,
)


def test_explicit_inputs_fail_closed() -> None:
    for null in (None, 0, False, object(), type(STRUCTURAL_NULL)(), STRUCTURAL_NULL_ORIGIN):
        with pytest.raises(NativeOriginCandidateError):
            NativeOriginAttachmentCandidate(null, Fraction(0), None)
    for phase in (0, False, 0.0, "0", None, Fraction(-1, 2), Fraction(1), Fraction(3, 2)):
        with pytest.raises(NativeOriginCandidateError):
            NativeOriginAttachmentCandidate(STRUCTURAL_NULL, phase, None)
        with pytest.raises(NativeOriginCandidateError):
            native_visible_fiber(phase)
    for frame in (False, 1, "positive-local-frame", object()):
        with pytest.raises(NativeOriginCandidateError):
            NativeOriginAttachmentCandidate(STRUCTURAL_NULL, Fraction(0), frame)
    for args in ((), (STRUCTURAL_NULL,), (STRUCTURAL_NULL, Fraction(0))):
        with pytest.raises(TypeError):
            NativeOriginAttachmentCandidate(*args)
    candidate = NativeOriginAttachmentCandidate(STRUCTURAL_NULL, Fraction(0), None)
    for delta in (False, True, 0.0, "0", None):
        with pytest.raises(NativeOriginCandidateError):
            candidate.advance(delta)


def test_null_and_records_remain_immutable() -> None:
    candidate = NativeOriginAttachmentCandidate(STRUCTURAL_NULL, Fraction(1, 3), None)
    assert candidate.null_token is STRUCTURAL_NULL
    assert not hasattr(STRUCTURAL_NULL, "__dict__")
    assert not hasattr(STRUCTURAL_NULL, "phase_turns")
    assert not hasattr(STRUCTURAL_NULL, "frame")
    with pytest.raises(AttributeError):
        STRUCTURAL_NULL.phase_turns = Fraction(0)
    with pytest.raises(FrozenInstanceError):
        candidate.visible_phase = Fraction(0)
    with pytest.raises(FrozenInstanceError):
        candidate.native_lifts[0].phase_turns = Fraction(0)
    assert isinstance(candidate.native_lifts, tuple)
    assert STRUCTURAL_NULL_ORIGIN.carrier_position == 0
    assert candidate is not STRUCTURAL_NULL


def test_all_declared_origin_motion_witnesses() -> None:
    phases = {Fraction(r, m) for m in range(1, 18) for r in range(m)}
    deltas = tuple(map(Fraction, ("-7/3", "-1", "-1/2", "0", "1/2", "1", "7/3")))
    for phase in phases:
        for frame in (None, *NativeMobiusFrame):
            candidate = NativeOriginAttachmentCandidate(STRUCTURAL_NULL, phase, frame)
            assert candidate.advance(2) == candidate
            assert (candidate.advance(1) == candidate) is (frame is None)
            assert candidate.native_lifts[0].advance(1) != candidate.native_lifts[0]
            for delta in deltas:
                moved = candidate.advance(delta)
                assert moved.null_token is STRUCTURAL_NULL
                assert moved.advance(-delta) == candidate
                # Independent coordinate replay: no call to advance for expected values.
                expected = set()
                for state in candidate.native_lifts:
                    bit = int(state.frame is NativeMobiusFrame.REVERSED)
                    coordinate = (phase + bit + delta) % 2
                    expected.add((coordinate % 1, coordinate >= 1))
                actual = {
                    (state.phase_turns, state.frame is NativeMobiusFrame.REVERSED)
                    for state in moved.native_lifts
                }
                assert actual == expected


def test_translation_counterexample_and_candidate_standing() -> None:
    for phase in {Fraction(r, m) for m in range(1, 18) for r in range(m)}:
        for frame in (None, *NativeMobiusFrame):
            candidate = NativeOriginAttachmentCandidate(STRUCTURAL_NULL, phase, frame)
            assert candidate.advance(Fraction(1, 2)).visible_phase != phase
            data = json.loads(json.dumps(candidate.as_dict()))
            assert data["standing"] == "candidate"
            assert data["origin_selected_by_geometry"] is False
            assert data["source_modified"] is False
            assert data["visible_phase"] == str(phase)
            assert data["pointing_authority"] == "caller-supplied; not geometry-derived"
            assert len(data["native_lifts"]) == (2 if frame is None else 1)
# ratios: loc_comments=83:34 imports_exports=7:4 calls_definitions=45:4
