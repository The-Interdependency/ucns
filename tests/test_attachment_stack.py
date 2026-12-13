# ratios: loc_comments=464:183 imports_exports=19:25 calls_definitions=312:29
# === CHECKS ===
# id: check_public_pair_census
#   proves: attachment_stack_recurrence, attachment_stack_views
#   call: self::test_public_pair_census
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_append_oracle_and_disk_depth
#   proves: attachment_stack_recurrence
#   call: self::test_append_oracle_and_disk_depth
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_both_views_and_root_frame
#   proves: attachment_stack_views, attachment_complete_replay
#   call: self::test_both_views_and_root_frame
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_recursive_candidates_preserve_interiors
#   proves: attachment_stack_closure, attachment_stack_recurrence
#   call: self::test_recursive_candidates_preserve_interiors
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_no_implicit_bearing_and_candidates_differ
#   proves: attachment_stack_closure
#   call: self::test_no_implicit_bearing_and_candidates_differ
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_compound_transport_and_wrong_occurrence
#   proves: attachment_stack_transport
#   call: self::test_compound_transport_and_wrong_occurrence
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_complete_graph_and_mutation_controls
#   proves: attachment_complete_replay
#   call: self::test_complete_graph_and_mutation_controls
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_deep_closure_and_display_underflow
#   proves: attachment_stack_closure, attachment_stack_display_boundary
#   call: self::test_deep_closure_and_display_underflow
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_invalid_inputs_and_chain_mutants
#   proves: attachment_stack_recurrence, attachment_stack_views
#   call: self::test_invalid_inputs_and_chain_mutants
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: unicode_scalar_disc_depth_replay_check
#   proves: attachment_stack_recurrence, attachment_complete_replay
#   call: self::test_unicode_scalar_disc_depth_and_graph_replay
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_scalar_stack_additive_result
#   proves: scalar_disc_stack_addition
#   call: self::test_scalar_stack_keeps_ordinal_rays_and_carries_whole_sums
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_exit_heading_preserves_child_geometry
#   proves: attachment_stack_closure
#   call: self::test_exit_heading_preserves_child_geometry
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_graph_replay_accepts_reordered_nodes
#   proves: attachment_complete_replay
#   call: self::test_graph_replay_accepts_reordered_nodes
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_scalar_turn_inverse_roundtrip
#   proves: unicode_scalar_has_one_space_relative_bearing
#   call: self::test_scalar_turn_inverse_roundtrip_and_surrogate_hole
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_equivalent_children_source_independence
#   proves: attachment_stack_closure
#   call: self::test_equivalent_independent_children_produce_equivalent_parent_geometry
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_geometric_operands
#   proves: attachment_geometry_without_evidence
#   call: self::test_geometric_operands
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_no_receipt_dependency
#   proves: attachment_geometry_without_evidence
#   call: self::test_no_receipt_dependency
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: process-local functions
#   cleanup: pytest monkeypatch
# id: check_coincident_bearings
#   proves: attachment_geometry_without_evidence
#   call: self::test_coincident_bearings
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_stripped_direct_displacements
#   proves: attachment_scalar_projection
#   call: self::test_stripped_direct_displacements
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: local fixture only
#   cleanup: none
# id: check_scalar_projection_rejects_invalid_rays
#   proves: attachment_scalar_projection
#   call: self::test_scalar_projection_rejects_invalid_rays
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_unreduced_motion
#   proves: attachment_scalar_motion
#   call: self::test_unreduced_motion_without_input_records
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: local fixtures only
#   cleanup: none
# id: check_unlabeled_history
#   proves: attachment_geometry_without_evidence
#   call: self::test_unlabeled_history
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# id: check_projection_collision
#   proves: attachment_scalar_projection
#   call: self::test_projection_collision
#   requires: python3, pytest
#   timeout: hmmm
#   mutates: none
#   cleanup: none
# === END CHECKS ===
"""Native geometry falsifiers. Run: python -m pytest tests/test_attachment_stack.py.

GPT generated; context, prompt Erin Spencer.
The Public Gonol pair census compares exact coefficients against an independent
cyclotomic representation. Candidate-bearing tests establish execution, not
selection. All tests use the real native constructors.
"""
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
import cmath
import json
import math

