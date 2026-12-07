# Landmark-relative origin attachment

Standing: two retained UCNS candidates, not a universal origin or a canon
amendment. [The frozen protocol](PREREGISTRATION_LANDMARK_ORIGIN.md) was committed
as `d31672a935fe86d0df1b5466c5e0b12c290d8933` before implementation evaluation;
its SHA-256 is `0bf8d32d81da786debd2125865ff6e8d03932893eff3a522c997719e8ab9f5f5`.
It binds the UCNS, skill-lib, and consulted METAPAT identities and exclusions.

## What is now constructed

An origin can be derived **relative to supplied landmark geometry and an
explicit gap rule**, without the caller supplying the output point itself.
The API retains all extremal empty-arc midpoints. A unique midpoint yields
the existing ambient null-to-native-state attachment. Ties yield an explicit
unresolved error; no first-entry or frame fallback is allowed.

This is stronger than merely entering a point in an attachment record, but
weaker than deriving an intrinsic origin of the bare carrier. The landmark
source and choice of rule remain inputs. In particular, supplying complete
landmarks can already supply frame-asymmetric information. This construction
does not manufacture that information from a visible trace.

Let u be the complete native coordinate modulo 2. Exact controls give:

| Landmark coordinates | Shortest-gap midpoint(s) | Longest-gap midpoint(s) | Rotational stabilizer |
| --- | --- | --- | --- |
| 0, 1/4, 3/4 | 1/8 | 11/8 | 0 only |
| 0, 3/4, 3/2 | 7/4 | 3/8 and 9/8 | 0 only |
| 0, 1 | 1/2 and 3/2 | 1/2 and 3/2 | 0 and 1 |

The first row proves that two equally coordinate-covariant policies can yield
different origins from identical information. The second proves a gap tie is
not universal impossibility. The third has an actual symmetry obstruction to
any complete singleton rotation-equivariant choice.

## Conditional mathematical justification

Model: a finite nonempty unlabelled subset P of the rational circle Q/2Z.
Input enumeration is not a marking. An isometry acts by `u -> s*u+a`, with
`s` equal to +1 or -1 and rational a. The metric is the declared two-turn
circle's cyclic arc length, not a physical band embedding or arbitrary
reparameterization. Every following statement is conditional on that model.

**Extremal-gap construction.** Ordered consecutive points partition the circle
into positive empty arcs whose lengths sum to 2. For one point, the sole arc
has length 2. A shortest or longest arc exists. Its midpoint is
`start+length/2 mod 2`; arcs longer than a half-circle still use their own
empty-arc midpoint, not the complementary arc or chord. Distinct gaps have
distinct interior midpoints.

**Coordinate covariance.** Rotations carry consecutive empty arcs to empty
arcs of the same length. A reflection carries the arc from p to q to the arc
from `a-q` to `a-p`, again with the same length, and carries its midpoint to
`a-midpoint`. Hence either full extremal-midpoint set transforms with P under
every declared isometry. If the set has one point, that point is a uniquely
defined, isometry-covariant function of P *for the chosen rule*. A coordinate
change alters its numerical representation, not the underlying construction.
Moving landmarks while holding the coordinates fixed can physically move the
derived point; covariance is not immobility.

**Complete rotational-stabilizer calculation.** Choose any reference point
`p_0` only to enumerate possible symmetries. If translation h preserves P,
then `p_0+h` lies in P. Thus every possible h appears in `{p-p_0: p in P}`
modulo 2. Testing each against the entire set computes all and only the
stabilizing rotations. Enumeration order cannot appoint an origin.

**Obstruction.** Suppose a singleton selector f is rotation-equivariant and a
nonzero h preserves P. Then `f(P)=f(P+h)=f(P)+h mod 2`, impossible for nonzero
h in Q/2Z. Therefore no such selector exists on that input without extra
structure or weakened symmetry requirements. This excludes neither a
set-valued relation nor a different target space. Trivial rotational
stabilizer alone does not prove that either gap policy selects a unique point;
reflection constraints and other rule choices must not be inferred away.

**Visible-fiber consequence.** A full two-frame lift of any visible landmark
set is unchanged by translation +1. That translation swaps frames. Thus no
complete singleton selector can be derived naturally from the unmarked full
fiber alone. This holds for nonuniform as well as regular visible sets. It
does not by itself exclude a visible-phase selector: deck translation acts
trivially on the visible quotient. Pointing and frame selection stay separate.

These are algebraic arguments, not proof-assistant receipts, empirical
validation, or transferred METAPAT theorem status. They justify this model's
conditional construction and obstruction, not every UCNS origin claim.

## Owning-source checks

- `direct_mobius.StructuralNullIdentity` fixes carrier position zero by an
  existing record convention. Its constructor does not derive an independent
  geometric attachment.
- `NativeWaveMode` uses the existing complete coordinate and supplied mode.
  Treating its zero phase as a newly derived universal origin would conceal
  that convention.
- `mobius_seed.MobiusSeedOfLife.as_dict()` describes its void as not a vertex
  and not promoted to Structural Null. A central void does not automatically
  identify one point or frame on the native root loop.
- Existing full visible-trace lifts preserve both native frames. Their
  geometry supplies the obstruction above, not the missing frame choice.

