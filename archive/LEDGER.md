# archive/LEDGER.md: files that stay in archive/, and why

One line per file. Status: FAILED (substitution demonstrated), BLOCKED (an import
is not restored), QUESTION (spec unclear; Erin decides), DEFERRED (waits on others).
Ledger IDs (U-n) refer to Recovery's ledger at /workspace/recovery/ledger.md §2.
Probes were run on the baseline worktree at c28141a (2026-12-08).

- `src/ucns/unicode_gonol.py`: FAILED (U-1). It claims glyph gonols with geometry doing the assignment (CANON.md:9-11). Probe: with every bearing forced to 0, `build_unicode_scalar_frame("ëa").recover()` still returns "ëa". Python `str`/codec carries identity and recovery, so the bearing is a label.
- `src/ucns/attachment_stack.py`: FAILED (U-3). The docstring says "GPT generated; context, prompt Erin Spencer". `Point` is a formal sum keyed by turn that only folds antipodes. Probe: 17 glyphs U+0020+j·0x10000 have exact unit vectors summing to 0, but `stack(...).additive_resultant == Point()` is False (17 terms). Its ordinal placement (U-4) is correct, but the file also declares `scalar_disc_stack_addition`, which fails. QUESTION: split the placement part out, or rebuild the sum (exact cyclotomic reduction)?
- `src/ucns/unicode_recursive.py`: FAILED (U-3) and BLOCKED (imports attachment_stack, unicode_gonol). Probe: `unicode_resultant(add_unicode(17 glyph gonols)) == Point()` is False, so the recursive "exact planar vector addition" (CANON.md:142-162) is not computed.
- `src/ucns/attachment_codec.py`: BLOCKED (imports attachment_stack). Not separately audited.
- `src/ucns/public_gonol.py`: FAILED: no reproducing construction (Erin ruling 2026-12-08, settles U-12). It is a literal 157-glyph tuple, a dict index and a hash, with no geometric construction that produces the arrangement. Not to be rebuilt. placement_frame and visible_displacement import it and stay on hold.
- `src/ucns/modular_orbit.py`: QUESTION (U-11). 310 lines by erin.eps.hovel, 24 by Codex 0c8e9fc (record validation). Integer `a*x mod m` does all the work, and the r/m circle turns are an "embedding" attached afterwards (the module calls itself an "instrument"). CANON.md:188-216 calls it "circle geometry". Question: does it count as circle geometry when the residue arithmetic is isomorphic to multiplication on the circle, or must the action be built as a rotation/multiplication of exact circle turns? Standing is unratified candidate either way. Blocks gonal_boundary_trace, lattice_carrier, lifted_displacement, lift_selection, unicursal, visible_displacement.
- `src/ucns/__init__.py`: DEFERRED. The facade imports 23 modules, so it can return only after they are decided, or as a facade trimmed to the restored modules (Erin to choose). Until then, `ucns` is a namespace package: `from ucns.direct_mobius import ...` works, and `from ucns import X` does not.

Batch 2 (2026-12-08):

- `src/ucns/axis_circle.py`: FAILED. It declares a circle position, but identity is `sha256(origin_sha256, N, r, turn)`. Probe: removing `turn` from `_identity_payload` leaves the identity partition of 72 objects unchanged, and 1/2 on N=2 and 2/4 on N=4 have the same turn but different identities. So a hash of integer ordinals carries the identity, and the circle position is a derived label (CANON.md:11 says hashes are not substitutes for geometry). It also `requires: ucns_modular_orbit_geometry` (open question U-11).
- `src/ucns/bit_circle.py`: BLOCKED (imports axis_circle). The docstring says "GPT generated; context, prompt Erin Spencer" (7eb3648). Not separately audited.
- `src/ucns/radius_recursion.py`: QUESTION. docs/displacement-law/PREREGISTRATION.md preregistered r(x) = r0 + d(x), with radius carrying recursive depth (11bc78b). The code's commit (1f9b85d) added a "derived result" section in the same doc that replaces this: radius stays a function of breadth, and each layer is one deck translation. The module's conclusion is a hardcoded string, so the implementer redefined success, and it also conflicts with the Nov 24 ordinal-halving-per-append clarification. Which rule governs?
- `src/ucns/mobius_seed.py`: QUESTION. The code looks like honest exact Q(√3) geometry: pair standing comes from center distance² (1 vesica, 3 secant, 4 tangency). But it `requires` two modules purged from main: `ucns_gonol_relationship_display_v1` (doc b38e77e) and `edcm_native_direct_mobius_candidate` (0d35126, probably superseded by direct_mobius). Its governing doc (MOBIUS_SEED_OF_LIFE_V1.md) was purged in d4bf032, and the Erin-attributed source note exists only on PR branch agent/mobius-seed-of-life-v1, never on main. The 1/12 outer phase increment is an implementation choice the source leaves open. Should I check it against the doc from history plus the PR-only note, and do the purged `requires` still bind?
- `src/ucns/mobius_continuation.py`: QUESTION (depends on mobius_seed). It imports only mobius_certificates and mobius_vesica (both restored), but it builds the twelve Seed-of-Life pair placements, and it hardcodes the seed candidate's phase (1/2) and width from PR #174 head eae0776 (`SEED_CANDIDATE_*` constants) instead of deriving them from mobius_seed. It can't be checked until the seed spec is settled.
- `src/ucns/mobius_global_compatibility.py`: BLOCKED (imports mobius_continuation) and depends on mobius_seed's twelve-pair semantics.
- `src/ucns/mobius_seed_construction.py`: BLOCKED (imports mobius_seed).
- `src/ucns/mobius_seed_projection.py`: BLOCKED (imports mobius_seed).

