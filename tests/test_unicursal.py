# ratios: loc_comments=237:85 imports_exports=7:9 calls_definitions=145:12
# === CHECKS ===
# id: check_unicursal_independent_cycle_oracle
#   proves: unicursal_exact_cycle
#   call: self::test_independent_cycle_oracle
#   requires: python3, pytest
#   timeout: 60
#   mutates: none
#   cleanup: none
# id: check_unicursal_reverse_and_start
#   proves: unicursal_exact_cycle, unicursal_binding_and_replay
#   call: self::test_reverse_and_start_are_load_bearing
#   requires: python3, pytest
#   timeout: 60
#   mutates: none
#   cleanup: none
# id: check_unicursal_binary
#   proves: unicursal_exact_cycle, unicursal_shared_radius_metric
#   call: self::test_binary_is_two_directed_traversals_of_one_segment
#   requires: python3, pytest
#   timeout: 60
#   mutates: none
#   cleanup: none
# id: check_unicursal_intrinsic_metric
#   proves: unicursal_shared_radius_metric, unicursal_exact_cycle
#   call: self::test_intrinsic_metric_does_not_infer_walk_or_chords
#   requires: python3, pytest
#   timeout: 60
#   mutates: none
#   cleanup: none
# id: check_unicursal_exact_radius_scales
#   proves: unicursal_shared_radius_metric, unicursal_binding_and_replay
#   call: self::test_exact_radius_scales_on_both_sides_of_one
#   requires: python3, pytest
#   timeout: 60
#   mutates: none
#   cleanup: none
# id: check_unicursal_historical_geometry
#   proves: unicursal_exact_cycle, unicursal_shared_radius_metric
#   call: self::test_three_nine_twenty_seven_geometry
#   requires: python3, pytest
#   timeout: 60
#   mutates: none
#   cleanup: none
# id: check_unicursal_receipt_replay
#   proves: unicursal_binding_and_replay
#   call: self::test_receipt_replay_preserves_exact_carrier_and_walk
#   requires: python3, pytest
#   timeout: 60
#   mutates: none
#   cleanup: none
# id: check_unicursal_tamper_refusal
#   proves: unicursal_binding_and_replay
#   call: self::test_replay_rejects_tampered_or_noncanonical_fields
#   requires: python3, pytest
#   timeout: 60
#   mutates: none
#   cleanup: none
# id: check_unicursal_invalid_inputs
#   proves: unicursal_exact_cycle, unicursal_shared_radius_metric, unicursal_binding_and_replay
#   call: self::test_invalid_inputs_fail_closed
#   requires: python3, pytest
#   timeout: 60
#   mutates: none
#   cleanup: none
# === END CHECKS ===

"""Unicursal geometry contracts; run ``python -m pytest tests/test_unicursal.py``."""
from copy import deepcopy
from fractions import Fraction
import json
from math import gcd

import pytest

from ucns.ordinal_affixiation import Carrier
from ucns.unicursal import (
    UnicursalShape,
    UnicursalShapeError,
    build_unicursal_shape,
    replay_unicursal_shape,
)


def _carrier(n, source='finite-geometry-oracle'):
    return Carrier(tuple(f'v{i}' for i in range(n)), source)


def _walk(n, stride, start):
    """Independent recurrent oracle: add once and wrap, stop at first return."""
    result = [start]
    point = start
    for _ in range(n):
        point += stride
        if point >= n:
            point -= n
        if point == start:
            return tuple(result)
        assert point not in result, 'premature repeat at another vertex'
        result.append(point)
    raise AssertionError('oracle failed to return within n steps')


def _edges(walk):
    return tuple(zip(walk, walk[1:] + walk[:1]))