import pytest

from ucns.ordinal_affixiation import Carrier, Participant, _digest
from ucns.public_gonol import PUBLIC_GONOL_157, PUBLIC_GONOL_SHA256
from ucns.attachment_stack import (
    POLICIES, Closed, Direction, Point, Ray, Scalar, stack, join, attached_view,
    recover_common, common_view, attach, display,
)
from ucns.attachment_codec import (archive_labels, archive_receipt, export_graph, replay_graph,
                                   export_view, replay_view)
from ucns.scalar_bearing import SPACE_SCALAR, UNICODE_SCALAR_MODULUS, scalar_from_turn, unicode_scalar_turn


def make(text, carrier=None):
    carrier = carrier or Carrier(PUBLIC_GONOL_157, PUBLIC_GONOL_SHA256)
    return stack(text, tuple(Participant.atom(carrier, c) for c in text),
                 relation='fixture-ordered', source='fixture:' + text)


def coefficients(point):
    values = [F(0)] * 157
    for direction, q in point.terms:
        assert not direction.endpoints
        index = direction.turn * 157
        assert index.denominator == 1
        values[index.numerator] += q
    return tuple(v - values[-1] for v in values[:-1])


def test_scalar_stack_keeps_ordinal_rays_and_carries_whole_sums():
    def word(text, radius=1):
        return stack(text, tuple(map(Scalar, text)), radius=radius, relation='word', source='fixture')

    def parent(parts, radius=1, bearing='root-endpoint-v1'):
        return stack('sequence', tuple(Closed(p, bearing) for p in parts), radius=radius,
                     relation='sequence', source='fixture')

    left = parent((word('AB'), word('C')))
    right = parent((word('A'), word('BC')))
    assert left.additive_resultant == right.additive_resultant == word('ABC').additive_resultant
    radii_ab_c = [[r.radius for r in p.interior.rays] for p in left.participants]
    radii_a_bc = [[r.radius for r in p.interior.rays] for p in right.participants]
    assert radii_ab_c == [[F(1, 4), F(1, 2)], [F(1, 2)]]
    assert radii_a_bc == [[F(1, 2)], [F(1, 4), F(1, 2)]]

    # Independent cardinal vectors: SPACE points east, and half a scalar turn points west.
    zero = word(' ' + chr(0x88020))
    assert zero.additive_resultant == Point()
    assert zero.endpoint == Point(((Direction(), F(1, 4)), (Direction(F(1, 2)), F(1, 2))))
    east = word(' ', radius=3)
    for policy in POLICIES:
        combined = parent((zero, east, east), radius=5, bearing=policy)
        expected = Point(((Direction(), 30),))
        assert combined.additive_resultant == expected
        rebuilt = replay_graph(export_graph(combined))
        assert rebuilt.additive_resultant == expected and rebuilt.rays == combined.rays
        assert rebuilt.participants[1].interior is rebuilt.participants[2].interior
        assert parent((rebuilt, rebuilt)).additive_resultant == expected.scaled(2)

    # The new projection is specifically defined for scalar trees.
    with pytest.raises(ValueError, match='SCALAR_STACK_ADDITION_REQUIRED'):
        _ = make('AB').additive_resultant


def test_public_pair_census():
    carrier = Carrier(PUBLIC_GONOL_157, PUBLIC_GONOL_SHA256)
    for a, b in product(range(1, 157), repeat=2):
        obj = make(carrier.identities[a] + carrier.identities[b], carrier)
        expected = [F(0)] * 157
        expected[a] += F(1, 4)
        expected[(a + b) % 157] += F(1, 2)
        assert coefficients(obj.endpoint) == tuple(v - expected[-1] for v in expected[:-1])
        rows = attached_view(obj.rays)
        assert rows[1][0] == rows[0][1]
        assert recover_common(rows) == obj.rays
        assert obj.rays[0].heading.turn == F(a, 157)
        assert obj.rays[1].heading.turn == F((a + b) % 157, 157)
        assert archive_labels(obj) == (carrier.identities[a], carrier.identities[b])


