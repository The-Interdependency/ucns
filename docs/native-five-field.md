# Full native five-channel field candidate

`ucns.native_five_field` constructs a new, explicitly selected geometric field.
It does not change `ComplexSweep`, its fourteen historical outputs, or any
consumer's historical profile. It does not turn fourteen Boolean observations
into fourteen waves. UCNS owns this geometric candidate; domain interpretation
and inference evidence remain with the consumer.

## Retained construction

`construct(frame, counts=..., references=..., ray_tolerance=...)` retains the
complete native frame and every positive-radius occurrence at every scale.
Each packet retains its exact occurrence path, chart origin, tip, SPACE
direction, reference-ray origin and tip, heat, accumulated ordinal octave,
and recursive attachment steps. Centered origins remain distinct from zero.
Actual `child_placement` maps carry every Cartesian coordinate, including all
normal axes; no child resultant or normalized phase replaces its interior.

The optional `counts(frame, path)` callback supplies one nonnegative integer per
radius-ordered slot. Thus equal children in different positions can receive
different attached counts. Counts are amplitudes supplied by the consumer,
not corpus or lexical rules inside UCNS. They do not modify native geometry.

Ordered charts default their incidence reference to the actual terminal ray.
Stars and centered stars require an explicit positive-radius reference index
at each such chart path. There is no invented star exit. A packet's own
reference participates in exact incidence, including the reference itself.
Exact means the same forward ray, established from exact native turns and
normal-coordinate ratios. It does not mean that two rays share an origin.
Packet and reference are carried by the same injective map. Near incidence
excludes exact incidence and uses their complete post-map angle, in turns.
Distinct exact rays that collapse to one floating direction are refused as
numerically unresolved, as are zero or nonfinite transformed directions.
Trigonometry and general numerical angles are not exact-real certificates.

`observer(frame, path, ray=None)` carries the actual local SPACE direction and
origin through the same native attachment chain. An explicit positive-radius
`ray` selects a retained native ray instead. SPACE observation differs from
the historical candidate-exit readout; this choice is recorded, not hidden.

## Five raw channels and their baselines

For packet displacement `d = tip - origin`, attached count `h-1`, and ordinal
octave `k`, let `z = i**k`. Every Cartesian component is complexified separately.
No polar complex scalar replaces the normal-coordinate vector.

The positive normalization is `M = sum ||h*d||²`, over each retained packet and
carrier once. The base vector amplitude is `A = h*d / sqrt(M)`.

| Raw channel | Amplitude | Declared baseline |
| --- | --- | --- |
| zero-scale `C0` | `A` | retained base |
| octave `C+` | `z*A` | `C0` |
| reciprocal `C-` | `conj(z)*A` | `C0` |
| exact-ray `Ce` | `Iexact*A` | zero |
| near-ray `Cn` | `Inear*A` | zero |

The primary law is **`J = C0 + (C+ - C0) + (C- - C0) + Ce + Cn`**.
Scale channels are modulated copies; incidence channels are gated measurement
subfields. Subtracting `C0` from absent incidence fields would impose a
different, rejected law. Neutral scale with absent gated contributions gives
exactly one base. No gain is fitted to outcomes. Linear residual amplitudes
retain their literal meaning; there is no square-root amplitude remapping.

The symmetric reciprocal pair cancels its imaginary quadratures locally:
`J = (2*Re(z) - 1 + Iexact + Inear)*A` for one packet. The implementation retains
all five raw fields and applies the shared vector reducer before norms; it
does not claim five independent surviving quadratures. Cancellation can leave
a nonempty field with zero primary current. Such packets remain present.

`interfere` puts actual tips in open forward/back halfspaces of the supplied
observer, using a declared numerical resolution. It coherently adds retained
vector channel amplitudes in each halfspace, applies the five-channel law,
then computes full squared norms. The signed margin is forward energy minus
backward energy; support requires margin greater than the declared resolution.
Boundary packets remain retained but contribute to neither open halfspace.
All raw channels, residual coefficients, masks, primary vectors and energies
remain available in the result. `combine_channels` exposes the same reducer
for direct intermediate interventions; those are distinct from realizable
native-frame mutations.