Batch 3, prime-arity family (2026-12-08):

- `src/ucns/prime_primitives.py`: was FAILED (geometry stored as labels). REBUILT from docs/UCNS_PRIME_PRIMITIVES.md with Erin's approval (2026-12-08) and returned to src/ in 61fe2b8. The archived copy was replaced; the original is at c28141a.
- `src/ucns/prime_phase_lift_data.py`: FAILED: no reproducing construction (Erin ruling 2026-12-08, "reproducibility!"). These are frozen literal turn, residue, generator and float-center ledgers. The turns happen to match the geometry, but residues and generators have no producing construction or spec. Header added by erinepshovel-code in 2914af9. Not to be rebuilt.
- `src/ucns/prime_phase_lift_model.py`: BLOCKED (re-run after the rebuild, 2026-12-08). prime_primitives is restored, but the model imports `P5_CENTERS`, `P7_CENTERS` from prime_phase_lift_data (FAILED). Those centers are exactly reproduced by `prime_primitives.ring_centers`, but using them would mean editing the import, which is a rebuild and not approved.
- `src/ucns/prime_phase_lift.py`: BLOCKED (re-run 2026-12-08). It imports turns, carrier residues and node generators from prime_phase_lift_data (FAILED), plus prime_phase_lift_model (BLOCKED). Probe: all three ledgers can be reproduced from the rebuilt primitives. Turns are node angles about each carrier center. Residues are g^i mod p (g=3 for P7, g=2 for P5). Node generators are g^k, where k counts 1/q-turn rotation steps from the lowest-angle member of the node's rotation orbit; this reproduces all 13+13. But that rule is my inference, not a spec, so I asked Erin.
- `src/ucns/prime_smooth_ribbons.py`: BLOCKED (re-run 2026-12-08). It imports prime_phase_lift_data (FAILED) and prime_phase_lift and its model (BLOCKED).
- `src/ucns/prime_generic_interval_certificate.py`: BLOCKED (imports prime_exact_milnor_alexander and prime_smooth_ribbons). Its mpfr_interval dependency is restored (bde023d).
- `src/ucns/prime_independent_phase_milnor.py`: MOVED to `archive/hmmm/prime_independent_phase_milnor.py` (Erin ruling 2026-12-08). It is a compressed zlib/base64 module that runs a 781-line source on import; see archive/hmmm/README.md. It stays unrestored, and it would be BLOCKED anyway (imports phase_lift, model, ribbons and interval_boundaries).
- `src/ucns/prime_replay_phase_milnor_data.py`: FAILED: no reproducing construction (Erin ruling 2026-12-08). These are frozen receipt numbers whose producing code ("signed research packet") is not in the repo. Not to be rebuilt.
- `src/ucns/prime_replay_phase_milnor_receipt.py`: FAILED: no reproducing construction (Erin ruling 2026-12-08). `validate_receipt` only compares frozen literals with literals. Not to be rebuilt.
- `src/ucns/prime_interval_common.py`: BLOCKED (imports prime_smooth_ribbons).
- `src/ucns/prime_interval_replay.py`: BLOCKED (imports prime_interval_common and prime_smooth_ribbons).
- `src/ucns/prime_boundary_link_invariants.py`: BLOCKED (imports prime_interval_common and prime_smooth_ribbons).
- `src/ucns/prime_generic_diagram.py`: BLOCKED (imports prime_interval_common and prime_smooth_ribbons).
- `src/ucns/prime_milnor_invariants.py`: BLOCKED (imports prime_generic_diagram, prime_interval_common and prime_smooth_ribbons).
- `src/ucns/prime_interval_boundary_links.py`: BLOCKED (imports the interval, diagram, Milnor and ribbon modules).
- `src/ucns/prime_interval_boundaries.py`: BLOCKED (imports prime_smooth_ribbons, prime_interval_replay and prime_boundary_link_invariants). 950 lines were added by erinepshovel-code in de921dc.
- `src/ucns/prime_exact_milnor_alexander.py`: BLOCKED. It imports prime_phase_lift, the model and the ribbons (BLOCKED), plus `P7_SPLIT_TRIPLES` from prime_independent_phase_milnor (in archive/hmmm). 1492 lines were added by erinepshovel-code in de921dc.
- `src/ucns/prime_length4_milnor.py`: BLOCKED (imports prime_exact_milnor_alexander).
- `src/ucns/prime_symbolic_alexander.py`: BLOCKED (imports prime_exact_milnor_alexander).
- `src/ucns/prime_determinantal_grobner.py`: BLOCKED (imports prime_symbolic_alexander).
- `src/ucns/prime_nilpotent_discriminator.py`: BLOCKED (imports prime_exact_milnor_alexander; also needs external GAP/NQ).
