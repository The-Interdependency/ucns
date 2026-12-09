# Native origin and wave candidate outcome

Standing: proposed, opt-in UCNS geometry. This is the first bounded layer of the
maximal audit roadmap, not a completed maximal program or a canon amendment.
The frozen protocol is [PREREGISTRATION_NATIVE_ORIGIN_WAVE.md](PREREGISTRATION_NATIVE_ORIGIN_WAVE.md),
committed as `8a93c8f4dc28c1b9fef6660dfb420aaf8018a927` before implementation.
Its SHA-256 is `1b56d5a0b26dde838bfa1994312d87bbfd7c09715db00a14d01201a799001719`.
Authority identities and non-transfer boundaries are recorded there.

## Findings

The new ambient record separates intrinsic null, caller-supplied visible
pointing, and optional frame selection. It does not resolve geometric origin
derivation. The native character family represents both deck-even and
deck-odd phases exactly. An existing visible harmonic has a deck-even lift
over both complete frames without requiring a null attachment.

| Explicit candidate at phase q | One-turn action | Two-turn action | Half-turn action |
| --- | --- | --- | --- |
| Both-frame fiber | Exchanges points; set unchanged | Each point restored | Visible pointing moves |
| Positive singleton | Becomes reversed singleton | Restored | Visible pointing moves |
| Reversed singleton | Becomes positive singleton | Restored | Visible pointing moves |

All three require a supplied q. The two singleton models additionally choose
a frame. A fiber removes frame choice, not visible-point choice. None supplies
a translation-invariant origin. The record has structure and is not itself
Structural Null. Existing intrinsic null and legacy origin APIs are unchanged.

## Algebraic arguments and limits

These are arguments within the declared rational two-turn model, not formal
proof-checker receipts or facts about all possible UCNS constructions.

Write `u=q+b` modulo 2, where `b=0` for positive and `b=1` for reversed frame.
Existing native motion is `T_delta(u)=u+delta` modulo 2. Thus `T_1` exchanges
the two lifts over q, while `T_2` fixes each. Projection is reduction modulo 1.
Translation by 1/2 moves every projected point: equality would require
`1/2=0` modulo 1. Consequently no pointed target can be invariant under the
full rational translation group. This does not exclude a chosen point under
extra data or a smaller stabilizer group. Earlier stack-local pointed-torsor
research already states this conditional symmetry obstruction; the present
contribution is an explicit current-native candidate and executable replay,
not a claim to originate that obstruction.

The phase `chi_k(u)=k*u/2` modulo 1 is well defined for integer k: replacing
u by u+2 changes it by the integer k. Translation changes its phase by
`k*delta/2`. Deck translation changes it by `k/2`, hence it descends to a
single scalar phase on the visible circle exactly when k is even. For k=2*n
that phase is `n*q` modulo 1. Equality of character values does not imply
equality of complete states, including for nonzero even modes.

Explicit covering `F_d(u)=d*u` modulo 2 is well defined for positive integer d.
It obeys `chi_k(F_d(u))=chi_(k*d)(u)` and `F_e(F_d(u))=F_(e*d)(u)`.
The deck law is `F_d(T_1(u))=T_d(F_d(u))`, not unconditionally `T_1(F_d(u))`.
Even degrees identify the two lifts over q; odd degrees keep them distinct.
Pullback may therefore change an odd mode into an even mode. This is exact
phase geometry, not a physical PDE, speed, boundary condition, or dynamics
selection.

### Mod-9 witness clarification

The frozen protocol's phase-1/9 statement omitted the source frame. Its
distinguishing witness uses the positive frame: degree 2 produces u=2/9;
degree 11 produces u=11/9, with equal visible phase and opposite frames.
The universal reading is false and is explicitly rejected: from the reversed
state u=10/9, both degrees produce u=2/9 modulo 2. The protocol is retained
unchanged; this qualification is an outcome, not a retroactive falsifier edit.

For source residue r and frame bit b, output difference in complete coordinate
is `9*(r/9+b)=r+9*b` modulo 2. Outputs coincide exactly when that integer is
even. Tests enumerate all residues 0 through 8, both frames, and modes -5
through 5. On the existing nonzero 16-state carrier, eight complete outputs
agree between degrees and eight differ. The visible action is the same
permutation, but degree 2 collapses each two-lift fiber: native finite
bijectivity cannot be inferred from visible bijectivity.

## Reproduce and use

Use a host Python 3.10 or newer and the system MPFR library required by the
existing repository. This host exposes `python3`, not `python`.

```bash
uv sync --locked --python python3 --extra test --extra build
.venv/bin/python -m pytest tests/test_native_origin_candidate.py tests/test_native_wave_candidate.py
.venv/bin/python -m pytest
.venv/bin/python tools/verify_skill_lib_contracts.py .
.venv/bin/python -m build
.venv/bin/python -m twine check dist/*
.venv/bin/python tools/verify_distributions.py . dist
```

```python
from fractions import Fraction
from ucns.carrier import STRUCTURAL_NULL
from ucns.direct_mobius import NativeMobiusFrame
from ucns.native_origin_candidate import NativeOriginAttachmentCandidate
from ucns.native_wave_candidate import NativeWaveMode, native_covering_state

# Explicitly retain both lifts at a supplied point. None is a deliberate option.
relation = NativeOriginAttachmentCandidate(STRUCTURAL_NULL, Fraction(1, 9), None)
assert len(relation.native_lifts) == 2
assert relation.advance(1) == relation
positive, reversed_state = relation.native_lifts
assert positive.frame is NativeMobiusFrame.POSITIVE
assert NativeWaveMode(1).phase_at(positive) != NativeWaveMode(1).phase_at(reversed_state)
assert native_covering_state(positive, 2) != native_covering_state(positive, 11)
```

