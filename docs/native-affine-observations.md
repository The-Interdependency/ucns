# Native local observations and full child placement (candidate)

`ucns.native_observables` keeps the complete normal-grid coordinate basis in
local geometry observations. `chart_points` validates the frame, returns its
actual affine origin and all endpoints, and retains exact turns, radii and
normal coordinates alongside the numerical Cartesian view. Axis keys, including
zero-valued support, are preserved. A chart is not replaced by its planar view.

`native_symmetry` verifies the existing carrier rotation/reflection family
against the complete local configuration, with the native normal axes fixed.
It preserves radius and multiplicity. It does not claim to enumerate arbitrary
orthogonal automorphisms or the symmetries of every recursive interior.
Historical planar symmetry remains available in `ucns.shape` as a projection.

`frame_ray_incidence` observes full-dimensional rays from one chart's actual
origin. Coincidence requires equal polar turn and equal exact rational normal
slopes. Near incidence uses the full ambient angle and an explicitly supplied
cone in turns; it excludes exact coincidences. An explicit reference chooses
one local ray. Without one, every unordered pair participates. An unordered
star is never assigned an invented exit. Recursive frames can each be observed
in their own chart without silently identifying their bases.

`closest_affine_rays` retains both origins, both forward directions and every
coordinate in an explicitly shared basis. It reports closest forward points,
parameters and the numerical separation vector. It does not convert a small
residual into an exact-incidence claim or impose a distance cutoff.

## Complete child placement

The existing native constructor records an attached child's exit heading and
its terminal normal coordinates. The new explicit candidate extends that
attachment to every point and direction of the intact child. For parent slot
radius `r`, child exit radius `e`, and exit-heading difference `t`:

- The polar plane rotates by `t` and scales by `r/e`.
- Every child normal axis receives its actual parent occurrence prefix and
  scales by `r`, as in `normal_grid._advance`.
- The fixed normal offset equals the parent's endpoint minus the mapped child
  exit. The child exit lands on that endpoint; the child's origin and other
  points move through the same map.

This map is anisotropic. It is not called a rigid motion or an isometry, and a
single endpoint does not uniquely determine a body map. The stated extension
is the candidate under evaluation. Its exact descriptors retain the slot,
turn, polar scale, normal scale and reference status; the matrix is a numerical
Cartesian realization. The complete child remains available in its own local
frame. Its geometry is not replaced by its parent-scale image.

A centered zero-radius reference is handled separately. Its unit scales retain
the center's geometry; normal axes receive the constructor's `-1` prefix and a
planar translation moves the center's exit to the stored centered origin. It
does not multiply an entire center by zero.

`child_placement(parent, index)` returns this map in native radius order,
including a centered origin when present. `apply` transforms points;
`directions` applies only the linear part. `upper.compose(lower)` carries a
complete descendant through both declared native bases, retaining the chain
of placement descriptions. No projection or normalization intervenes.

## Retained complex contributions

`ComplexSweep.occurrence_fields(frame, spins, heat, lower)` exposes the existing
native contributions before the local sum. The axes are occurrence,
hot/cold, octave lane, draw. Each occurrence contains its local complex wave
and its corresponding transported child field. It introduces no new phase,
gain, heat-coordinate coupling or metric-selection law. The existing `_moment`
keeps its original sum-then-add ordering; summing the exposed occurrences
agrees to floating summation precision.

Native mixed frames are now admitted by `NestedSweep` and `ComplexSweep`:
primitive occurrences retain their own wave, while occurrences with interiors
also carry their child field. A missing interior contributes no child wave;
it is not replaced with an external reconstruction or zeroed local occurrence.

## hmmm

These constructions do not by themselves select a semantic answer, establish
an arbitrary cross-domain coupling law, assign geometric phases to named
corpus roles, enumerate all ambient symmetries, or establish exact numerical
incidence between transcendental Cartesian coordinates. Candidate affine
transport and the existing complex exit-phase transport are distinct declared
operations; one must not be silently substituted for the other.
