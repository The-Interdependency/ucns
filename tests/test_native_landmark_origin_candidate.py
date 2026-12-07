# ratios: loc_comments=170:70 imports_exports=10:8 calls_definitions=107:10
# === CHECKS ===
# id: check_landmark_integer_grid_replay
#   proves: native_landmark_origin_exact_extrema, native_landmark_origin_isometry_covariance, native_landmark_origin_stabilizer_obstruction
#   call: self::test_complete_integer_grid_replay
#   requires: python3
#   timeout: 120
#   mutates: none
#   cleanup: none
#
# id: check_landmark_asymmetric_controls
#   proves: native_landmark_origin_exact_extrema, native_landmark_origin_stabilizer_obstruction
#   call: self::test_asymmetric_controls_do_not_choose_a_policy
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
#
# id: check_landmark_rational_attachment_covariance
#   proves: native_landmark_origin_isometry_covariance, native_landmark_origin_conditional_attachment
#   call: self::test_rational_isometries_and_conditional_attachments
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
#
# id: check_landmark_visible_fiber_obstruction
#   proves: native_landmark_origin_stabilizer_obstruction, native_landmark_origin_conditional_attachment
#   call: self::test_complete_visible_fibers_cannot_select_one_frame
#   requires: python3
#   timeout: 30
#   mutates: none
#   cleanup: none
#
# id: check_landmark_singleton_and_seam
#   proves: native_landmark_origin_exact_extrema
#   call: self::test_singleton_and_seam_gaps
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
#
# id: check_landmark_enumeration_independence
#   proves: native_landmark_origin_isometry_covariance
#   call: self::test_all_control_enumerations_are_same_geometry
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
#
# id: check_landmark_fail_closed_inputs
#   proves: native_landmark_origin_input_and_standing, native_landmark_origin_conditional_attachment
#   call: self::test_required_exact_inputs_and_immutability
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
#
# id: check_landmark_evidence_standing
#   proves: native_landmark_origin_input_and_standing
#   call: self::test_serialization_retains_geometry_policy_and_nonselection
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
# === END CHECKS ===

"""Run with: .venv/bin/python -m pytest tests/test_native_landmark_origin_candidate.py."""

from dataclasses import FrozenInstanceError
from fractions import Fraction
from itertools import permutations
import json

import pytest

from ucns.carrier import STRUCTURAL_NULL
from ucns.direct_mobius import NativeMobiusFrame, native_mobius_state
from ucns.gonal_boundary_trace import build_circle_wave_mode_trace
from ucns.native_landmark_origin_candidate import (
    GapExtremum,
    NativeLandmarkOriginCandidate,
    NativeLandmarkOriginError,
    NativeLandmarkOriginUnresolved,
)
from ucns.native_wave_candidate import lift_visible_wave_trace


def _coordinate(state):
    return state.phase_turns + (1 if state.frame is NativeMobiusFrame.REVERSED else 0)


def _candidate(points, policy):
    return NativeLandmarkOriginCandidate(tuple(native_mobius_state(Fraction(p)) for p in points), policy)


def test_complete_integer_grid_replay() -> None:
    count = 0
    for size in range(2, 9):
        for mask in range(1, 1 << size):
            ticks = tuple(i for i in range(size) if mask & (1 << i))
            # Independent integer oracle; production gap/stabilizer routines
            # are not used to construct the expected answers.
            lengths = tuple((ticks[(j + 1) % len(ticks)] - tick) % size or size
                            for j, tick in enumerate(ticks))
            expected_stabilizer = tuple(Fraction(2 * step, size) for step in range(size)
                                        if {(tick + step) % size for tick in ticks} == set(ticks))
            for policy in GapExtremum:
                length = min(lengths) if policy is GapExtremum.SHORTEST_GAP else max(lengths)
                expected = {Fraction(2 * tick + gap, size) % 2
                            for tick, gap in zip(ticks, lengths) if gap == length}
                candidate = _candidate((Fraction(2 * tick, size) for tick in ticks), policy)
                assert {_coordinate(point) for point in candidate.midpoints} == expected
                assert candidate.rotational_stabilizer == expected_stabilizer
                assert candidate.complete_singleton_rotation_obstructed == (len(expected_stabilizer) > 1)
                if len(expected_stabilizer) > 1:
                    assert len(expected) > 1
                for sign in (-1, 1):
                    for step in range(size):
                        offset = Fraction(2 * step, size)
                        moved = candidate.transformed(sign, offset)
                        assert {_coordinate(point) for point in moved.midpoints} == {
                            (sign * point + offset) % 2 for point in expected
                        }
                        assert moved.rotational_stabilizer == expected_stabilizer
            count += 1
    assert count == 501


