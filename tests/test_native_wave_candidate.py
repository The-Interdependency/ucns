# ratios: loc_comments=127:50 imports_exports=8:6 calls_definitions=78:6
# === CHECKS ===
# id: check_native_wave_complete_phase
#   proves: native_wave_candidate_preserves_complete_phase
#   call: self::test_all_declared_wave_phase_witnesses
#   requires: python3
#   timeout: 30
#   mutates: none
#   cleanup: none
#
# id: check_native_wave_covering_pullback
#   proves: native_wave_candidate_preserves_explicit_covering_degree
#   call: self::test_all_declared_covering_witnesses
#   requires: python3
#   timeout: 30
#   mutates: none
#   cleanup: none
#
# id: check_native_wave_finite_alias
#   proves: native_wave_candidate_preserves_explicit_covering_degree
#   call: self::test_complete_mod9_alias_witness
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
#
# id: check_native_wave_trace_lift
#   proves: native_wave_candidate_lifts_both_visible_frames
#   call: self::test_visible_trace_lifts_both_frames_exactly
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
#
# id: check_native_wave_bad_inputs
#   proves: native_wave_candidate_fails_closed
#   call: self::test_wave_inputs_and_immutability
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
#
# id: check_native_wave_candidate_standing
#   proves: native_wave_candidate_fails_closed, native_wave_candidate_lifts_both_visible_frames
#   call: self::test_wave_serialization_does_not_select_geometry
#   requires: python3
#   timeout: 10
#   mutates: none
#   cleanup: none
# === END CHECKS ===

from dataclasses import FrozenInstanceError
from fractions import Fraction
import json

import pytest

from ucns.direct_mobius import NativeMobiusFrame, NativeMobiusState
from ucns.gonal_boundary_trace import build_circle_wave_mode_trace, pullback_circle_wave_trace
from ucns.modular_orbit import build_modular_orbit_geometry
from ucns.native_wave_candidate import (
    NativeWaveError,
    NativeWaveMode,
    NativeWaveTraceCandidate,
    lift_visible_wave_trace,
    native_covering_state,
)