def test_append_oracle_and_disk_depth():
    carrier = Carrier(tuple('ABCD'), 'quarter-turn-fixture')
    for n in range(1, 6):
        for text in product('ABC', repeat=n):
            obj = make(''.join(text), carrier)
            oracle, heading = [], 0.0
            for glyph in text:
                oracle = [p / 2 for p in oracle]
                heading += carrier.identities.index(glyph) * math.pi / 2
                oracle.append((oracle[-1] if oracle else 0) + .5 * cmath.exp(1j * heading))
            actual = attached_view(obj.rays)
            for (origin, endpoint), expected in zip(actual, oracle):
                assert abs(display(endpoint) - expected) < 2e-14
            assert [obj.depth(i) for i in range(n)] == list(range(n, 0, -1))
            if n > 1:
                previous = make(''.join(text[:-1]), carrier)
                appended = previous.append(Participant.atom(carrier, text[-1]), identity=obj.identity, source=obj.source)
                assert appended.history == obj.history
                assert archive_receipt(appended) == archive_receipt(obj)
                assert tuple(ray.radius for ray in obj.rays[:-1]) == tuple(ray.radius / 2 for ray in previous.rays)


def test_both_views_and_root_frame():
    obj = make('lll')
    space = Direction(F(7, 157))
    origin = Point(((Direction(F(1, 4)), F(3, 2)),))
    common = common_view(obj, space=space)
    rows = attached_view(common, origin=origin)
    assert recover_common(rows, origin=origin) == common
    previous = space
    for ray, glyph in zip(recover_common(rows, origin=origin), obj.participants):
        local = ray.heading.compose(previous.inverse())
        assert local == Direction(glyph.carrier.turn(glyph.identity))
        previous = ray.heading
    assert common != obj.rays
    for kind in ('common', 'attached'):
        packet = json.loads(json.dumps(export_view(obj, kind=kind, space=space, origin=origin)))
        rebuilt, s, o = replay_view(packet)
        assert rebuilt.history == obj.history and s == space and o == origin
        assert archive_receipt(rebuilt) == archive_receipt(obj)
        changed = deepcopy(packet)
        changed['space']['turn'] = [8, 157]
        with pytest.raises(ValueError):
            replay_view(changed)
        del packet['space']
        with pytest.raises(ValueError):
            replay_view(packet)
    # Moving every root leaves local displacements recoverable, not congruent
    # to a view which moves each local origin to the same displayed point.
    common_distance = abs(display(common[1].vector - common[0].vector))
    attached_distance = abs(display(rows[1][1] - rows[0][1]))
    assert not math.isclose(common_distance, attached_distance)


def test_recursive_candidates_preserve_interiors():
    word, other = make('bull'), make('shit')
    before = export_graph(word)
    for policy in POLICIES:
        parent = stack('fixture-parent', (Closed(word, policy), Closed(other, policy)),
                       relation='declared-sequence', source='fixture')
        after = parent.append(Closed(word, policy), identity='fixture-three', source='fixture')
        assert archive_labels(after) == tuple('bullshitbull')
        assert [after.depth(i) for i in range(3)] == [3, 2, 1]
        assert after.participants[0].interior is after.participants[2].interior is word
        assert export_graph(word) == before
        for old, new in zip(parent.rays, after.rays):
            assert old.heading == new.heading and new.radius == old.radius / 2
        assert recover_common(attached_view(after.rays)) == after.rays
        higher = stack('next-scale', (Closed(after, policy), Closed(parent, policy)),
                       relation='declared-recursion', source='fixture')
        rebuilt = replay_graph(export_graph(higher))
        assert rebuilt.history == higher.history
        assert archive_labels(rebuilt) == archive_labels(higher)
        for kind in ('common', 'attached'):
            assert archive_receipt(replay_view(export_view(higher, kind=kind))[0]) == archive_receipt(higher)
        assert math.isfinite(abs(display(higher.endpoint)))