def test_independent_cycle_oracle():
    # Every admissible stride (including reverse) and every inadmissible
    # compound stride for 2..48; all starts through 12, endpoints thereafter.
    valid = refused = 0
    for n in range(2, 49):
        carrier = _carrier(n)
        starts = range(n) if n <= 12 else (0, n - 1)
        for stride in range(1, n):
            for start in starts:
                oracle = _walk(n, stride, start)
                assert len(oracle) == n // gcd(n, stride)
                if len(oracle) != n:
                    # A valid short cycle cannot masquerade as a closure over
                    # the entire carrier; the other vertices are explicitly
                    # absent from this short cycle.
                    assert set(oracle) < set(range(n))
                    with pytest.raises(UnicursalShapeError):
                        build_unicursal_shape(carrier, stride=stride, start=start)
                    refused += 1
                    continue
                shape = build_unicursal_shape(carrier, stride=stride, start=start)
                assert shape.arity == n
                assert shape.vertices == oracle
                assert len(set(shape.vertices)) == n
                assert set(shape.vertices) == set(range(n))
                assert shape.edges == _edges(oracle)
                assert len(set(shape.edges)) == n
                assert shape.edges[-1][1] == start
                assert shape.turns == tuple(Fraction(v, n) for v in oracle)
                assert all(shape.turn(i) == Fraction(i, n) for i in range(n))
                valid += 1
    # Independent census prevents silently dropping either branch of the sweep.
    assert (valid, refused) == (1706, 990)


def test_reverse_and_start_are_load_bearing():
    for n, stride in ((3, 1), (5, 2), (8, 3), (9, 4), (27, 13)):
        carrier = _carrier(n)
        start = n - 1
        forward = build_unicursal_shape(carrier, stride=stride, start=start)
        reverse = build_unicursal_shape(carrier, stride=n - stride, start=start)
        assert reverse.vertices == (start, *reversed(forward.vertices[1:]))
        assert reverse.edges == tuple((b, a) for a, b in reversed(forward.edges))
        assert reverse.receipt != forward.receipt
        assert reverse.turn(0) == forward.turn(0) == 0
        assert set(reverse.turns) == set(forward.turns)
        moved = build_unicursal_shape(carrier, stride=stride, start=forward.vertices[1])
        assert moved.vertices == forward.vertices[1:] + forward.vertices[:1]
        assert set(moved.edges) == set(forward.edges)
        assert moved.receipt != forward.receipt
        assert moved.carrier.receipt == forward.carrier.receipt


def test_binary_is_two_directed_traversals_of_one_segment():
    carrier = Carrier(('a', 'b'), 'binary-fixture')
    binary = build_unicursal_shape(carrier, stride=1)
    assert binary.arity == 2
    assert binary.vertices == (0, 1)
    assert binary.edges == ((0, 1), (1, 0))
    assert len({frozenset(edge) for edge in binary.edges}) == 1
    # n-stride == stride: no fictitious distinct reverse orientation.
    assert binary.record() == build_unicursal_shape(carrier, stride=2-1).record()
    assert binary.turns == (Fraction(0), Fraction(1, 2))
    assert binary.pair_distance('a', 'b') == binary.radius == Fraction(1, 2)
    assert binary.pair_distance('a', 'a') == 0


def test_intrinsic_metric_does_not_infer_walk_or_chords():
    carrier = _carrier(5)
    perimeter = build_unicursal_shape(carrier, stride=1)
    star = build_unicursal_shape(carrier, stride=2)
    assert perimeter.edges != star.edges
    assert perimeter.receipt != star.receipt
    conjugate = build_unicursal_shape(carrier, stride=3)
    assert star.edges != conjugate.edges
    assert set(map(frozenset, star.edges)) == set(map(frozenset, conjugate.edges))
    for a in carrier.identities:
        for b in carrier.identities:
            expected = 0 if a == b else Fraction(1, 2)
            assert perimeter.pair_distance(a, b) == star.pair_distance(a, b) == expected
    # Crossing points in a visual pentagram are not identities or walk edges.
    assert star.arity == len(star.vertices) == len(star.edges) == 5
    # A square on a circle of radius r has adjacent chord sqrt(2)*r and
    # opposite chord 2*r; the intrinsic equal metric is neither chord.
    square = build_unicursal_shape(_carrier(4), stride=1)
    assert square.turn(1) - square.turn(0) == Fraction(1, 4)
    assert square.turn(2) - square.turn(0) == Fraction(1, 2)
    assert square.pair_distance('v0', 'v1') == square.pair_distance('v0', 'v2') == square.radius
    assert (0, 2) not in square.edges and (2, 0) not in square.edges