## Physical attachment and coordinate change

`attach(cloud, parent, path)` verifies the intact intrinsic child, composes
actual parent attachments, prefixes occurrence/reference paths, and adds each
positive ancestor's ordinal octave. It agrees with the corresponding child
packets constructed inside the complete parent. A centered reference adds no
ordinal phase. All source data remain attached to the retained parent.

`carry` and `carry_observer` perform explicit coordinate maps. They carry
points with translation and directions without translation, and remeasure
full near angles. They do not add physical ordinal phases; use `attach` for
that operation. The admitted map profile has nonzero orthogonal source
columns, including native anisotropic attachments and common isometries;
general shears are explicitly outside this implementation profile.

Unrelated clouds are refused even when their axis names happen to agree.
They must share the actual native parent context or a constructed target
context. Before readout the implementation replays the retained frame,
occurrence heat/reference inputs, physical attachments, explicit coordinate
maps, selections, and SPACE join. Cached origins, tips, SPACE, reference rays,
octaves and incidence must agree with that reconstruction. Opaque context tags
cannot establish geometric validity; changing only those tags has no effect.
Common coordinate transformations of geometry and observer preserve the
constructed context. Input arrays are snapshotted read-only in retained results.

Native charts are reused only within one construction or replay operation, keyed
by their retained immutable source frame. Their private cache uses immutable
byte-backed arrays; it never caches occurrence heat, reference selection or
observer decisions. Each top-level replay starts a fresh cache. The public
`child_placement` wrapper keeps its original validation and map law; an internal
helper avoids rebuilding the same parent chart for each sibling.

## Whole-context SPACE gluing

The existing closed-gonol constructor cannot place an intact star inside a
star: stars have no distinguished exit. `glue_space(clouds, observers)` is a
separately declared geometric field construction for whole contexts. It does
not claim that missing closed-gonol operation exists, relabel a star as a
sequence, or remove a context.

Each supplied observer must be that carrier's actual SPACE, with finite
origin `o` and nonzero direction. Write its unit direction as `u`. The common
field identifies the oriented SPACE line and origin, while retaining each
carrier's entire orthogonal complement in its own coordinate block:

`T_i*x = (u_i.T*x, own_block((I-u_i*u_i.T)*x))`, offset `-T_i*o_i`.

The redundant full complement block makes the retention explicit:
`T_i.T*T_i = I`, and `x = o_i + u_i*y_shared + y_own_block`.
Every map is injective and isometric within numerical resolution. Carrier
complements are distinct; matching array indices never identify unrelated
normals. The construction retains source clouds, source observers, complete
matrices and offsets, coordinate roles, carried clouds and observers, and
the shared SPACE observer. Exchanging carriers only permutes their own blocks.

The owner need not repeat a general dense injection check on this particular
map: its isometry follows from the actual unit-SPACE construction. Arbitrary
public coordinate maps retain their injection checks. The explicit dense
matrix and its original point/direction evaluation order remain retained.
Factoring the same real-linear map into projection and residual changes
floating-point association and can change signed rounding at a boundary;
that computational shortcut is therefore not used in this profile.

Identifying the oriented SPACE line is an explicit additional candidate
assumption. It is not inferred semantic correspondence or a uniquely forced
physical law. Full vector amplitudes are added in this constructed basis
before norms; cross-carrier interference occurs on the actual shared line,
while independent complements remain independent. No scalar energy pooling
substitutes for this operation.

## Falsifiers and boundary

The construction can fail neutral-base recovery, each-channel participation,
native normal/incidence sensitivity, direct-versus-attached child equivalence,
common isometry covariance, whole-context reconstruction, multiplicity,
or nonempty cancellation retention. Invalid references, unrelated contexts,
collapsed directions and nonfinite realizations must refuse.

`hmmm`: numerical near-boundary certification, selection and ratification of
the coupling/gluing laws, broader native transport profiles, and downstream
semantic discrimination remain beyond what this construction establishes.