def test_no_implicit_bearing_and_candidates_differ():
    c = Carrier(tuple('ABCD'), 'quarter-turn-fixture')
    word = make('AB', c)  # endpoint=1/4 + i/2; exit heading=i
    with pytest.raises(TypeError):
        Closed(word)
    with pytest.raises(ValueError, match='CLOSED_BEARING_POLICY_REQUIRED'):
        Closed(word, 'automatic')
    values = []
    for policy in POLICIES:
        result = stack('parent', (Closed(word, policy),), relation='fixture', source='fixture')
        values.append(display(result.endpoint))
    assert abs(values[0] - (.25 + .5j) / abs(.25 + .5j) / 2) < 1e-14
    assert abs(values[1] - .5j) < 1e-14
    assert abs(values[0] - values[1]) > .1
    assert make('AB', c).exit_heading == make('BA', c).exit_heading
    assert make('AB', c).history != make('BA', c).history
    assert archive_receipt(make('AB', c)) != archive_receipt(make('BA', c))


def test_compound_transport_and_wrong_occurrence():
    left, right = make('bull'), make('shit')
    rows = attach(left, 3, right)
    left_rows = attached_view(left.rays)
    assert rows[0][0] == left_rows[3][1]
    assert rows[0][0] != left_rows[2][1]
    assert rows != attach(left, 2, right)
    local = recover_common(rows, origin=left_rows[3][1])
    assert [r.radius for r in local] == [r.radius for r in right.rays]
    for transformed, original in zip(local, right.rays):
        assert transformed.heading.compose(left.exit_heading.inverse()) == original.heading
    assert [r.radius / 2 for r in local] != [r.radius for r in right.rays]
    assert archive_labels(right) == tuple('shit') and archive_labels(left) == tuple('bull')
    compound = join('compound', left, right, relation='declared-join', source='fixture')
    assert compound.left is left and compound.right is right
    assert attached_view(compound.rays)[4:] == rows
    assert compound.endpoint_nonzero() is True
    for policy in POLICIES:
        parent = stack('compound-parent', (Closed(compound, policy), Closed(left, policy)), relation='fixture', source='fixture')
        assert archive_labels(replay_graph(export_graph(parent))) == tuple('bullshitbull')
        assert abs(display(parent.endpoint)) > 0
        assert archive_receipt(replay_view(export_view(parent))[0]) == archive_receipt(parent)
    # A closed join can have a zero endpoint; unlike a dyadic stack, it cannot
    # be normalized without a nonzero proof. Its exit frame still exists.
    carrier = Carrier(('A', 'B'), 'half-turn-fixture')
    zero = join('zero', make('A', carrier), make('B', carrier), relation='join', source='fixture')
    assert zero.endpoint_nonzero() is False
    with pytest.raises(ValueError, match='NONZERO_PROOF'):
        stack('invalid', (Closed(zero, 'root-endpoint-v1'),), relation='fixture', source='fixture')
    promoted = stack('exit', (Closed(zero, 'exit-heading-v1'),), relation='fixture', source='fixture')
    assert promoted.exit_heading == zero.exit_heading
    assert archive_labels(promoted) == ('A', 'B')