def test_asymmetric_controls_do_not_choose_a_policy() -> None:
    points = (0, Fraction(1, 4), Fraction(3, 4))
    shortest = _candidate(points, GapExtremum.SHORTEST_GAP)
    longest = _candidate(points, GapExtremum.LONGEST_GAP)
    assert shortest.rotational_stabilizer == longest.rotational_stabilizer == (Fraction(0),)
    assert tuple(map(_coordinate, shortest.midpoints)) == (Fraction(1, 8),)
    assert tuple(map(_coordinate, longest.midpoints)) == (Fraction(11, 8),)
    assert shortest.require_attachment(STRUCTURAL_NULL) != longest.require_attachment(STRUCTURAL_NULL)
    points = (0, Fraction(3, 4), Fraction(3, 2))
    shortest = _candidate(points, GapExtremum.SHORTEST_GAP)
    longest = _candidate(points, GapExtremum.LONGEST_GAP)
    assert longest.rotational_stabilizer == (Fraction(0),)
    assert not longest.complete_singleton_rotation_obstructed
    assert tuple(map(_coordinate, longest.midpoints)) == (Fraction(3, 8), Fraction(9, 8))
    assert tuple(map(_coordinate, shortest.midpoints)) == (Fraction(7, 4),)
    with pytest.raises(NativeLandmarkOriginUnresolved):
        longest.require_attachment(STRUCTURAL_NULL)
    assert shortest.require_attachment(STRUCTURAL_NULL).null_token is STRUCTURAL_NULL


def test_rational_isometries_and_conditional_attachments() -> None:
    controls = ((0, Fraction(1, 4), Fraction(3, 4)), (0, Fraction(3, 4), Fraction(3, 2)))
    for points in controls:
        for policy in GapExtremum:
            candidate = _candidate(points, policy)
            for sign in (-1, 1):
                for offset in map(Fraction, ("-7/3", "-1/7", "0", "1/7", "7/3")):
                    moved = candidate.transformed(sign, offset)
                    assert {_coordinate(p) for p in moved.midpoints} == {
                        (sign * _coordinate(p) + offset) % 2 for p in candidate.midpoints
                    }
                    assert moved.transformed(sign, -sign * offset) == candidate
                    if len(candidate.midpoints) == 1:
                        attachment = candidate.require_attachment(STRUCTURAL_NULL)
                        moved_attachment = moved.require_attachment(STRUCTURAL_NULL)
                        assert moved_attachment.null_token is STRUCTURAL_NULL
                        assert moved_attachment.native_lifts == moved.midpoints
                        if sign == 1:
                            assert attachment.advance(offset) == moved_attachment
                    else:
                        with pytest.raises(NativeLandmarkOriginUnresolved):
                            moved.require_attachment(STRUCTURAL_NULL)


def test_complete_visible_fibers_cannot_select_one_frame() -> None:
    for modulus in (*range(2, 18), 157):
        trace = lift_visible_wave_trace(build_circle_wave_mode_trace(modulus, 1))
        landmarks = tuple(state for _, state, _ in trace.samples)
        expected_stabilizer = tuple(Fraction(j, modulus) for j in range(2 * modulus))
        for policy in GapExtremum:
            candidate = NativeLandmarkOriginCandidate(landmarks, policy)
            assert candidate.rotational_stabilizer == expected_stabilizer
            assert Fraction(1) in candidate.rotational_stabilizer
            assert len(candidate.midpoints) == 2 * modulus
            with pytest.raises(NativeLandmarkOriginUnresolved):
                candidate.require_attachment(STRUCTURAL_NULL)
    # Even nonuniform visible geometry keeps deck symmetry if both lifts remain.
    trace = lift_visible_wave_trace(build_circle_wave_mode_trace(9, 1, (1, 2, 4)))
    for policy in GapExtremum:
        candidate = NativeLandmarkOriginCandidate(tuple(state for _, state, _ in trace.samples), policy)
        assert candidate.rotational_stabilizer == (Fraction(0), Fraction(1))
        assert candidate.complete_singleton_rotation_obstructed
        with pytest.raises(NativeLandmarkOriginUnresolved):
            candidate.require_attachment(STRUCTURAL_NULL)