Imports are deliberately module-qualified; the public facade and existing
geometry APIs are not replaced. Source MODULE_BUILD/CONTRACTS and test CHECKS
declare the bounded evidence graph. DOCS entries link this document; no new
repository-wide documentation runner is claimed.

## Verification record

The ten new focused tests initially passed. They include all 96 distinct
origin phases of denominator at most 17, all three options and seven
displacements (2,016 record-motion comparisons), and all 42 distinct wave
phases of denominator at most 11 with both frames and modes -5 through 5.
Additional tests cover the seven degrees, deck parity, degree composition,
visible trace lifts, invalid direct inputs, immutability, and candidate output.
Finite enumeration does not alone prove the all-rational arguments above.

The full suite passed: **160 tests, 330.42 seconds**, Python 3.12.3 on this host.
An extracted source distribution passed 16 focused candidate, contract, and
archive tests in 5.28 seconds; import provenance was checked against the
extracted tree. A separately extracted wheel passed the native candidate
example with its import path verified. These are not additional platform or
physical-validation claims.

The source contract graph, locked dependency resolution, nine vendored-skill
drift checks, all four new source/test ratio seals, compile checks, build,
Twine, and exact archive-content gate passed. The two DOCS records were parsed
with the canonical parser and their required fields and targets checked;
this is a targeted check, not a repository-wide DOCS runner.

The independent read-only checker found no implementation defect and passed
the ten focused tests. It additionally reported 2,016 origin-motion checks,
45,276 wave-grid checks, parity/composition tests, and invalid-input and nested
immutability checks. Its frame-ambiguity finding is retained above. The main
tests now explicitly reject a distinct but identical-looking null instance.
Independent replay counts are checker observations, not extra retained pytest
cases or formal proof certificates.

Task-local JUnit and boundary receipts live outside repository source in
`ucns-audit-evidence-20260911`; publication/research handoff records bind their
digests to the final commit. Generated packages and personal usage state are
not committed.

## Consulted stack research

These are read-only, stack-local inputs, not current UCNS canon. The observed
base is UCNS `1975fe70cf4e0826a8020c2da3047569e277af64`.

| File under stack research/ucns | Observed SHA-256 |
| --- | --- |
| docs/pointed-torsor-origin-attachment-canon-amendment-draft-v0.md | `b3fe4b6ef3b4dd727e76c2433b331e756a339c006d0ee034b8bbe6c55f947b75` |
| docs/origin-attachment-basepoint-symmetry-v0.md | `d6a546354adf00b4626c3f4102dd6f82be9d4c88d800d26193a7813799610aab` |
| BASE.json | `0217e64533bcff29705222c563384fb957d671c37ca3ed24ecc437fc990ebed7` |

The old research's ratified/open-PR wording is not imported. UCNS PR #220
merged with candidate-only wording and an explicit representation conflict.
No dirty research file, stack manifest, or pinned library was edited.

## Minimal and maximal next steps

Minimal: review the already-published maintenance PRs (UCNS #226, skill-lib
#94). Their remote CI passed; no merge, release, deployment, or stack repin
was performed. Review this separately scoped research candidate before any
consumer adopts it.

Maximal: decide whether geometry supplies additional symmetry-breaking data
and, if so, specify the attachment and its falsifiers before implementing
dependent recursive traversal. Compare rival constructions under the same
protocol; preserve failed and unresolved alternatives. Only then build and
test recursive scale, exact function composition, and further boundary lifts.
Any ratification, METAPAT claim, EDCM measurement, or EPAC physical use needs
its own owning-domain evidence. Coherence and executable exactness do not
transfer those statuses.

Later branches of the maximal audit remain separate: evaluate existing
standing-wave drafts under their own falsifiers; specify circle/epicycle/disk/
sphere and recursive-scale laws; replay expensive frozen P7/P5 protocols with
adequate resources; strengthen numerical/platform and formal evidence; recover
the exact cited source attachment and confirm redistribution standing before
release. Missing source bytes must not be replaced with an invented text.

`hmmm`: geometry-derived origin; selected native frame or odd sector;
owner ratification; recursive traversal; general formal verification;
physical interpretation. Under full translation symmetry the pointed-origin
obstruction above is a conditional negative result, not a missing default to
fill in code.

## Work-loop record

Discover: pinned UCNS and current METAPAT source with distinct authorities.
Plan: freeze the protocol before writing candidate modules. Execute: add only
opt-in geometry and its tests. Verify: separate read-only checker plus exact
replay, repository tests, contracts, and distributions. Iterate: preserve
counterexamples and fix implementation errors, without rewriting outcomes as
preregistered predictions. Stop before an unprovided selection law.

Isolation is a separate owning UCNS clone. Skills provide evidence discipline;
GitHub is the publication connector, not canon authority. The current turn
triggers the bounded checks; no recurring automation was provisioned. The
frozen protocol and this document are memory. A separate checker examines
mathematics and implementation without editing. Rollback removes these two
candidate modules and their tests/documents; there is no migration.