def test_complete_graph_and_mutation_controls():
    word = make('word')
    parent = stack('repeated', (Closed(word, 'exit-heading-v1'),) * 2, relation='pair', source='fixture')
    packet = json.loads(json.dumps(export_graph(parent)))
    rebuilt = replay_graph(packet)
    assert rebuilt.participants[0].interior is rebuilt.participants[1].interior
    assert archive_labels(rebuilt) == tuple('wordword')
    mutants = []
    for mutate in (
        lambda x: x.pop('root_space'),
        lambda x: x.update(root_space=[False, True]),
        lambda x: x['nodes'].pop(0),
        lambda x: x['nodes'].append(x['nodes'][0]),
        lambda x: x['nodes'][-1]['construction']['participants'][0].update(interior=x['root']),
        lambda x: x['nodes'][-1]['construction']['participants'].pop(),
        lambda x: x['nodes'][-1]['construction'].update(radius=[2, 2]),
        lambda x: x['nodes'][-1]['construction']['participants'][0].update(bearing='root-endpoint-v1'),
        lambda x: x['carriers'][0]['identities'].reverse(),
    ):
        bad = deepcopy(packet)
        mutate(bad)
        mutants.append(bad)
    for bad in mutants:
        with pytest.raises(ValueError):
            replay_graph(bad)
    view = export_view(parent)
    for mutate in (
        lambda x: x['rows'][1].update(origin=x['rows'][0]['origin']),
        lambda x: x['rows'][0]['point'][0].update(coefficient=[1, 1]),
        lambda x: x['space'].update(turn=[False, True]),
    ):
        bad = deepcopy(view)
        mutate(bad)
        with pytest.raises(ValueError):
            replay_view(bad)


def test_deep_closure_and_display_underflow():
    obj = make('A')
    for i in range(1100):
        obj = stack(str(i), (Closed(obj, 'exit-heading-v1'),), relation='nested', source='fixture')
    assert archive_labels(obj) == ('A',)
    assert archive_labels(replay_graph(export_graph(obj))) == ('A',)
    endpoint_nested = make('AB', Carrier(tuple('ABCD'), 'quarter-turn-fixture'))
    for i in range(1100):
        endpoint_nested = stack(str(i), (Closed(endpoint_nested, 'root-endpoint-v1'),), relation='nested', source='fixture')
    assert archive_labels(replay_graph(export_graph(endpoint_nested))) == ('A', 'B')
    assert abs(display(endpoint_nested.endpoint)) > 0
    primitive = make('A', Carrier(('A', 'B'), 'half-turn-fixture'))
    joined = primitive
    for i in range(1100):
        joined = join(str(i), joined, primitive, relation='join', source='fixture')
    assert archive_labels(replay_graph(export_graph(joined))) == ('A',) * 1101
    assert display(joined.endpoint) == complex(1101 / 2, 0)
    parent = stack('joined-parent', (Closed(joined, 'root-endpoint-v1'),), relation='fixture', source='fixture')
    assert display(parent.endpoint) == complex(.5, 0)
    deep = make('l' * 1076)
    assert deep.rays[0].radius == F(1, 1 << 1076)
    assert deep.depth(0) == 1076
    with pytest.raises(ArithmeticError, match='DISPLAY_RANGE'):
        display(deep.rays[0].vector)
    tiny_turn = Point(((Direction(), F(1)), (Direction(F(1, 1 << 1076)), F(-1))))
    with pytest.raises(ArithmeticError, match='DISPLAY_RANGE'):
        display(tiny_turn)


def test_invalid_inputs_and_chain_mutants():
    word = make('ll')
    carrier = word.participants[0].carrier
    for invalid in ((), list(word.participants), (Closed,), (object(),)):
        with pytest.raises((ValueError, TypeError)):
            stack('bad', invalid, relation='fixture', source='fixture')
    for invalid in (True, 1.0, 0, -1):
        with pytest.raises(ValueError):
            stack('bad', word.participants, relation='fixture', source='fixture', radius=invalid)
    for invalid in (True, 1.5, -1):
        with pytest.raises(ValueError):
            word.depth(invalid)
    rows = attached_view(word.rays)
    with pytest.raises(ValueError, match='ATTACHMENT_CHAIN_MISMATCH'):
        recover_common((rows[0], (Point(), rows[1][1])))
    reset = (word.rays[0], Ray(word.rays[1].radius, word.rays[0].heading))
    assert attached_view(reset) != rows