def test_singleton_and_seam_gaps() -> None:
    for point in (Fraction(0), Fraction(7, 4), Fraction(2, 7)):
        for policy in GapExtremum:
            candidate = _candidate((point,), policy)
            assert candidate.gaps == ((point, Fraction(2)),)
            assert tuple(map(_coordinate, candidate.midpoints)) == ((point + 1) % 2,)
            assert candidate.rotational_stabilizer == (Fraction(0),)
    candidate = _candidate((Fraction(7, 4), Fraction(1, 4)), GapExtremum.SHORTEST_GAP)
    assert tuple(map(_coordinate, candidate.midpoints)) == (Fraction(0),)
    longest = _candidate((Fraction(7, 4), Fraction(1, 4)), GapExtremum.LONGEST_GAP)
    assert tuple(map(_coordinate, longest.midpoints)) == (Fraction(1),)


def test_all_control_enumerations_are_same_geometry() -> None:
    points = (Fraction(0), Fraction(1, 4), Fraction(3, 4), Fraction(8, 7))
    for policy in GapExtremum:
        candidate = _candidate(points, policy)
        for order in permutations(points):
            assert _candidate(order, policy) == candidate


def test_required_exact_inputs_and_immutability() -> None:
    states = (native_mobius_state(0), native_mobius_state(Fraction(1, 3)))
    for landmarks in ((), None, list(states), set(states), (0,), (False,), (Fraction(0),), (states[0], states[0])):
        with pytest.raises(NativeLandmarkOriginError):
            NativeLandmarkOriginCandidate(landmarks, GapExtremum.SHORTEST_GAP)
    for policy in (None, True, 0, 1.0, "shortest-gap"):
        with pytest.raises(NativeLandmarkOriginError):
            NativeLandmarkOriginCandidate(states, policy)
    for args in ((), (states,)):
        with pytest.raises(TypeError):
            NativeLandmarkOriginCandidate(*args)
    candidate = NativeLandmarkOriginCandidate(states, GapExtremum.SHORTEST_GAP)
    for sign in (True, False, 0, 2, 1.0, Fraction(1), None, "1"):
        with pytest.raises(NativeLandmarkOriginError):
            candidate.transformed(sign, Fraction(0))
    for offset in (False, True, 0.0, None, "0"):
        with pytest.raises(NativeLandmarkOriginError):
            candidate.transformed(1, offset)
    for token in (0, False, None, object(), type(STRUCTURAL_NULL)()):
        with pytest.raises(NativeLandmarkOriginError):
            candidate.require_attachment(token)
    with pytest.raises(FrozenInstanceError):
        candidate.policy = GapExtremum.LONGEST_GAP
    with pytest.raises(FrozenInstanceError):
        candidate.landmarks[0].frame = NativeMobiusFrame.REVERSED
    with pytest.raises(TypeError):
        candidate.landmarks[0] = states[1]
    assert not hasattr(STRUCTURAL_NULL, "__dict__")
    assert not hasattr(STRUCTURAL_NULL, "phase_turns")
    # Opposite frames at equal visible phase remain distinct admitted states.
    assert len(_candidate((0, 1), GapExtremum.SHORTEST_GAP).landmarks) == 2


def test_serialization_retains_geometry_policy_and_nonselection() -> None:
    for policy in GapExtremum:
        candidate = _candidate((0, Fraction(3, 4), Fraction(3, 2)), policy)
        data = json.loads(json.dumps(candidate.as_dict()))
        assert data["standing"] == "retained-candidate"
        assert data["policy"] == policy.value
        assert data["complete_coordinates"] == ["0", "3/4", "3/2"]
        assert data["canon_selection"] is False
        assert data["intrinsic_null_modified"] is False
        assert data["recursive_traversal_supplied"] is False
        assert len(data["midpoints"]) == len(candidate.midpoints)
        assert data["attachment_status"] == ("unique-for-policy" if len(candidate.midpoints) == 1 else "unresolved-tie")
        data["midpoints"].clear()
        data["gaps"].clear()
        assert candidate.as_dict()["midpoints"]
        assert candidate.as_dict()["gaps"]
# ratios: loc_comments=170:70 imports_exports=10:8 calls_definitions=107:10
