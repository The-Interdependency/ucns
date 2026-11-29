"""Evidence for the opt-in projection continuation, not exterior band lifts.

Run: python -m pytest tests/test_mobius_seed_projection.py
"""

# === CHECKS ===
# id: check_mobius_seed_projection_retains_exact_seed_chart
#   proves: mobius_seed_projection_retains_exact_seed_chart
#   call: self::test_exact_seed_chart_and_structural_relations
#   requires: python3
#   timeout: 5
#   mutates: none
#   cleanup: none
#
# id: check_mobius_seed_projection_translated_steps_are_exact_and_reversible
#   proves: mobius_seed_projection_translated_steps_are_exact_and_reversible
#   call: self::test_outward_path_and_lazy_continuation
#   requires: python3
#   timeout: 5
#   mutates: none
#   cleanup: none
#
# id: check_mobius_seed_projection_invalid_path
#   proves: mobius_seed_projection_identity_and_path_fail_closed
#   call: self::test_invalid_identity_and_nonadjacent_step_fail_closed
#   requires: python3
#   timeout: 5
#   mutates: none
#   cleanup: none
#
# id: check_mobius_seed_projection_fresh_process
#   proves: mobius_seed_projection_identity_and_path_fail_closed
#   call: self::test_fresh_process_replay
#   requires: python3
#   timeout: 15
#   mutates: none
#   cleanup: none
#
# id: check_mobius_seed_projection_preserves_occurrence_and_construction_boundary
#   proves: mobius_seed_projection_preserves_occurrence_and_construction_boundary
#   call: self::test_projection_events_and_construction_remain_distinct
#   requires: python3
#   timeout: 5
#   mutates: none
#   cleanup: none
# === END CHECKS ===

from __future__ import annotations

from fractions import Fraction
import itertools
import json
import subprocess
import sys

import pytest

from ucns.mobius_seed import BandSlot, MobiusSeedError, Qsqrt3, build_mobius_seed_of_life
from ucns.mobius_seed_construction import buildable_slots, initial_construction_state
from ucns.mobius_seed_projection import (
    SeedProjectionEdge,
    SeedProjectionSite,
    replay_seed_projection_path,
    seed_projection_edge,
    seed_projection_neighbors,
    site_for_slot,
    site_from_identity,
)


def test_exact_seed_chart_and_structural_relations() -> None:
    seed = build_mobius_seed_of_life()
    for band in seed.bands:
        assert site_for_slot(band.slot).point == band.center
        assert site_for_slot(band.slot).seed_slot is band.slot
    ledger = {relation.unordered_key: relation.relation_id for relation in seed.structural_relations}
    admitted = set()
    for left, right in itertools.combinations(BandSlot, 2):
        edge = seed_projection_edge(site_for_slot(left), site_for_slot(right))
        pair = frozenset((left, right))
        if pair in ledger:
            assert edge is not None
            assert edge.standing == "seed-structural-vesica"
            assert edge.witness_relation_id == ledger[pair]
            assert seed_projection_edge(edge.destination, edge.source).witness_relation_id == ledger[pair]
            admitted.add(pair)
        else:
            assert edge is None
    assert admitted == set(ledger) and len(admitted) == 12


def test_outward_path_and_lazy_continuation() -> None:
    seed = build_mobius_seed_of_life()
    start = site_for_slot(BandSlot.RING_0)
    first = SeedProjectionSite(2, 0)
    second = SeedProjectionSite(3, 0)
    path = (start, first, second, first, start)
    assert first.seed_slot is None and second.seed_slot is None
    assert first.point.x == Qsqrt3.rational_value(2)
    assert first.point.y == Qsqrt3.rational_value(0)
    assert second.point.x == Qsqrt3.rational_value(3)
    edges = replay_seed_projection_path(site.identity for site in path)
    assert [edge.witness_relation_id for edge in edges] == [
        "STRUCTURAL:CENTER-RING_0", "STRUCTURAL:CENTER-RING_0",
        "STRUCTURAL:CENTER-RING_3", "STRUCTURAL:CENTER-RING_3",
    ]
    assert all(edge.standing == "translated-center-projection-candidate" for edge in edges)
    assert [(edge.source, edge.destination) for edge in edges] == list(zip(path, path[1:]))
    # Previously unenumerated location: the known exact source steps still
    # determine all six neighbors and inverse edges without materializing a map.
    remote = site_from_identity("seed-projection-site-v1:-9001:1234")
    neighbors = seed_projection_neighbors(remote)
    assert len(set(neighbors)) == 6
    for neighbor, band in zip(neighbors, seed.bands[1:]):
        assert neighbor.point - remote.point == band.center - seed.band_by_slot[BandSlot.CENTER].center
        assert neighbor.point.squared_distance_to(remote.point) == Qsqrt3.rational_value(1)
        assert remote in seed_projection_neighbors(neighbor)
        assert seed_projection_edge(remote, neighbor) is not None
        assert seed_projection_edge(neighbor, remote) is not None