def test_unicode_scalar_disc_depth_and_graph_replay():
    from ucns.attachment_stack import Scalar, stack, Closed
    from ucns.attachment_codec import export_graph, replay_graph

    text = 'ëe\u0308\U00010348'
    word = stack('word', tuple(map(Scalar, text)), relation='word', source='fixture')
    assert [p.turn for p in word.participants] == list(map(unicode_scalar_turn, text))
    assert [ray.radius for ray in word.rays] == [F(1, n) for n in (16, 8, 4, 2)]
    parent = stack('pair', (Closed(word, 'root-endpoint-v1'),) * 2,
                   relation='sequence', source='fixture')
    packet = export_graph(parent)
    assert packet['carriers'] == []
    restored = replay_graph(packet)
    assert restored.participants[0].interior is restored.participants[1].interior
    assert ''.join(restored.recover()) == text * 2
    assert archive_receipt(restored) == archive_receipt(parent)
    packet['nodes'][0]['construction']['participants'][0]['identity'] = 'e'
    with pytest.raises(ValueError):
        replay_graph(packet)
    with pytest.raises(ValueError):
        Scalar('\ud800')


def test_exit_heading_preserves_child_geometry():
    carrier = Carrier(tuple('ABCD'), 'quarter-turn-fixture')
    ab = make('AB', carrier)
    ba = make('BA', carrier)
    assert ab.exit_heading == ba.exit_heading
    assert ab.history != ba.history
    assert archive_receipt(ab) != archive_receipt(ba)
    left = stack('parent', (Closed(ab, 'exit-heading-v1'),), relation='fixture', source='fixture')
    right = stack('parent', (Closed(ba, 'exit-heading-v1'),), relation='fixture', source='fixture')
    assert left.rays != right.rays
    assert left.endpoint != right.endpoint
    assert replay_graph(export_graph(left)).rays == left.rays
    assert replay_graph(export_graph(right)).rays == right.rays



def test_graph_replay_accepts_reordered_nodes():
    word = make('word')
    parent = stack('repeated', (Closed(word, 'root-endpoint-v1'),) * 2, relation='pair', source='fixture')
    packet = export_graph(parent)
    reordered = deepcopy(packet)
    reordered['nodes'] = list(reversed(reordered['nodes']))
    body = {key: reordered[key] for key in ('schema', 'root', 'root_space', 'carriers', 'nodes')}
    reordered['receipt'] = _digest(body)
    rebuilt = replay_graph(reordered)
    assert rebuilt.rays == parent.rays
    assert archive_labels(rebuilt) == archive_labels(parent)
    assert archive_receipt(rebuilt) == archive_receipt(parent)



def test_scalar_turn_inverse_roundtrip_and_surrogate_hole():
    samples = ('\x00', ' ', 'A', 'ë', '\u0308', '\U00010348', chr(0xD7FF), chr(0xE000), chr(0x10FFFF))
    for character in samples:
        assert scalar_from_turn(unicode_scalar_turn(character)) == character
    hole = F((0xD800 - SPACE_SCALAR) % UNICODE_SCALAR_MODULUS, UNICODE_SCALAR_MODULUS)
    with pytest.raises(ValueError, match='surrogate'):
        scalar_from_turn(hole)
    with pytest.raises(ValueError, match='scalar-bearing turn'):
        scalar_from_turn(F(1, 3))


def test_equivalent_independent_children_produce_equivalent_parent_geometry():
    for policy in POLICIES:
        first = stack('s', (Scalar('s'),), relation='word', source='src:a')
        second = stack('s', (Scalar('s'),), relation='word', source='src:b')
        assert first.rays == second.rays
        assert first.endpoint == second.endpoint
        left = stack('parent', (Closed(first, policy),), relation='fixture', source='fixture')
        right = stack('parent', (Closed(second, policy),), relation='fixture', source='fixture')
        assert left.rays == right.rays
        assert left.endpoint == right.endpoint
        assert replay_graph(export_graph(left)).rays == left.rays
        assert replay_graph(export_graph(right)).rays == right.rays