def test_exact_radius_scales_on_both_sides_of_one():
    carrier = _carrier(5)
    parent = Fraction(7, 3)
    for scale in (Fraction(1, 10000), Fraction(1, 3), Fraction(1, 2), Fraction(1),
                  Fraction(5, 4), Fraction(2), Fraction(10000)):
        shape = build_unicursal_shape(carrier, stride=2, start=3,
                                      parent_radius=parent, coupling_scale=scale)
        assert isinstance(shape.radius, Fraction)
        assert shape.radius == parent * scale
        assert shape.turns == tuple(Fraction(i, 5) for i in (3, 0, 2, 4, 1))
        for a in carrier.identities:
            for b in carrier.identities:
                assert shape.pair_distance(a, b) == (0 if a == b else shape.radius)
        # The same scale applied to a differently sized frame retains relative
        # turns and doubles every distinct-pair intrinsic length exactly.
        doubled = build_unicursal_shape(carrier, stride=2, start=3,
                                        parent_radius=2 * parent, coupling_scale=scale)
        assert doubled.vertices == shape.vertices and doubled.turns == shape.turns
        assert doubled.pair_distance('v0', 'v4') == 2 * shape.pair_distance('v0', 'v4')
        assert doubled.receipt != shape.receipt
        assert replay_unicursal_shape(shape.record()).record() == shape.record()
    default = build_unicursal_shape(carrier, stride=2, parent_radius=parent)
    assert default.radius == parent / 2
    # Equal products do not erase distinct frame/scale declarations.
    left = build_unicursal_shape(carrier, stride=2, parent_radius=1, coupling_scale=2)
    right = build_unicursal_shape(carrier, stride=2, parent_radius=2, coupling_scale=1)
    assert left.radius == right.radius and left.receipt != right.receipt


def test_three_nine_twenty_seven_geometry():
    """Retain the existing 27-wheel geometries without language semantics in UCNS."""
    parent = Fraction(3, 2)
    for points, step, stride, scale in ((3, 9, 1, Fraction(1)),
                                         (9, 12, 4, Fraction(1, 2)),
                                         (27, 13, 13, Fraction(1, 2))):
        spacing = 27 // points
        for offset in range(spacing):
            bearings = tuple((offset + spacing * i) % 27 for i in range(points))
            carrier = Carrier(tuple(f'v{j}' for j in bearings), f'wheel:{points}:{offset}')
            kwargs = {'coupling_scale': scale} if points == 3 else {}
            shape = build_unicursal_shape(carrier, stride=stride, parent_radius=parent, **kwargs)
            oracle = _walk(27, step, offset)
            assert tuple(bearings[i] for i in shape.vertices) == oracle
            assert tuple((bearings[a], bearings[b]) for a, b in shape.edges) == _edges(oracle)
            assert tuple((Fraction(offset, 27) + turn) % 1 for turn in shape.turns) == tuple(
                Fraction(i, 27) for i in oracle)
            assert shape.radius == parent * scale
            for a in carrier.identities:
                for b in carrier.identities:
                    assert shape.pair_distance(a, b) == (0 if a == b else parent * scale)


def test_receipt_replay_preserves_exact_carrier_and_walk():
    carrier = Carrier(('one@0', 'one@1', 'space ', '\u00eb', 'e\u0308'), 'receipt-fixture')
    shape = build_unicursal_shape(carrier, stride=2, start=4,
                                  parent_radius=Fraction(9, 5), coupling_scale=Fraction(7, 4))
    direct = UnicursalShape(carrier, 2, start=4, parent_radius=Fraction(9, 5),
                            coupling_scale=Fraction(7, 4))
    assert shape.record() == direct.record()
    wire = json.loads(json.dumps(shape.record(), ensure_ascii=False))
    restored = replay_unicursal_shape(wire)
    assert restored.record() == shape.record()
    assert restored.carrier.identities == carrier.identities
    assert restored.carrier.source == carrier.source
    assert restored.carrier.receipt == carrier.receipt
    assert restored.receipt == shape.receipt
    assert restored.turn_of('one@0') == Fraction(0)
    assert restored.turn_of('one@1') == Fraction(1, 5)
    assert restored.turn_of('\u00eb') != restored.turn_of('e\u0308')
    assert restored.pair_distance('one@0', 'one@1') == restored.radius
    another_source = Carrier(carrier.identities, 'other-source')
    another_order = Carrier(carrier.identities[::-1], carrier.source)
    for different in (another_source, another_order):
        other = build_unicursal_shape(different, stride=2, start=4,
                                      parent_radius=Fraction(9, 5), coupling_scale=Fraction(7, 4))
        assert other.vertices == shape.vertices
        assert other.carrier.receipt != shape.carrier.receipt
        assert other.receipt != shape.receipt


