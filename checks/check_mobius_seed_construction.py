"""Spec check for src/ucns/mobius_seed_construction.py (optional Möbius construction).

Declared function: the module's MSDMD CONTRACTS and the PR #218 commit message
(828c0b8, hardened in dbffe84 #219). Both by Erin Spencer
<erin.eps.hovel@gmail.com>; there is no separate doc.
"ConstructionState is a built-slot set over the seven-band Mobius Seed of Life.
The buildable-next rule reads the seed's own structural-vesica relations only:
every ring is buildable from the built center ... no game semantics carried."

On a valid seed, CENTER is always built and connects to every ring, so
"all unbuilt rings" happens to equal the declared rule. To show that the rule
really reads the seed's structural-vesica ledger, the check also runs on a
stand-in seed with the same bands whose CENTER-RING_3 spoke is removed from
the relation ledger. Then RING_3 may be built only from RING_2 or RING_4 (its
structural rims), never from its incidental secant or tangent partners.
"""
from types import SimpleNamespace

MODULE = "mobius_seed_construction"
SPEC = "module CONTRACTS + PR #218/#219 commit messages (828c0b8, dbffe84; erin.eps.hovel@gmail.com)"


def _fails(seed_mod, make, why):
    try:
        make()
    except seed_mod.MobiusSeedError:
        return
    raise AssertionError(why)


def check(m):
    import ucns.mobius_seed as ms  # restored dependency
    B = ms.BandSlot
    R = [getattr(B, f"RING_{i}") for i in range(6)]
    seed = ms.build_mobius_seed_of_life()

    s0 = m.initial_construction_state(seed)
    assert s0.built == frozenset({B.CENTER})
    assert set(m.buildable_slots(s0)) == set(R)
    s = s0
    for slot in (R[3], R[0], R[5], R[1], R[4], R[2]):
        s = m.construct(s, slot)
    assert s.built == frozenset(B) and m.buildable_slots(s) == ()
    _fails(ms, lambda: m.construct(s0, B.CENTER), "rebuilding CENTER accepted")
    _fails(ms, lambda: m.ConstructionState(seed, frozenset({R[0]})), "state without CENTER accepted")
    _fails(ms, lambda: m.ConstructionState(seed, frozenset({B.CENTER, "RING_9"})), "foreign entry accepted")
    _fails(ms, lambda: m.from_built(["RING_1"], seed), "persisted list without CENTER accepted")
    assert m.from_built(["CENTER", "RING_2", "RING_4"], seed).built == frozenset({B.CENTER, R[2], R[4]})
    payload = s0.as_dict()
    assert set(payload) == {"schema_id", "schema_version", "selection_effect", "seed", "built", "buildable"}
    assert payload["selection_effect"] == "none" and payload["built"] == ["CENTER"]

    # the rule reads the structural-vesica ledger: seed with the CENTER-RING_3 spoke removed
    cut = SimpleNamespace(
        bands=seed.bands, schema_id=seed.schema_id, schema_version=seed.schema_version,
        relations=tuple(r for r in seed.relations if r.relation_id != "STRUCTURAL:CENTER-RING_3"),
    )
    c0 = m.ConstructionState(cut, frozenset({B.CENTER}))
    assert set(m.buildable_slots(c0)) == {R[0], R[1], R[2], R[4], R[5]}
    c1 = m.construct(m.construct(c0, R[0]), R[1])  # R0 tangent to R3, R1 secant with R3
    assert R[3] not in m.buildable_slots(c1), "incidental pair treated as buildable adjacency"
    _fails(ms, lambda: m.construct(c1, R[3]), "non-buildable slot accepted")
    c2 = m.construct(c1, R[2])
    assert R[3] in m.buildable_slots(c2)  # via the RING_2-RING_3 structural rim
    _fails(ms, lambda: m.from_built(["CENTER", "RING_3"], cut), "replay accepted an unbuildable order")
    assert m.from_built(["CENTER", "RING_4", "RING_3"], cut).built == frozenset({B.CENTER, R[4], R[3]})


def _all_unbuilt(m):
    m.buildable_slots = lambda state: tuple(
        b.slot for b in state.seed.bands if b.slot not in state.built)


def _any_relation(m):
    def buildable(state):
        out = []
        for r in state.seed.relations:
            for a, b in ((r.left, r.right), (r.right, r.left)):
                if a in state.built and b not in state.built and b not in out:
                    out.append(b)
        return tuple(out)
    m.buildable_slots = buildable


def _no_fail_closed(m):
    m.construct = lambda state, slot: m.ConstructionState(seed=state.seed, built=state.built | {slot})


def _replay_as_set(m):
    import ucns.mobius_seed as ms

    def from_built(slots, seed=None):
        resolved = seed if seed is not None else ms.build_mobius_seed_of_life()
        built = frozenset(s if isinstance(s, ms.BandSlot) else ms.BandSlot(str(s)) for s in slots)
        if ms.BandSlot.CENTER not in built:
            raise ms.MobiusSeedError("persisted construction must include CENTER")
        return m.ConstructionState(resolved, built)
    m.from_built = from_built


SUBSTITUTIONS = {
    "every unbuilt slot buildable (ledger ignored)": _all_unbuilt,
    "adjacency from any pair relation, incidental included": _any_relation,
    "construct without the buildable gate": _no_fail_closed,
    "replay as a bare set (order not rebuilt)": _replay_as_set,
}