def test_geometric_operands():
    for policy in POLICIES:
        def promoted(name, relation, source, text):
            child = stack(name, tuple(map(Scalar, text)), relation=relation, source=source)
            return stack('parent', (Closed(child, policy),), relation='pair', source='fixture')

        a = promoted('first', 'one', 'a', 'st')
        for b in (promoted('other', 'one', 'a', 'st'), promoted('first', 'two', 'a', 'st'),
                  promoted('first', 'one', 'b', 'st')):
            assert a.rays == b.rays and a.endpoint == b.endpoint
            assert a.endpoint.record() == b.endpoint.record()
            assert a.exit_heading.compose(b.exit_heading.inverse()) == Direction()
            assert a.endpoint - b.endpoint == Point()
        assert a.endpoint != promoted('first', 'one', 'a', 'ss').endpoint
        # Renaming the same angular registry must not change the geometry either.
        ab = make('AB', Carrier(tuple('ABCD'), 'a'))
        xy = make('XY', Carrier(tuple('XYZW'), 'b'))
        assert Closed(ab, policy).direction == Closed(xy, policy).direction


def test_no_receipt_dependency(monkeypatch):
    from ucns import attachment_stack as geometry, attachment_codec as archive, ordinal_affixiation

    def forbidden(*args, **kwargs):
        pytest.fail('nongeometric evidence consulted')

    for module in (geometry, archive, ordinal_affixiation):
        monkeypatch.setattr(module, '_digest', forbidden, raising=False)
    for name in ('export_graph', 'replay_graph', '_replay_graph', 'export_view', 'replay_view',
                 'archive_labels', 'archive_receipt'):
        monkeypatch.setattr(archive, name, forbidden)
    for cls in (geometry.DiskStack, geometry.AttachmentJoin, geometry.GeometricHistory):
        assert not hasattr(cls, 'receipt')
        monkeypatch.setattr(cls, 'receipt', property(forbidden), raising=False)
    word = stack(participants=(Scalar('s'), Scalar('t')))
    assert word.recover() == ('s', 't')
    # Historical registry admission also has no reason to hash labels.
    registered = make('AB', Carrier(tuple('ABCD'), 'public'))
    assert registered.endpoint == Point(((Direction(), F(1, 4)), (Direction(F(1, 4)), F(1, 2))))
    joined = join(left=word, right=word)
    assert joined.recover() == tuple('stst')
    for original in (word, joined):
        motion = original.history
        assert motion.recover() == original.recover()
        assert motion.endpoint == original.endpoint
        assert motion.record() == original.record()
    for policy in POLICIES:
        pair = stack(participants=(Closed(word, policy), Closed(word, policy)))
        assert pair.recover() == tuple('stst')
        assert pair.endpoint.record() and display(pair.endpoint) != 0
        assert recover_common(attached_view(common_view(pair))) == pair.rays
        assert pair.exit_heading.compose(pair.exit_heading.inverse()) == Direction()
        assert not hasattr(pair.exit_heading, 'supports')


def test_coincident_bearings():
    child = stack('child', (Scalar('s'),), source='a', relation='word')
    root, terminal = (Closed(child, policy).direction for policy in POLICIES)
    assert child.rays[0].radius == F(1, 2)
    assert root == terminal == Direction(F(83, 1114112))
    assert root.record() == terminal.record()
    assert root.compose(terminal.inverse()) == Direction()


def test_stripped_direct_displacements():
    from ucns.attachment_stack import recover_scalar_rays
    for text in ('s', 'ss', 'st', 'ts', '  ', ' s', 's ', '\x00\U0010ffff', 'e\u0308'):
        word = stack(participants=tuple(map(Scalar, text)), radius=F(7, 3))
        object.__setattr__(word, 'participants', ())
        assert word.recover() == tuple(text)
        assert recover_scalar_rays(tuple(reversed(word.rays))) == tuple(text)
        rotated = tuple(Ray(r.radius, Direction(F(3, 7)).compose(r.heading)) for r in word.rays)
        assert recover_scalar_rays(rotated, space=Direction(F(3, 7))) == tuple(text)