def test_replay_rejects_tampered_or_noncanonical_fields():
    carrier = _carrier(5)
    shape = build_unicursal_shape(carrier, stride=2)
    original = shape.record()
    assert original['schema'] == 'ucns.unicursal-shape-candidate.v1'
    # Each mutation retains the genuine receipt: all geometry and carrier
    # fields are binding, and exact rational/ordinal fields must be canonical.
    for patch in ({'receipt': '0' * 64}, {'arity': 5.0}, {'stride': 3}, {'start': False},
                  {'radius': [2, 4]}, {'radius': [1, 3]}, {'coupling_scale': [2, 4]},
                  {'parent_radius': [True, 1]}, {'turns': [[0, 1]] * 5},
                  {'vertices': [0, 2, 4, 1, 1]}, {'vertices': (0, 2, 4, 1, 3)},
                  {'vertices': [False, 2, 4, 1, 3]},
                  {'edges': [[0, 2], [2, 4], [4, 1], [1, 3], [3, 3]]},
                  {'extra': None}, {'schema': 'other-schema'}):
        record = deepcopy(original)
        record.update(patch)
        with pytest.raises(UnicursalShapeError):
            replay_unicursal_shape(record)
    for field in ('identities', 'source', 'receipt'):
        record = deepcopy(original)
        if field == 'identities':
            record['carrier'][field][0] = 'unadmitted-replacement'
        else:
            record['carrier'][field] += '-modified'
        with pytest.raises(UnicursalShapeError):
            replay_unicursal_shape(record)
    missing = deepcopy(original)
    del missing['edges']
    with pytest.raises(UnicursalShapeError):
        replay_unicursal_shape(missing)
    # Transplant another genuine shape's receipt without its consistent
    # declaration: neither a genuine digest nor geometry in isolation suffices.
    mixed = build_unicursal_shape(carrier, stride=3).record()
    mixed['stride'] = original['stride']
    with pytest.raises(UnicursalShapeError):
        replay_unicursal_shape(mixed)
    assert shape.record() == original


def test_invalid_inputs_fail_closed():
    with pytest.raises(ValueError):
        Carrier((), 'empty')
    with pytest.raises(ValueError):
        Carrier(('repeat', 'repeat'), 'duplicate-occurrence')
    with pytest.raises(UnicursalShapeError):
        build_unicursal_shape(_carrier(1), stride=1)
    carrier = _carrier(6)
    for stride in (-1, 0, 2, 3, 4, 6, 7, True, False, 1.0, Fraction(1), '1', None):
        with pytest.raises(UnicursalShapeError):
            build_unicursal_shape(carrier, stride=stride)
    for start in (-1, 6, 7, True, False, 1.0, Fraction(1), '1', None):
        with pytest.raises(UnicursalShapeError):
            build_unicursal_shape(carrier, stride=1, start=start)
    for value in (0, -1, Fraction(-1, 2), True, False, 1.5, '1', None):
        with pytest.raises(UnicursalShapeError):
            build_unicursal_shape(carrier, stride=1, parent_radius=value)
        with pytest.raises(UnicursalShapeError):
            build_unicursal_shape(carrier, stride=1, coupling_scale=value)
    for value in (carrier.identities, list(carrier.identities), None, 'carrier'):
        with pytest.raises(UnicursalShapeError):
            build_unicursal_shape(value, stride=1)
    shape = build_unicursal_shape(carrier, stride=1)
    for index in (-1, 6, True, 1.0, Fraction(1), None):
        with pytest.raises(UnicursalShapeError):
            shape.turn(index)
    with pytest.raises(ValueError):
        shape.pair_distance('v0', 'unknown')
    with pytest.raises(ValueError):
        shape.turn_of('unknown')
    for record in (None, [], {}, json.dumps(shape.record())):
        with pytest.raises(UnicursalShapeError):
            replay_unicursal_shape(record)
# ratios: loc_comments=237:85 imports_exports=7:9 calls_definitions=145:12