No missing source attachment, special Public Gonol interpretation, semantic
label, or downstream EDCM/EPAC claim was used to fill this gap.

## Comparison and decision

Both SHORTEST_GAP and LONGEST_GAP are `RETAINED_CANDIDATE`. Neither is selected
as a canonical origin policy. They receive identical geometric information,
retain complete native states and all ties, admit exact replay, expose failure,
and require no network/storage permissions. Their costs are finite exact
sorting and symmetry checks; speed does not decide authority. The extra
inputs are the supplied landmark set and explicit rule. Both can be removed
without modifying existing geometry, public facade, null, or canon.

Unique extremum: a conditional attachment is available for that policy.
Nonzero rotational stabilizer: a complete singleton selector is obstructed
under the stated symmetry requirement. Tie with trivial rotational
stabilizer: this policy is inconclusive, not a proof against every selector.
The result does not choose between the two policies by score or familiarity.

## Usage

```python
from fractions import Fraction
from ucns.carrier import STRUCTURAL_NULL
from ucns.direct_mobius import native_mobius_state
from ucns.native_landmark_origin_candidate import (
    GapExtremum, NativeLandmarkOriginCandidate,
)

landmarks = tuple(native_mobius_state(u) for u in
                  (Fraction(0), Fraction(1, 4), Fraction(3, 4)))
candidate = NativeLandmarkOriginCandidate(landmarks, GapExtremum.LONGEST_GAP)
attachment = candidate.require_attachment(STRUCTURAL_NULL)
assert attachment.visible_phase == Fraction(3, 8)  # complete u = 11/8
assert attachment.native_lifts == candidate.midpoints
assert candidate.transformed(1, Fraction(1, 7)).require_attachment(
    STRUCTURAL_NULL
) == attachment.advance(Fraction(1, 7))
```

Keep `candidate` or its exact `as_dict()` output as the derivation witness.
The existing ambient attachment record contains the explicitly provided point,
not this derivation or a ratification event. Its historical caller-supplied
pointing label remains accurate at that API boundary: its caller here is the
landmark construction. Do not use that smaller record alone as a certificate
of geometric authority. Unresolved candidates expose all alternatives through
`midpoints`; `require_attachment` raises `NativeLandmarkOriginUnresolved`.

```bash
.venv/bin/python -m pytest tests/test_native_landmark_origin_candidate.py
.venv/bin/python -m pytest
.venv/bin/python tools/verify_skill_lib_contracts.py .
.venv/bin/python -m build
.venv/bin/python -m twine check dist/*
.venv/bin/python tools/verify_distributions.py . dist
```

## Verification and limits

Initial focused run: eight tests passed in 5.84 seconds. The exhaustive
integer oracle covers 501 landmark subsets, two policies, and 14,196
rotation/reflection/policy comparisons. Additional tests cover off-grid
rational isometries, exact attachment transport, all permutations of a control,
singleton/seam cases, malformed and immutable inputs, both-frame visible
lifts with moduli 2..17 and 157, nonuniform fibers, and detached serialization.
The 157-grid is not automatically Public Gonol. The source contract graph
closed.

The full geometry suite passed: **168 tests in 287.35 seconds**, Python 3.12.3
on this host. The initial extracted source package passed 24 focused native,
contract, and archive checks in 15.70 seconds, with import provenance checked
against the extracted tree. The extracted wheel passed an attachment smoke
test with its import provenance checked. Build, Twine, exact archive-content
gate, lock check, nine vendored-skill drift checks, both new ratio seals,
compile checks, and the documented Python example passed. The DOCS record was
parsed with the canonical parser and its fields and target verified; no
repository-wide DOCS runner is claimed.

The independent read-only checker found no blocking defect. Its eight focused
tests passed, and its separate bit-occupancy/integer-rotation replay reported
501 configurations, 1,002 policy cases, 14,196 grid isometries, 601 unique
attachments, and 84 additional rational isometries passing. These are checker
observations, not additional retained pytest cases. Three isolated runtime
mutations were detected by retained tests: first-tie-wins, identity-only
stabilizer, and ignored reflection sign. This is sensitivity to those planted
faults, not general mutation coverage.

Task-local JUnit, boundary receipts, package digests, and the independent
review record are retained outside source in `ucns-audit-evidence-20260911`.
The final handoff binds the final committed source and actual evidence hashes.
No formal prover, additional-platform research suite, or expensive frozen
P7/P5 regeneration was run.

## Next boundary

The attachment operation is now explicit and testable on its conditional
domain. A universal origin and the upstream source of privileged landmarks
remain `hmmm`. Recursive traversal additionally needs its own orientation,
rotation-system, outgoing-dart, and closure laws; a successful point selector
does not supply them. Further work must bind independently justified landmark
geometry and an explicit scoped policy decision, not silently choose a rule
or rebuild the carrier around the first working example.

The frozen comparison, separate checker, and visible negative cases follow
action-calibration, ucns-option-selection, and loop-eng. METAPAT consultation
kept relation and transformation distinct from owning-domain evidence; no
root or measurement status transferred. No PR merge, push, release, stack
repin, or edit to pinned libraries was performed in this continuation.