def test_scalar_projection_rejects_invalid_rays():
    from ucns.attachment_stack import recover_scalar_rays
    ray = Ray(1, Direction())
    for bad in ((), (ray, ray), (ray, Ray(3, Direction())), (Ray(1, Direction(F(1, 3))),)):
        with pytest.raises(ValueError):
            recover_scalar_rays(bad)


def test_unreduced_motion_without_input_records():
    # The sum's final point alone cannot distinguish these paths. Do not
    # infer that an empty input list means the remaining rays are scalar.
    for text in ('st', 'ts', 'ss', ' a', 'a ', '  ', ' ' + chr(0x88020)):
        child = stack(participants=tuple(map(Scalar, text)), radius=3)
        for policy in POLICIES:
            parent = stack(participants=(Closed(child, policy),), radius=5)
            expected = child.additive_resultant.scaled(5)
            object.__setattr__(parent, 'participants', ())
            assert parent.recover() == tuple(text)
            assert parent.additive_resultant == expected
            path = parent.additive_path
            assert tuple(r.radius for r in path) == (15, 15)
            assert tuple(r.heading.turn for r in path) == tuple(map(unicode_scalar_turn, text))
            assert recover_common(attached_view(path)) == path
            # Removing a displacement must change the actual sum and its projection.
            object.__setattr__(parent, 'additive_path', path[1:])
            assert parent.additive_resultant != expected
            assert parent.recover() == (text[1],)


def test_unlabeled_history():
    from dataclasses import fields, is_dataclass

    def geometry_only(x):
        if type(x) in (int, F) or x is None:
            return
        if isinstance(x, tuple):
            for value in x:
                geometry_only(value)
            return
        assert is_dataclass(x) and not isinstance(x, (Closed, Scalar, Participant))
        assert not hasattr(type(x), 'receipt')
        for f in fields(x):
            assert f.name not in ('identity', 'source', 'relation', 'participants', 'left', 'right', 'supports')
            geometry_only(getattr(x, f.name))

    child = stack('st', tuple(map(Scalar, 'st')), relation='word', source='outside')
    for policy in POLICIES:
        parent = stack(participants=(Closed(child, policy),))
        history = parent.history
        geometry_only(history)
        # Further composition must work after removing the entire source wrapper.
        from ucns.attachment_stack import GeometricHistory
        independent = GeometricHistory.stack((Closed(child.history, policy),))
        assert history == independent and history.record() == independent.record()
        assert history.recover() == ('s', 't')
        assert parent.history.endpoint == parent.endpoint
        assert parent.history.additive_resultant == parent.additive_resultant
        geometry_only(join(left=child, right=parent).history)
    # Relabeling a registry cannot change the history or supply a scalar.
    ab = make('AB', Carrier(tuple('ABCD'), 'outside'))
    xy = make('XY', Carrier(tuple('XYZW'), 'other'))
    geometry_only(ab.history)
    assert ab.history == xy.history
    with pytest.raises(ValueError, match='SCALAR'):
        ab.history.recover()
    assert 'receipt' not in vars(type(ab.history))
    for item in (ab, xy, stack(participants=ab.participants), join(left=ab, right=xy)):
        with pytest.raises(ValueError, match='SCALAR'):
            item.recover()


def test_projection_collision():
    # Negative control only: the lossy projection MUST NOT certify a full inverse.
    for text in ('st', 'ts', 'ss', '  '):
        direct = stack(participants=tuple(map(Scalar, text)))
        singletons = tuple(stack(participants=(Scalar(c),)) for c in text)
        for policy in POLICIES:
            nested = stack(participants=tuple(Closed(c, policy) for c in singletons))
            assert direct.rays == nested.rays
            assert direct.additive_path == nested.additive_path
            assert direct.additive_resultant == nested.additive_resultant
            assert direct.endpoint == nested.endpoint
            assert direct.recover() == nested.recover() == tuple(text)
            assert all(isinstance(c, Closed) for c in nested.participants)
            assert all(isinstance(c, Scalar) for c in direct.participants)
# ratios: loc_comments=464:183 imports_exports=19:25 calls_definitions=312:29