def test_invalid_identity_and_nonadjacent_step_fail_closed() -> None:
    with pytest.raises(MobiusSeedError):
        SeedProjectionSite(True, 0)
    with pytest.raises(MobiusSeedError):
        SeedProjectionSite(1, Fraction(2))
    for bad in ("PETAL_0", "NULL", "RING_0", "seed-projection-site-v2:1:0",
                "seed-projection-site-v1:-0:1", "seed-projection-site-v1:+1:0",
                "seed-projection-site-v1:01:0", "seed-projection-site-v1:1.5:0",
                "seed-projection-site-v1:1: 0", "seed-projection-site-v1:1:0:0"):
        with pytest.raises(MobiusSeedError):
            site_from_identity(bad)
    start = site_for_slot(BandSlot.RING_0)
    second = SeedProjectionSite(3, 0)
    assert seed_projection_edge(start, second) is None
    assert seed_projection_edge(start, start) is None
    with pytest.raises(MobiusSeedError):
        SeedProjectionEdge(start, second)
    with pytest.raises(MobiusSeedError):
        replay_seed_projection_path([start.identity, second.identity])
    with pytest.raises(MobiusSeedError):
        replay_seed_projection_path([start.identity, "PETAL_0"])
    with pytest.raises(MobiusSeedError):
        replay_seed_projection_path([])


def test_fresh_process_replay() -> None:
    path = ["seed-projection-site-v1:1:0", "seed-projection-site-v1:2:0",
            "seed-projection-site-v1:3:0", "seed-projection-site-v1:2:0",
            "seed-projection-site-v1:1:0"]
    edges = replay_seed_projection_path(path)
    expected = [[edge.source.identity, edge.destination.identity,
                 edge.witness_relation_id, edge.standing,
                 edge.destination.point.x.exact_text(), edge.destination.point.y.exact_text()]
                for edge in edges]
    result = subprocess.run([sys.executable, "-c", """
import json, sys
from ucns.mobius_seed_projection import replay_seed_projection_path
edges = replay_seed_projection_path(json.loads(sys.argv[1]))
print(json.dumps([[edge.source.identity, edge.destination.identity,
                   edge.witness_relation_id, edge.standing,
                   edge.destination.point.x.exact_text(), edge.destination.point.y.exact_text()]
                  for edge in edges]))
""", json.dumps(path)], check=True, capture_output=True, text=True, timeout=10)
    assert json.loads(result.stdout) == expected


def test_projection_events_and_construction_remain_distinct() -> None:
    seed = build_mobius_seed_of_life()
    historical = seed.node_by_id["PETAL_0"]
    coincident = SeedProjectionSite(1, 1)
    assert coincident.point == historical.point
    assert historical.is_vertex is False
    assert coincident.identity != historical.node_id
    assert coincident.seed_slot is None
    assert site_for_slot(BandSlot.CENTER).point == seed.node_by_id["NULL"].point
    assert site_for_slot(BandSlot.CENTER).identity != seed.node_by_id["NULL"].node_id
    state = initial_construction_state(seed)
    assert state.built == {BandSlot.CENTER}
    assert buildable_slots(state) == tuple(BandSlot)[1:]
    assert len(seed.bands) == len(BandSlot) == 7