def test_all_declared_wave_phase_witnesses() -> None:
    phases = {Fraction(r, m) for m in range(1, 12) for r in range(m)}
    deltas = tuple(map(Fraction, ("-7/3", "-1", "-1/2", "0", "1/2", "1", "7/3")))
    for phase in phases:
        for frame in NativeMobiusFrame:
            state = NativeMobiusState(phase, frame)
            u = phase + int(frame is NativeMobiusFrame.REVERSED)
            for k in range(-5, 6):
                mode = NativeWaveMode(k)
                assert mode.phase_at(state) == Fraction(k * u, 2) % 1
                assert mode.visible_harmonic == (k // 2 if k % 2 == 0 else None)
                assert (mode.phase_at(state.advance(1)) == mode.phase_at(state)) is (k % 2 == 0)
                assert mode.phase_at(state.advance(2)) == mode.phase_at(state)
                for delta in deltas:
                    assert mode.phase_at(state.advance(delta)) == (mode.phase_at(state) + k * delta / 2) % 1


def test_all_declared_covering_witnesses() -> None:
    phases = {Fraction(r, m) for m in range(1, 12) for r in range(m)}
    for phase in phases:
        for frame in NativeMobiusFrame:
            state = NativeMobiusState(phase, frame)
            u = phase + int(frame is NativeMobiusFrame.REVERSED)
            for degree in range(1, 8):
                covered = native_covering_state(state, degree)
                expected = (degree * u) % 2
                assert covered.phase_turns == expected % 1
                assert (covered.frame is NativeMobiusFrame.REVERSED) == (expected >= 1)
                assert native_covering_state(state.advance(1), degree) == covered.advance(degree)
                assert (native_covering_state(state.advance(1), degree) == covered) is (degree % 2 == 0)
                for k in range(-5, 6):
                    mode = NativeWaveMode(k)
                    assert mode.phase_at(covered) == mode.pullback(degree).phase_at(state)
                    assert mode.pullback(degree).visible_harmonic == (k * degree // 2 if k * degree % 2 == 0 else None)
                for second_degree in range(1, 8):
                    assert native_covering_state(covered, second_degree) == native_covering_state(state, degree * second_degree)


def test_complete_mod9_alias_witness() -> None:
    geometry = build_modular_orbit_geometry(9, 2, range(1, 9))
    trace = build_circle_wave_mode_trace(9, 1, range(1, 9))
    assert pullback_circle_wave_trace(trace, geometry, 2).action == pullback_circle_wave_trace(trace, geometry, 11).action
    distinctions = []
    for residue in range(9):
        for frame in NativeMobiusFrame:
            state = NativeMobiusState(Fraction(residue, 9), frame)
            degree2, degree11 = (native_covering_state(state, d) for d in (2, 11))
            assert degree2.visible_key == degree11.visible_key
            bit = int(frame is NativeMobiusFrame.REVERSED)
            assert (degree2 == degree11) is ((residue + 9 * bit) % 2 == 0)
            if residue:
                distinctions.append(degree2 != degree11)
            for k in range(-5, 6):
                for degree in (2, 11):
                    mode = NativeWaveMode(k)
                    assert mode.phase_at(native_covering_state(state, degree)) == mode.pullback(degree).phase_at(state)
    assert sum(distinctions) == 8
    positive = NativeMobiusState(Fraction(1, 9), NativeMobiusFrame.POSITIVE)
    reversed_state = NativeMobiusState(Fraction(1, 9), NativeMobiusFrame.REVERSED)
    assert native_covering_state(positive, 2).frame is NativeMobiusFrame.POSITIVE
    assert native_covering_state(positive, 11).frame is NativeMobiusFrame.REVERSED
    assert native_covering_state(reversed_state, 2) == native_covering_state(reversed_state, 11)


def test_visible_trace_lifts_both_frames_exactly() -> None:
    for modulus in range(2, 12):
        for harmonic in range(-5, 6):
            for positions in (None, (0,), tuple(range(1, modulus))):
                source = build_circle_wave_mode_trace(modulus, harmonic, positions)
                trace = lift_visible_wave_trace(source)
                assert trace.source is source
                assert trace.mode.k == 2 * harmonic
                assert isinstance(trace.samples, tuple)
                assert len(trace.samples) == 2 * len(source.positions)
                for residue in source.positions:
                    samples = [sample for sample in trace.samples if sample[0] == residue]
                    assert {state.frame for _, state, _ in samples} == set(NativeMobiusFrame)
                    for _, state, phase in samples:
                        assert state.phase_turns == Fraction(residue, modulus)
                        assert phase == source.phase_at(residue)


def test_wave_inputs_and_immutability() -> None:
    state = NativeMobiusState(Fraction(0), NativeMobiusFrame.POSITIVE)
    for k in (True, False, 1.0, Fraction(1), None, "1"):
        with pytest.raises(NativeWaveError):
            NativeWaveMode(k)
    for degree in (True, False, 0, -1, 1.0, Fraction(1), None, "1"):
        with pytest.raises(NativeWaveError):
            native_covering_state(state, degree)
        with pytest.raises(NativeWaveError):
            NativeWaveMode(1).pullback(degree)
    for invalid in (None, True, 0, Fraction(0), (Fraction(0), NativeMobiusFrame.POSITIVE)):
        with pytest.raises(NativeWaveError):
            NativeWaveMode(1).phase_at(invalid)
        with pytest.raises(NativeWaveError):
            native_covering_state(invalid, 1)
        with pytest.raises(NativeWaveError):
            NativeWaveTraceCandidate(invalid)
    mode = NativeWaveMode(1)
    with pytest.raises(FrozenInstanceError):
        mode.k = 2
    trace = lift_visible_wave_trace(build_circle_wave_mode_trace(3, 1))
    with pytest.raises(FrozenInstanceError):
        trace.source = None
    with pytest.raises(TypeError):
        trace.samples[0][0] = 1


def test_wave_serialization_does_not_select_geometry() -> None:
    trace = lift_visible_wave_trace(build_circle_wave_mode_trace(9, 1, range(1, 9)))
    data = json.loads(json.dumps(trace.as_dict()))
    assert data["standing"] == "candidate"
    assert data["sector"] == "deck-even visible-trace lift"
    assert data["origin_attachment"] == "not supplied or derived"
    assert data["odd_sector_selected"] is False
    assert data["physical_selection"] is False
    assert len(data["samples"]) == 16
    # A scalar character value is not a complete identity, even within this model.
    first = NativeMobiusState(Fraction(0), NativeMobiusFrame.POSITIVE)
    second = first.advance(1)
    assert first != second
    assert NativeWaveMode(0).phase_at(first) == NativeWaveMode(0).phase_at(second)
    assert NativeWaveMode(2).phase_at(first) == NativeWaveMode(2).phase_at(second)
# ratios: loc_comments=127:50 imports_exports=8:6 calls_definitions=78:6
