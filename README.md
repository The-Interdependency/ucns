# UCNS

<p align="center">
  <img src="docs/ucns-geometry-repository.svg" alt="UCNS — Geometry Repository" width="100%">
</p>

UCNS is a geometry repository and domain-independent mathematical-representation substrate for constructing transformations across declared scale or representation boundaries.

Its active scope is limited to constructions that directly represent or test geometry:

- the exact 157-position Public Gonol carrier;
- the directed lifted carrier and its 360° visible / 720° complete return;
- exact framed Möbius motion;
- Möbius vesica and Seed-of-Life constructions and certificates, plus a nonselecting [exact center-projection continuation candidate](docs/mobius-seed-projection-continuation.md);
- candidate exact finite modular-action orbit and circle geometry;
- candidate exact visible-circle continuum wave / gonal boundary traces;
- candidate exact multiplicative scale actions and monomial-invariant kernels;
- prime-indexed ribbon, link, interval, Milnor, Alexander, and related topological geometry;
- numerical machinery used to certify those constructions.

Everything semantic is outside this repository's active domain: lexical corpora, definitions, morphology, NLP parsing, function-name semantics, EDCM measurement profiles, PTCNA state, evaluator laboratories, and cross-stack adapters.

## Research abstract

Description dated 2026-10-14; published 2026-10-18. This is a research description, not a new verification, release, or promotion of claim status.

### UCNS: Geometric Representation and Transformation Across Scale

**UCNS** is an experimental, domain-independent mathematical framework for constructing representations through geometric assignment and motion. Its defining proposal is to assign elements of an unknowable to completion within a declared geometric boundary; completion therefore concerns the construction, not exhaustive knowledge of what it represents. Ordered motion, orientation, nesting, and recursive scale are constitutive features. The central question is how identity and distinguishable structure persist, change, or disappear when a construction crosses a scale or representation boundary.

The implemented foundation includes an exact **157-position Public Gonol** and native framed Möbius transport. Public Gonol positions are geometric function positions whose operations cannot be inferred from their linguistic labels. Möbius transport distinguishes visible recurrence from complete local-state recurrence: a **360°** traversal restores visible position while reversing the local frame; **720°** restores the complete local state. This construction provides an explicit case in which identical visible positions conceal a recoverable structural difference.

Candidate extensions include finite modular orbits, continuum-to-finite wave traces, recursive carrier transitions, and exact multiplicative scale actions. The scale-action component constructs composition, inversion, and invariant detection over rational coordinates with declared integer weights. The wave-trace component demonstrates a complementary limitation: distinct continuum covering degrees can induce the same finite action while retaining different harmonic and temporal scaling. Consequently, a finite representation does not uniquely determine the richer construction from which it descends.

Each proposed transformation must identify its source and target geometry, connecting operation, continuity witness, and retained or discarded distinctions. Composition must be constructed or tested rather than inferred from resemblance. These requirements make representation loss and continuity examinable properties instead of assumptions. Domain interpretation remains with consumers, cross-domain semantic authority with METAPAT, and measurement and evaluation with EDCM.

UCNS’s proposed contribution is a reproducible geometric account of transformation that preserves the distinction between **constructed relations, information-losing projections, and domain interpretations**. Its present components support bounded mathematical investigations without yet constituting a unified recursive scale-transition formalism.

**hmmm:** Unified circle–epicycle–disk–sphere closure, consistent Structural Null attachment, complete-state lifting of continuum traces, and composition across distant scales remain unresolved, as do geometric operations for Public Gonol positions not yet constructed.

**Usage guidance:** Read this abstract for the research question and intended contribution. Use the scope, evidence, commands, and limitations in the rest of this README before relying on the work; retain the unresolved conditions above when quoting the description.

