# Native origin and wave candidate protocol v1

Standing: proposed UCNS geometry experiment, not a canon amendment or an
origin-selection event. Freeze this protocol before implementation evaluation;
write outcomes separately. No existing source, CANON, carrier, or frozen receipt
is reinterpreted by this experiment.

## Authority and decision

- UCNS base: `87765a65166e05635982b2daee0d25d21e1175b7`; native geometry and
  candidate standing remain UCNS-owned.
- Skill-lib: `537cc3954b9ce4f660d46694b1e704a3ae9a5684`; build/evidence discipline.
- METAPAT consultation: `510e0171f4ecc6d1889e66bb66a8734c49c3b1fa`,
  `metapat-canon-v2`, canon digest
  `fd177e4f3d545005048d6352fbf6753a2f06e471231edd5fa8030b8bd1a1b14a`.
  Current Chapter Zero, axioms, postulates, domain restraint, theories, and
  claim-status rules were consulted. They require distinguishing a relation,
  its chosen representation, and its source-domain evidence. They do not
  choose a UCNS point, supply a geometric attachment, or prove this model.

Decision: can explicit ambient records separate intrinsic null from optional
pointing, and can the native twofold state carry exact wave phases without
mistaking visible projection for complete identity?

The domain-qualified candidate senses are `ucns.candidate.origin_attachment`
(a caller-supplied ambient relation involving the existing null singleton),
`ucns.candidate.native_visible_fiber` (both complete states over an explicitly
specified visible phase), and `ucns.candidate.native_wave_mode` (an exact
character of the complete rational two-turn coordinate). These are provisional
mathematical senses, not METAPAT root terms or external physical claims.

## Frozen models

Let native state be `(q, epsilon)`, `q in Q intersect [0,1)` and
`epsilon in {+1,-1}`, with existing exact `NativeMobiusState.advance` law.
Write `b=0` for positive and `b=1` for reversed frame and `u=q+b mod 2`.

For every explicitly supplied phase `q`, compare exactly these records:

1. `fiber`: existing coordinate-free `STRUCTURAL_NULL` plus the ambient target
   `{(q,+1),(q,-1)}`; neither lift is selected.
2. `positive-frame`: the same null plus ambient target `(q,+1)`.
3. `reversed-frame`: the same null plus ambient target `(q,-1)`.

Both `q` and the frame option must be supplied; no phase default is admitted.
No record modifies null or converts the existing legacy
`StructuralNullIdentity(carrier_position=0)` into an attachment automatically.
The record contains structure; it is not itself Structural Null. With no
pointing input, the experiment supplies no origin attachment.

Wave family: for explicit integer `k`, the exact phase of the unit complex
character is `k*u/2 mod 1`. This records phase, not floating-point amplitude,
physical speed, radius, PDE validation, or a selected boundary condition.
Even `k=2*n` is the pullback of visible circle harmonic `n`; odd `k` is
deck-odd and cannot descend to a single scalar phase on the visible circle.

For explicit positive integer degree `d`, use the candidate native covering
`F_d(u)=d*u mod 2`. Test pullback against mode `k*d`. The visible residue
reduction is the existing `r -> d*r mod m`; matching finite action alone must
not collapse complete-state or continuum-degree distinctions.

## Frozen constraints and falsifiers

- Intrinsic null remains the exact existing singleton, without coordinate or
  frame fields. Equal-looking substitutes, bool/float phases, invalid frames,
  and inconsistent/noncanonical inputs fail closed.
- At fixed `q`, one visible turn exchanges the two frame points. The two-point
  fiber is invariant as a set; each singleton is not. Two turns restore every
  complete state. Any contrary result falsifies the implementation.
- A half-turn moves every supplied visible pointing. A successful API default
  cannot be reported as a translation-invariant geometric selection.
- Exact positive/negative rational motion and its inverse preserve the proposed
  ambient record. Replay uses `u mod 2` independently of `advance`.
- Native wave phase advances by `k*delta/2 mod 1`; one turn changes phase by
  `k/2 mod 1`, and two turns restore it. Negative and zero modes are included.
- Lifting a valid visible trace includes both native frames at every residue,
  preserves the original visible phase exactly, and records deck-even standing.
  It does not select an odd sector or collapse the two native states.
- For the existing mod-9 carrier with multiplier 2, degrees 2 and 11 have the
  same visible action. At phase `1/9` they must produce different native frames.
  Mode pullback must still agree exactly for each recorded degree.
- New modules are opt-in candidates, not facade-wide replacements. No PCEA,
  EDCM measurement, EPAC physical, METAPAT validity, canon selection, or
  recursive-traversal output is emitted.

## Evaluation scope and escalation

Test every distinct canonical rational phase with denominator 1 through 17,
both frames, and displacements `-7/3, -1, -1/2, 0, 1/2, 1, 7/3` for origin
motion. For wave characters, use denominators 1 through 11, modes -5 through 5,
degrees 1 through 7, and the same displacements. Enumerate the complete mod-9
alias witness. Include direct malformed-input and immutable-record tests.

These finite witnesses do not alone prove all-rational claims. An accompanying
algebraic argument must state its model and symmetry hypotheses explicitly.
General formal verification remains separate.

Positive: retain passing constructions as named candidates and expose the exact
extra data each needs. Negative: reject the failed construction for this scope
and preserve its counterexample. Unresolved: stop selection; do not implement
dependent recursive traversal. Ratification requires a separate explicit UCNS
owner decision. No automatic winner is selected by this protocol.

## File plan, resources, rollback, and usage

Create `src/ucns/native_origin_candidate.py`, `src/ucns/native_wave_candidate.py`,
their two test modules, and an outcome document. Risk: confusing supplied
pointing with a derived attachment, or scalar descent with complete-state
identity. Source MODULE_BUILD/CONTRACTS, test CHECKS, and negative witnesses
protect these boundaries. Existing public APIs remain unchanged.

Resource preflight: two CPUs, over 6 GiB available RAM and 17 GiB disk; exact
enumerations are small and the full existing suite has completed on this host.
No new wall-clock scientific cutoff. Completion is natural termination of all
declared witnesses and repository gates. No expensive Gröbner regeneration.

Usage: run the two candidate test modules, the full suite, contract graph,
package build, Twine, and distribution gate. Inspect this frozen protocol and
the separate outcomes before consuming candidates. Rollback removes the two
opt-in modules and their tests/docs together; no migration or canon rollback
is necessary. Origin derivation, framing selection, recursive scale, and
candidate ratification remain `hmmm`.
