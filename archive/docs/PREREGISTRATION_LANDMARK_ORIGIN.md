# Landmark-relative native origin protocol v1

Decision: determine when supplied landmark geometry supports an exact,
coordinate-covariant origin attachment, and when symmetry obstructs one.
This is a UCNS candidate comparison, not a canon-selection event. Freeze this
file before implementation evaluation; record outcomes separately.

## Authority and domain boundary

Base UCNS: `b93c23eb5ed717a325302cf636fef445bd1a08f4`.
Skill-lib discipline: `537cc3954b9ce4f660d46694b1e704a3ae9a5684`.
METAPAT consultation: current main observed as
`510e0171f4ecc6d1889e66bb66a8734c49c3b1fa`, `metapat-canon-v2`, digest
`fd177e4f3d545005048d6352fbf6753a2f06e471231edd5fa8030b8bd1a1b14a`.
Canon/catalog/source validation passed. Chapter Zero, axioms, postulates,
domain restraint, theorems, and theories distinguish a configuration, its
transformation, and domain evidence. They do not choose a UCNS gap rule.

Provisional term `ucns.candidate.landmark_relative_origin`: an ambient native
point derived from a supplied finite unlabelled landmark set and an explicitly
named gap rule. Scope is rational two-turn geometry only. The term is not
intrinsic Structural Null, a universally selected UCNS origin, a temporal
first event, a lexical function, or a METAPAT root claim. No existing term or
canon is superseded. Root, semantic, physical, measurement, and proof-status
transfer are excluded. Canon authority and future ratification remain UCNS's.

## Frozen candidate set

Let native complete coordinate be `u=q+b` modulo 2, with b the existing
reversed-frame bit. Input is a nonempty finite tuple of distinct native states.
It represents an unlabelled geometric set: input order is deliberately not
identity-bearing, and coordinate sorting is canonical storage only. Duplicate
states, mutable collections, and malformed types are rejected, not deduplicated.

Sort coordinates `p_0 < ... < p_(n-1)` in [0,2). Consecutive cyclic empty arcs
have lengths `p_(i+1)-p_i`, with wrap endpoint `p_0+2`. For a singleton the
only gap is length 2. Arc midpoint is `p_i+length/2` modulo 2, including arcs
longer than 1; it is not the midpoint of the shorter chord.

Compare two policies with identical input information and no default:

- SHORTEST_GAP: retain midpoints of every gap of minimum length.
- LONGEST_GAP: retain midpoints of every gap of maximum length.

Retain all ties as an unordered geometric set, canonically sorted only for
storage. Only a unique midpoint permits an ambient attachment. The intrinsic
null argument must be the existing singleton by identity. No tied case may
fall back to the first sorted point, positive frame, prior origin, or another
policy. Retain both policies; uniqueness under one does not ratify that policy.

Compute the full rotational stabilizer by testing every shift `p-p_0 mod 2`
against the entire input set. Any nonzero stabilizing translation obstructs a
singleton rotation-equivariant selector on this input. A trivial stabilizer
does not make either gap extremum unique. A tie alone is not a proof that
every geometric origin rule is impossible. Reflection symmetry must not be
mistaken for a nonzero rotation.

The construction should commute with each explicit isometry
`u -> sign*u+offset mod 2`, sign in {-1,+1}, offset exact integer or Fraction.
Input and output sets transform; coordinate-sorted tuple order need not.
This is covariance under changes of coordinates, not invariance of the
selected coordinate while landmarks physically move.

## Falsifiers and complete finite scope

Before evaluating outcomes, retain these controls:

1. All 501 nonempty subsets of uniform native grids of sizes 2 through 8,
   both policies, every grid rotation and reflection. Independent integer
   gap/stabilizer oracle must match exact results; no imported production gap
   function may supply the expected values.
2. Singleton and seam-crossing gaps; both native frames; required arguments;
   malformed input types; duplicate complete states; immutable records and
   detached JSON-compatible output. Reject bool/float policies and motions.
3. Additional rational isometries with offsets -7/3, -1/7, 0, 1/7, 7/3 for
   both signs on the two asymmetric controls below.
4. Control `{0,1/4,3/4}`: shortest and longest gaps are each unique and their
   midpoints differ. Any policy silently replacing the other is falsified.
5. Control `{0,3/4,3/2}`: longest gap ties despite trivial rotational stabilizer,
   while shortest gap is unique. A tie is not universal impossibility.
6. Full two-frame lifts of regular visible traces with moduli 2..17 and 157:
   all 2*m native gaps tie and deck translation +1 stabilizes the input.
   The number 157 is a regular-grid control, not an identification with Public
   Gonol. Nonuniform full fibers must also retain the +1 obstruction.
7. Conditional attachment advances covariantly with input geometry and never
   changes intrinsic null. No attachment is returned when a policy ties.

Use algebraic arguments with explicit hypotheses for all-rational statements.
Finite coverage alone is not formal proof. Existing wave phases and seed void
labels do not supply an independent origin law: the wave coordinate uses a
chosen phase convention; seed serialization explicitly does not promote its
void to Structural Null. No fabricated bridge from those labels is allowed.

## Action size, branches, and verification

Minimal decisive action: compare both policies and exact symmetry obstructions
on the declared controls. Positive unique result: retain a conditional
attachment with its complete geometric input and explicit policy. Negative
symmetry witness: retain the obstruction and no attachment. Unresolved tie
with no rotational obstruction: retain alternatives and stop this selector.
No outcome permits automatic universal selection or dependent traversal.

Maximal coherent closure here: one opt-in module, its declared tests,
algebraic arguments, and outcome/usage document. Excluded: root/canon changes,
inventing a privileged upstream landmark source, recursive traversal, EDCM,
EPAC, external publication, merge, release, or stack repin.

File plan: create `src/ucns/native_landmark_origin_candidate.py`,
`tests/test_native_landmark_origin_candidate.py`, and
`docs/LANDMARK_ORIGIN_OUTCOME.md`. Source owns MODULE_BUILD/CONTRACTS/DOCS;
tests own CHECKS; both Python files receive source-computed ratios. Reuse the
existing native law and ambient attachment record. Risks are hidden frame
selection, source-order bias, conflating ties with impossibility, and giving a
chosen rule canon authority. Rollback removes this opt-in layer only.

Resource preflight: two CPUs, 6.4 GiB available memory, 17 GiB free disk;
the preceding full 160-test suite completed in 330.42 seconds on this host.
The finite rational checks fit the host. Time/compute medium, human attention
low, money low, coordination low, operational risk low. No arbitrary scientific
timeout or expensive frozen P7/P5 replay. Natural completion is all witnesses
and the full suite, contract graph, build, Twine, and archive-content gate.

Loop: this user turn triggers the work in a separate research branch; the
protocol and outcome preserve memory; skill-lib supplies discipline; a
separate read-only checker reviews the mathematics and implementation.
No recurring automation or remote write is provisioned. Stop before a missing
upstream landmark/selection law; do not keep adding selectors by momentum.

Usage: run `.venv/bin/python -m pytest tests/test_native_landmark_origin_candidate.py`,
then the repository's complete geometry/package gates. Review this frozen
protocol and the separate outcome before using any candidate.