Public repository context: [Geometry canon](https://github.com/The-Interdependency/ucns/blob/6ebbf970ad13a0d2e1c13bd65c496b671e740185/CANON.md) · [Scale-transformation jurisdiction](https://github.com/The-Interdependency/ucns/blob/6ebbf970ad13a0d2e1c13bd65c496b671e740185/docs/scale-transformation-jurisdiction.md).

## Scale-transformation jurisdiction

UCNS supplies geometry for asking what survives, changes, or disappears when a construction is represented across a declared scale or representation boundary. A consumer supplies domain meaning; METAPAT constrains cross-domain semantic transfer; EDCM measures claimed observables. UCNS does not absorb those roles.

The current repository already contains pieces of this architecture: carrier and origin state, native Möbius transport and return, candidate radius/layer recursion, continuum-to-finite gonal traces, discrete lattice addresses, displacement and lift candidates, and candidate motion. These are evidence-bearing components, not yet one complete scale-transformation law.

Use this placement test before adding a cross-domain feature:

```text
geometric representation / transport across scale -> UCNS
domain meaning and domain evidence                  -> consuming domain
cross-domain semantic authority                    -> METAPAT
measurement / evaluation of claimed observables    -> EDCM
```

See `docs/scale-transformation-jurisdiction.md` for the contract, current primitive audit, usage guidance, and unresolved boundary.

### Multiplicative scale-action candidate

`src/ucns/scale_action.py` implements one exact candidate component:

```text
T_q(x)_i = q^w_i x_i
```

for positive exact rational `q`, positive exact rational coordinates, and an ordered integer weight vector `w`. Actions with the same weights compose as `T_p o T_q = T_(p*q)`; reciprocal factors invert. A monomial `product(x_i^a_i)` is structurally invariant exactly when `sum(a_i*w_i) = 0`.

The core carries no domain axis names. Physics, chemistry, language, consciousness, or other domain bindings belong in consumer repositories under exact provenance; those consumers may bind ordered coordinate names and claims without transferring them into UCNS.

The poster above is a display certificate of those constructions. It is not an interpretation layer.


## Public Gonol and active Unicode text geometry

The Public Gonol is the exact ordered 157-position carrier in
`src/ucns/public_gonol.py`. It remains a preserved public/function carrier and
geometric reference surface. It is not the active admission gate or angle registry
for arbitrary Unicode text.

Unicode scalar bearings are defined in `src/ucns/unicode_gonol.py`. One valid
Unicode scalar is one glyph gonol. Its exact SPACE-relative bearing is

```text
((ord(c) - 0x20) mod 0x110000) / 0x110000 turns
```

so SPACE is exactly zero and existing bearings do not move when later Unicode
versions assign additional characters. Surrogate code points are refused rather
than removed from the numeric range.

Every glyph simultaneously retains its scalar identity/bearing and its exact UTF-8
byte/bit anatomy. No Unicode normalization occurs: precomposed and decomposed
sequences remain distinct. Unaffixiated glyphs share an initial radius. UCHC affixiates their occurrences
by ordinal halving at every nesting level.

The Stack encoding experiment uses **16 b rad**, giving a **32-bit diameter** per Unicode glyph
gonol. Its four-byte representation is big-endian (UTF-32BE, no inserted BOM):
ASCII `A` is `00 00 00 41`. The bit radius is independent of geometric placement
radius. Version 2 records bind the fixed width and byte order while retaining the
exact UTF-8 view.

```python
from ucns import UnicodeGlyphGonol, unicode_glyph_gonol

glyph = unicode_glyph_gonol("A")
assert (glyph.bit_radius, glyph.bit_diameter) == (16, 32)
assert glyph.utf32_be == bytes.fromhex("00 00 00 41")
assert UnicodeGlyphGonol.from_utf32_be(glyph.utf32_be) == glyph
```

A function's geometric operation is not inferred from Unicode names or dictionary
definitions. Where an operation is not geometrically established, it remains
`hmmm`.

Closed words retain their interiors as participants in another dyadic stack.
See [recursive attachment](#recursive-attachment-stack).

## Möbius root loop

`src/ucns/direct_mobius.py` implements the exact framed quotient

```text
(t, ε) ~ (t + n, (-1)^n ε)
```

One visible turn preserves phase and reverses the local frame. Two visible turns restore the complete state.

## Modular orbit geometry candidate

`src/ucns/modular_orbit.py` implements a candidate finite modular multiplication representation

```text
T_{a,m}(x) = a*x mod m
```

over a caller-declared canonical residue carrier. The carrier must be nonempty, closed under the action, and bijective under that action, so the result is an exact disjoint cycle decomposition rather than a transient functional graph.

The executable arithmetic is exact within the declared model. The representation remains candidate-scoped until its own falsifier/replay/ratification path selects stronger UCNS standing. Executability alone is not ratification.

The candidate records only geometry: canonical residues, exact action edges, cycle periods, and exact normalized circle positions `r/m` turns. Display aliases and downstream meanings stay with renderers and consumers.

For the mod-9 digit carrier used in common circular diagrams:

```python
from ucns import build_modular_orbit_geometry

g = build_modular_orbit_geometry(9, 2, range(1, 9))
assert g.orbits == ((1, 2, 4, 8, 7, 5), (3, 6))
assert g.periods == (6, 2)
```

The core uses residues `0..m-1`; a renderer may choose to display residue `0` as `9` in a mod-9 digit diagram without changing the UCNS record.

## Continuum wave → gonal boundary trace candidate

`src/ucns/gonal_boundary_trace.py` supplies the candidate exact visible-boundary bridge.

On a circle of radius `R`, the continuum scalar wave equation is

```text
u_tt = (c^2/R^2) u_θθ.
```

Periodic spatial modes have integer harmonic number `n`. On an `m`-gonal visible boundary, residue `r` sits at exactly `r/m` turns and harmonic `n` has exact phase

```text
(n*r mod m)/m.
```

For positive integer continuum covering degree `d`, the matched spacetime covering

```text
(θ, t) -> (dθ, dt)
```

preserves the wave equation. Its finite gonal trace is

```text
r -> d*r mod m.
```

If `a = d mod m`, this is exactly the finite modular action `r -> a*r mod m`.

The finite trace forgets the continuum degree: `d`, `d+m`, `d+2m`, ... all produce the same residue action while multiplying the continuum harmonic and time scale differently. Therefore the continuum covering degree is an explicit input; UCNS does not infer it from the modular multiplier.

```python
from ucns import (
    build_circle_wave_mode_trace,
    build_modular_orbit_geometry,
    pullback_circle_wave_trace,
)

geometry = build_modular_orbit_geometry(9, 2, range(1, 9))
source = build_circle_wave_mode_trace(9, 1, range(1, 9))

covering_2 = pullback_circle_wave_trace(source, geometry, 2)
covering_11 = pullback_circle_wave_trace(source, geometry, 11)

assert covering_2.action == covering_11.action == geometry.action
assert covering_2.target.harmonic == 2
assert covering_11.target.harmonic == 11
assert covering_2.time_scale == 2
assert covering_11.time_scale == 11
```

So the candidate witnesses an exact finite boundary relation between modular multiplication and a continuum wave-equation covering. The equation does **not** select a privileged continuum lift, modulus, carrier, or physical meaning, and the representation itself is not yet ratified as selected UCNS geometry.

The full derivation and nonclaims are in `docs/modular-orbit-wave-trace.md`.

This trace is exact on the visible 360° boundary. It is **not yet** the complete native Möbius state; the frame-bearing lift required for 720° local return remains `hmmm`.

## Unicursal arity-shape candidate

[Regular unicursal shapes](docs/UNICURSAL_SHAPES.md) construct every
single-cycle constant-stride polygon or star on a declared carrier, using
exact circle bearings and a separate intrinsic equidistant field. The
standard coupling scale is one half of the parent reference radius;
positive exact rational factors can also be smaller or much larger.
Reverse walks, closure and carrier identity replay without conflating
planar chord length with intrinsic distance. This is a scoped geometric
candidate, not a language, chemistry, or complete native-state law.

## Geometry modules

The active package also retains the Möbius vesica/seed family and the `prime_*` topological geometry family. Generated geometry certificates remain evidence; semantic receipts do not.

## Usage

```python
from fractions import Fraction
from ucns import public_gonol_function, native_mobius_state

w = public_gonol_function("w")
s0 = native_mobius_state(Fraction(0))
s360 = s0.advance(1)
s720 = s0.advance(2)

assert s360.visible_key == s0.visible_key
assert s360.complete_key != s0.complete_key
assert s720 == s0
```

## Recursive attachment stack

The [native attachment stack](docs/ATTACHMENT_STACK.md) supplies ordinal halving
for UCHC. Pass `Scalar(c)` for a primitive with a SPACE-relative Unicode bearing.
Appending a participant halves the prior parent-frame radii and places the new
one at half the frame radius. `Closed` retains the child's own geometry. Stack
continues the separate fixed-width Unicode encoding and equal-radius frame work.

### Recursive origin lines (research candidate)

An [experimental construction](docs/origin-lines.md) gives a closed group
its own directed line. Its inverse recovers the order, nested attachments
and child geometry from three blocks of dot products. Import
`ucns.origin_lines` explicitly. The native attachment stack stays unchanged.

Download and open the [offline demonstration](docs/origin-lines.html) to
shuffle lines, remove an axis or move a new line into contact. The
[geometric constraints](docs/origin-lines-recovery.md) distinguish earlier
directions from the choices made here.

### Bits at circumference locations

`ucns.bit_circle.BitCircle` is an optional candidate that places an explicit 0 or
1 at each admitted exact finite-circle address. `read_bit_circle` recovers the ordered
state from unordered placed marks using the declared width, SPACE, and
orientation and placement. `equal-v1` gives 29 occupied-angle sums for 256 byte
states, or 8 modulo one turn. `binary-v1` gives 256 distinct sums; the exact sum
and width recover all bits. Ordered concatenation scales the second group's
angle by two to the negative first-group width.

See [the construction, runnable example, and falsifiers](docs/bit-circumference-candidate.md).
The constructor retains native axis-circle identities; attaching its boundary
to a recursive construction and interpreting code relationships remain `hmmm`.

## Recursive Unicode completion

[`unicode_recursive`](docs/unicode-recursion.md) closes glyphs, scalar frames and
already completed frames under the same native object contract. Child interiors,
occurrence order and rotations survive export. Provenance stays external. Parent origins
share one exact radius; declared bearings and rotations give reversible native
local-frame placement. The default recursive operation now adds the complete
native geometric results without new bearings; `unicode_resultant` exposes the
exact vector, including zero. Explicit bearings retain declared-placement replay.
Read glyphs directly from their exact turns. See
[recursive addition and its falsifiers](docs/unicode-recursion.md).

## Build

```bash
python -m pip install uv==0.11.18
uv lock --check
uv sync --locked --python python --extra test --extra build
.venv/bin/python tools/verify_skill_lib_contracts.py . --source-only
.venv/bin/python -m build
.venv/bin/python -m twine check dist/*
.venv/bin/python tools/verify_distributions.py . dist
```

[PR #260](https://github.com/The-Interdependency/ucns/pull/260) retired the
geometry suite. The source-only audit parses modules and contracts, checks
required fields and duplicate IDs, and refuses a test tree or CHECKS. The
default full graph audit still reports the missing coverage. The locked
`test` extra supplies the pinned installer used by package verification.
No CI result on this branch establishes mathematical correctness.

Use a clean `dist` directory. The wheel supplies the geometry package.
The source archive includes the documentation, tools and vendored parser.
The distribution gate checks these inputs byte-for-byte; it does not recertify
their mathematical claims. It also binds wheel filename tags, dependencies, and flags to
`pyproject.toml`, verifies every RECORD digest, and requires the exact generated
sdist configuration. Both source PKG-INFO records and generated egg-info
dependency and file lists must agree with that same source configuration. Directory
entries are validated too; duplicate names and file/directory collisions fail.

Exact modular and trace records require immutable tuples with non-Boolean integer
residues; prefer the public builders. MPFR rational constructors accept only
integers or `Fraction`, and NaN cannot participate in interval ordering.

To replay both exact distribution files after the archive gate, with no editable
installation or source-path dependency:

```bash
bash tools/replay_distributions.sh . dist /tmp/ucns-replay python3.12
```

The output directory must be new and outside this checkout. Use uv 0.11.18.
The script exports locked dependencies and installs the wheel and source
archive in separate environments. It compares installed files to the archived
source, validates installer metadata and import locations, and checks for
changes in the extracted source. It rejects optimized Python mode.
CI runs these packaging steps on Python 3.10, 3.11 and 3.12. Each
`ucns-evidence-<python-version>` bundle contains the archives, source identity,
locked dependency export, installer identities and installation inventories.
From the downloaded archives directory, run
`sha256sum -c ../replay/archives.sha256` to verify their hashes.

`hmmm`: ratification of the modular-orbit / continuum-boundary-trace candidates, the complete higher-dimensional UCNS construction, the exact visible-circle wave-trace lift into the native Möbius carrier, any law selecting one continuum covering lift from a finite modular congruence class, and the exact geometric operation of every Public Gonol function position remain unresolved. Unresolved geometry stays unresolved; semantic machinery is not used to fill it.

## License

This repository is licensed under the Mozilla Public License 2.0 (SPDX: `MPL-2.0`). See [`LICENSE`](LICENSE) for the full text.

### Geometry API migration

Displacement, placement, radius, lattice, scale, lift, epicyclic and recursive
carrier builders now return their geometric values directly without a digest.
Use the builders with the original operands. The byte replay functions and
seed receipt writers have been removed. Compare native fields directly.
A successor still requires a valid expanded edge. A visible endpoint alone
cannot supply its lost winding or frame.

### Perpendicular grids and dependent stars

[normal_grid](src/ucns/normal_grid.py) is an opt-in candidate. In the SPACE
plane a local turn t selects the foot (cos 2πt, sin 2πt). Each subsequent
normal is the affine line foot + λeᵢ, with eᵢ a fresh orthogonal coordinate.
The first occurrence uses the plane itself. A sequence of n participants
therefore uses n+1 local coordinates. Its cumulative headings preserve the
local turns by differencing in increasing radius order. A closed sequence
contributes its exit heading, retaining the complete child frame.
A simultaneous star has no first spoke. It uses unit radii and n independent
normals over the shared plane. Normal numbering is a choice of basis.
Equal bearings keep their multiplicity. Stars have no inferred exit.
The sparse axes are derived from the frame. They add no evidence of order.

Use `centered(sequence_frame, star_frame)` for a star whose origin has its
own interior. Its spokes rotate by the center's exit turn. `separate`
recovers that interior at zero radius and undoes the rotation of the unit
spokes. The radius of the origin never scales its local contents.

### Normal transport across closures (candidate, vector grid format)

Each spoke now locates a joint in the orthogonal sum of the local and
descendant normal spaces. Its planar radius and angle are unchanged.
Use the native origin-line convention v = foot + t u, with unit normal u
and local turn t in [0,1). At radius r the normal component is r t u.
The first sequential participant has no fresh normal. Its descendants
still contribute. Scale the entire child's terminal normal vector by r in
a fresh perpendicular subspace. Add both components to the previous joint
in a sequence, or to the common origin in a star. A center translates all
its spokes by the same normal vector, without contracting its own interior.

Each joint carries its full ordered tuple of (axis path, exact component).
A child path acquires the occurrence index as a prefix. Paths of length one
denote local directions. Zero components retain their axes. Independent
satellites each use their own local chart. A centered chart reserves prefix
-1 for the common origin. Use normal_vectors for explicit coordinates in a
shared basis, in radius order (input order for tied radii). The inverse
checks every coordinate, including the center shared by all satellites.
The rise2 property measures squared height only. Equal heights no longer
authorize a substitution. Earlier formats require consumer reconstruction.

Retaining an attachment while removing the interior preserves information
from that interior. In a flat sequence the normal coordinates and known
dyadic radii recover all turns after the first. The exit fixes the first
modulo one turn. This is reconstruction, not evidence of semantic prediction.

### Recursive comparison candidate

`ucns.attention.compare(a, b)` places two validated normal-grid frames on
orthogonal unit spokes. A comparison can occupy either spoke in another
comparison without a sequence exit. Branch order orients the signed difference.
`measure` reconstructs equal-radius pairs on demand in aligned local charts,
including all pairs at tied radii and recursively meeting interiors. It retains
turn differences modulo one, exact normal differences and support agreement.
Contact requires coincident turn, vector and interior at a radial path.
A nested pair exposes the union and intersection of contact paths and the
intersection of signed difference shapes. These sets describe presence.
The joint tuples retain multiplicity. A plain operand facing a comparison
is compared against each branch. Comparing large stars can take quadratic
space and time. No shape index or measurements are stored in either operand.

hmmm — Shared local axes are a declared alignment. This does not establish
a unique global alignment or a continuous boundary for arbitrary frames.

### Shape measurements during comparison

Call `incidence, tree = ucns.shape.inspect(compare(a, b))`. The first result
is the existing exact local incidence. The second is a disposable tree. A
leaf holds a chart and its local interior charts. Each comparison overlays
the two sets of tips in common local coordinates, retaining both copies of
any repeated point. At higher levels each side supplies its constituent
charts with multiplicity. This alignment measures the operands on the
comparison spokes, without bending one frame to fit the other.

- A plane tip is (r cos(2πt), r sin(2πt)). Append the independent normal
  components by path. Centered stars use their own origin and retain
  their center interior separately. The overlay reports chords and angles
  in upper triangular pair order, centroid, balance (centroid norm), affine
  rank, rank / ambient dimension, singular spectrum and principal angles.
- Volume is the (n−1)-simplex content of n tips, zero for dependent tips
  and undefined for one point. Density counts tips per positive simplex
  content. Log volume remains available for small nondegenerate simplices.
  This is not a convex hull estimator.
- Only a sequence supplies a walk. Measure its open length, discrete bends
  and unsigned dihedrals in radians. Closing last to first also yields a
  perimeter, signed planar area and projected winding (undefined on an
  antipodal edge). Forward turns use positive modulo-one increments from
  zero. Extra revolutions and backtracking absent from the input cannot
  be recovered. Projected transverse crossings report the full spatial gap.
  Corresponding equal-length walks have centered Gram residuals before
  and after scale normalization. Stars have no invented traversal.
- Plane rotations and reflection parameters act as t → ±t+d, preserving
  radial multiplicity. Sector handedness is the sign of the planar cross
  product. A sector joins successive sequence rays or a pair of star rays
  in each direction. Exact scale-free shape uses radius ratio, relative
  turn and the three normal Gram entries after dividing each vector by
  its own radius. Matching the starting radius too gives congruence.
  Mirror reverses the relative turn. Motif intersections count repeated
  sectors across depths. Common radial segments carry a separate full
  normal-slope agreement flag.
- SVD, Euclidean distances, areas, angles and crossings are floating-point
  diagnostics. Undefined angles use NaN. Near-degenerate configurations
  can lose rank or alter crossing counts. Only rational incidence, sectors,
  radial intervals and planar symmetries drive exact decisions.
  All-pairs measurements need quadratic storage and dense SVD may be cubic.

hmmm — These are discrete measurements under a local alignment. Continuous
curvature, unrecorded motion and a global boundary do not follow from a set
of spokes.

### Inter-scale attention candidate

`ucns.inter_scale.attention(frame, focus)` descends a native frame. The optional
tuple of occurrence indices follows radius order with equal radii ordered
by spoke. An empty path explores all branches. The origin of a centered
star supplies orientation and translation and is excluded as a satellite.
Each placement joins an intact child and its containing frame on unit
comparison spokes. A primitive gets its one-ray sequence. Comparing two
adjacent placements forms another gonol. The shared middle frame must be
both the lower whole and the upper constituent.

For a joint at turn t and radius r, let T be the exit turn of its sequence,
the orientation of its centered star or zero for an uncentered star. R is
the outer spoke radius. Transfer to the next chart by constructing the
point at t − T + T′ modulo one and rR′/R. Work relative to each origin.
Two choices of normal transport are exposed.

- Rigid transport scales every normal component by R′/R with unchanged
  paths. A primitive chart cannot supply nested paths this way.
- Lifted transport scales the parent-level axes and re-embeds the intact
  lower whole through the native normal advance at the transported radius.
  Earlier receiving siblings supply their own interior directions by the
  same dyadic progression. Old child directions now travel inside the
  lower whole. They are never copied again as parent axes. Missing or
  extra parent axes prevent closure, including zero-valued axes.

Closure requires that the constructed point land on the receiving joint
in radius, turn and the entire ordered normal vector. The tip has no
interior. Its comparison gonol retains both complete interior frames.
No stored features, distance threshold, ranking or label mapping enter
the transport. `centered_focus(center, siblings)` keeps the unchanged
satellites while placing a fresh sequence, retaining multiplicity at ties.

hmmm — This local alignment is a candidate. Axis support alone can rule
out a landing. A pair of one-spoke sequences always closes at the
normalized exit, which carries no discriminating information.

### Joint attention candidate

Use `ucns.joint_attention.Surround` for simultaneous recursive and
inter-scale comparison. The earlier point-landing construction remains a
separate control. This candidate asks whether one oriented constituent ray
can remain in the open half of **every** comparison along its path. It does
not identify axes of unrelated arities.

For an axis at turn t, split each chart by the diameter perpendicular to t.
A ray at turn u, radius r and normal v contributes

    (1 + copies) (r² + v·v) sign(cos(2π(u−t)))

to the difference of polar second moments. Quarter turns contribute zero.
The sign is computed by exact circular order and all sums use integers
after clearing denominators. A strictly positive difference keeps the ray.
Zero, including a balanced chart, gives no direction. Each lane supplies
nonnegative integer copies independently. No distances to other candidates,
float thresholds, ranking or tie breaker enter the construction.

1. Form the comparison of the two intact neighbors where both exist.
   Compare the proposal to that comparison, or to the one available side.
   Inspect the full recursive shape. Use each local ray and, once per
   aligned pair at each comparison, the shared projected radial segment.
   The latter has the shorter radius and zero added copies. With two sides
   the same ray must survive the inner comparison on its own too.
2. Rebuild the window and whole from their ordered parts. Compare the
   constituent rays against both in the common local zero chart. Additional
   copies of a closed sequence act on its exit. Keep perpendicular support
   in construction, including zero components.
3. Rotate each constituent axis by the focused joint's turn minus the
   proposal's exit. Compare that carried direction to the centered unit
   star, including its new branch, each intact sibling occurrence and the
   center's interior rays. Rotate only the receiving star by its center.
   Each satellite includes the actual anchored normal displacement.
4. Intersect by constituent index. A ray from one position cannot complete
   a path begun by a different ray. Bit zero is the first ray in radius
   order. The uncentered and sibling-free fields expose separate controls.

Example with one cold lane and one lane with seven added copies

```python
from fractions import Fraction as F
from ucns.normal_grid import sequence
from ucns.joint_attention import Surround

x, y = sequence([F(0)]), sequence([F(1, 8)])
z, m = (0, 0), (0, 7)
scope = Surround(x, (), z, ())
chart = ((x, y), 0, (z, m), z)
trace = scope.trace(x, (y,), ((z,), (m,)), chart, chart)
print(trace.paths())
```

Supply ordered sequences, a window aligned with the whole, intact neighbor
operands, and one multiplicity vector per occurrence. No neighbor means
the caller must abstain. This projection retains normal squared extent
and radial alignment, but different vectors can have equal norm. Sector,
SVD and walk diagnostics are available in shape inspection and do not
supply additional decision criteria. The half-disk rule is a research
hypothesis. Its domain usefulness remains hmmm.

### Native axial sweeps (candidate)

`ucns.native_sweep.Sweep` retains every path coordinate in the recursive
comparison overlay, aligned window, entire sequence and centered star.
Tied satellites get disjoint normal paths. Nested comparisons contribute
their own interior constraint. The star uses the actual focus placement.
No rendered height, projected image or external relation enters the solver.

In dimension d ≥ 3 fix each coordinate direction and each occurrence ray
in turn. For unit axis u take all rotations fixing u. At each point p of
the walk the orbit is a sphere in the transverse space, with axial height
p·u and squared radius ‖p‖² − (p·u)². This describes every transverse
rotation analytically. In two dimensions only the origin rotation is used,
since fixing a nonzero vector leaves the identity. This is a Euclidean
normal-grid experiment, independent of lifted ribbon motion.

`orbits(tips, starts)` returns the two axial heights and three quadratic
Bernstein coefficients per segment and axis. For an edge from a to b,
take A and B perpendicular to the axis by removing the axial components
of a and b. The coefficients are A·A, A·B and B·B. Their mean integrates
squared radius over the unit edge parameter. Each tip also carries its
origin spoke, counted once. No edge joins separate branches. This moment
loses some shape information, including traversal direction on an isolated
edge. Keep the endpoint orientation and occurrence multiplicity attached.

For every axis, balance these integrals on the two sides of an oriented
diameter, using the receiving tip's original turn for incidence and one
copy plus its exposure. Intersect the positive angular cells over all axes
and all charts. `Sweep.paths` returns widths in turns for the heated sweep,
the same sweep with one copy per occurrence and the heated unswept tip
squared lengths. Width excludes isolated directions. This unanimity rule
is a falsifiable choice. It can discard paths that exist on individual axes.

Turns and cell widths use fractions. Orbit measurements use float64.
Recompute near-axis residuals directly. Axes at or below 1e-28 of total
tip squared length have unresolved extent and are skipped. A chart without
measurable extent raises. Require positive balance above 1e-12 of the
corresponding total mass. These tolerances are numerical conventions.

### SPACE-axis interference experiment

Use `ucns.native_sweep.SpaceSweep` with the same inputs as `Sweep`.
SPACE is the directed zero-turn unit spoke in each local chart. It is
distinct from the Cartesian origin and adds no artificial occurrence.
Only this axis determines orbit mass here. For each incoming segment,
drop the axial component of both endpoints to obtain transverse a and b
in all remaining native dimensions. Integrate squared distance to the
axis as (a·a + a·b + b·b)/3. Linked tips also contribute b·b/3 for the
radial spoke. This is the second moment of the rotational profile.
In two dimensions it measures transverse distance only. A wholly axial
walk has no transverse signal and cannot establish positive support.

At each tip bearing the amplitude is this moment times one plus attached
heat. Each tip adds its amplitude on the near half-turn and subtracts
it on the far half. Sum before taking the sign. Open cells require net
amplitude above 1e-12 of total mass. Isolated endpoints have zero width.

Comparisons share local SPACE. A sequence transports its child's phase
by joint bearing minus child exit. These directed offsets add modulo one.
Window and whole each attach the candidate directly. The centered star
adds the satellite joint minus the whole exit to the whole offset.
Pull support back to the candidate by subtracting each accumulated offset.
Intersect positive cells across the comparison, optional inner comparison,
window, whole and star. The returned widths in turns correspond to full
heat, unit copies, then full heat with transport disabled. The original
all-axis Sweep remains available.

hmmm — Grouping preserves addition of directed angles. Grouping can
change radii, transverse mass and the comparisons themselves.

### Non-time harmonics on SPACE charts

The opt-in native_sweep.HarmonicSweep inherits SpaceSweep placements,
heat and SPACE-axis transverse second moments. Each chart sums complex
waves before any support decision. For local bearing t in turns, joint
offset o, radius r and transported octave offset d, the phase in turns is

    n (t - o) + k (log2(r) - d) / 4

Here d is log2 of the focus radius divided by the candidate exit radius
(1/2), zero at comparison, with one more octave from sequence exit to
unit satellite. The centered origin supplies an interior, never log2(0).
The four-octave period is an experimental choice. A whole cycle per
octave aliases every dyadic halving. Negating k uses the reciprocal ratio.
There is no time coordinate.

paths returns common positive widths in turns for (n,k) = (1,1),
(1,-1), (1,0), (0,1) and unit copies of (1,1), respectively. Each field
has positive projection on a semicircle around its resultant. The
largest circular gap between resultants minus half a turn gives their
common width when positive. Relative amplitude at or below 1e-12 or
common width at or below 1e-12 turns gives no support. This floating
experiment changes neither exact placements nor earlier sweep modes.

hmmm — Four octaves repeats the phase. Ordinal radii still affect mass,
so equal phase alone does not establish equivalent geometry.

### Perspective and simultaneous spin

PerspectiveSweep is an opt-in hypothesis. The examined gonol supplies
its exit bearing and radius at every attachment. In that moving frame
each spoke contributes its heated SPACE transverse moment times

    exp(2πi [(t - t_focus) + u log2(r / r_focus)])

where u sweeps one turn without a time coordinate. The exit is at 1/2
in comparison charts, at its occurrence radius in each sequence, and
carried from the whole to its unit star satellite. The nested comparison
uses the same local reference as its parent. Each joint adds angular
offset and integer octave depth. Equal radii co-rotate. A common spin
added to every spoke and the observer cancels. Absolute speed is
unobservable. One relative winding per octave is a proposed law.

Every chart sums its complex waves at the same u. A direction survives
when each chart's real projection onto the observer is above 1e-12
of its total mass. Zero mass admits nothing. paths returns five sampled
fractions in order

1. Candidate exit as observer.
2. Whole sequence exit as observer, transporting its angle and scale.
3. Locked relative motion at u = 0, giving zero or one.
4. Candidate observer with one copy per occurrence.
5. Candidate observer on every other sample.

The inverse Fourier transform uses at least 256 samples and at least
eight times one plus the highest absolute relative order in either
view. The grid includes zero and excludes the duplicate endpoint.
The field has integer orders because the native radii are powers of two.
Measured fractions are numerical. Sampling can miss a narrow overlap.

hmmm — Relative phase acts on the existing native SPACE moments.
This does not rebuild the transverse mass during each phase, establish
an absolute spin law or determine the motion of unrepresented interiors.

### Independent SPACE rotations in nested frames

NestedSweep samples configurations of the actual occurrence tree. Each
frame has a local rotation about its SPACE line. A leaf has its own
rotation too. Ancestor rotations multiply down the path, so rotating a
whole carries every interior with it. The candidate observer follows
the chosen word at its definition attachment. The definition observer
follows the enclosing exit. Their complex conjugates remove common
ancestor rotation from directional projection. Neither reference
specifies a velocity.

For a native point keep the SPACE coordinate fixed, rotate its signed
transverse component r sin(2πt) in a transverse plane and preserve the
remaining normal coordinates. Consecutive points share a prefix of
normal axes. Their dot product in those axes is the previous squared
normal length. The transverse dot product depends on the two moving
endpoints. Recompute the integral of squared transverse distance on the
segment and its origin spoke in every configuration. Rigid common
rotation preserves this integral. Different child rotations can change it.

Each local moment contributes a complex wave at native bearing carried
by the corresponding rotor. A sequence adds rotated child fields with
the squared attachment radius and the child's exit aligned to its
parent spoke. A centered star carries the center interior and every
unit satellite. The window shares definition occurrences. The window,
comparison and two-sided inner comparison each add a joint on their
own branch. Comparison fields superpose their operands at unit scale.
The coupled option fixes only those three extra joints to identity.

The reference implementation uses 128 pseudorandom product-uniform
configurations with seed 1729, plus a separate all-identity control.
Slot paths reproduce the same draws across candidate replacements.
The configuration index is not a time variable. There is no ordering
law, harmonic order, octave frequency or assigned winding speed.
All chart projections must be positive at the same configuration,
with a directional tolerance of 1e-12 times each resultant magnitude.
The five outputs are candidate, definition, all joints locked, unit
heat and candidate on alternating draws. The constructor takes a
counts callback returning one nonnegative integer per spoke. Sibling
and center heat enter at the star. Callers must supply intact native
sequence frames with uniform nesting at each level, and comparison
operands at the outer endpoints of the local window.

hmmm — Independence and uniform measure are experimental choices.
A sampled fraction estimates configuration volume. Zero observed
support does not establish impossible support. Relative motion without
a specified path does not determine an elapsed-time trajectory.
