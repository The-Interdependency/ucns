"""Local observations retaining the normal grid's complete affine coordinates.

Carrier symmetry is tested in the full native chart with the normal axes fixed.
It is not a search over all orthogonal automorphisms. Recursive frames keep
their own charts; no undeclared whole-body transport is inferred between them.
"""
# === MODULE_BUILD ===
# id: native_observables
# module_name: native_observables
# module_kind: engine
# summary: Preserve native normal coordinates in symmetry and affine ray observations
# owner: UCNS
# public_surface: NativeChart, RayIncidence, AffineRayDistance, AffinePlacement, chart_points, native_symmetry, frame_ray_incidence, closest_affine_rays, child_placement
# internal_surface: _readonly, _ray_data, _coincident, _child_placement_from_charts
# tests: none
# rollout: explicit native-observable imports; historical polar controls unchanged
# rollback: omit new observable imports
# auth_boundary: none
# storage_boundary: none
# network_boundary: none
# user_data_boundary: none
# admin_only: false
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: native_local_observations
# given: a replayable local normal-grid sequence, star or centered star
# then: retain actual origin and normal axes; verify carrier symmetries and ray directions in their complete local chart
# id: affine_forward_distance
# given: finite affine origins and nonzero directions in one explicitly shared coordinate basis
# then: minimize the distance between the two forward rays without a caller-invented incidence threshold
# id: native_affine_child_placement
# given: a replayable parent chart with an intact sequence child
# then: construct an explicit anisotropic affine embedding that lands the child exit on its parent endpoint and retains the full child in its local chart
# === END CONTRACTS ===
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from math import cos, sin, tau

import numpy as np

from .normal_grid import normal_vectors


def _readonly(value):
    value.setflags(write=False)
    return value


@dataclass(frozen=True, slots=True, eq=False)
class NativeChart:
    """Ordered local endpoints; all vectors share ``axes`` after the polar plane.

    ``origin`` is the actual centered origin, or zero in an uncentered chart.
    ``rays`` retain exact turn, polar radius and relative normal coordinates.
    Zero normal entries remain available as native axis support.
    """
    axes: tuple
    points: np.ndarray
    origin: np.ndarray
    rays: tuple


def _ray_data(frame):
    ordered = tuple(sorted(frame, key=lambda s: (s.radius, s)))
    vectors = tuple(normal_vectors(ordered))  # validates the native construction
    base = vectors[0] if not ordered[0].radius else {}
    rays = tuple((s.turn, s.radius, tuple((k, v.get(k, F())-base.get(k, F()))
                      for k in sorted(v.keys() | base.keys())))
                 for s, v in zip(ordered, vectors, strict=True) if s.radius)
    return ordered, vectors, base, rays


def chart_points(frame):
    """Materialize one declared chart, with its actual affine origin intact.

    Trigonometric coordinates are numerical; exact turn and normal data are
    retained separately. This is not a construction of a new coordinate basis.
    """
    ordered, vectors, base, rays = _ray_data(frame)
    keys = tuple(sorted({k for v in vectors for k in v}))
    points = np.zeros((len(ordered), len(keys)+2))
    origin = np.zeros(len(keys)+2)
    for j, k in enumerate(keys, 2):
        origin[j] = float(base.get(k, F()))
    quarter = {F(): (1., 0.), F(1, 4): (0., 1.),
               F(1, 2): (-1., 0.), F(3, 4): (0., -1.)}
    for i, (s, v) in enumerate(zip(ordered, vectors, strict=True)):
        x, y = quarter.get(s.turn, (cos(tau*float(s.turn)), sin(tau*float(s.turn))))
        points[i, :2] = float(s.radius)*x, float(s.radius)*y
        for j, k in enumerate(keys, 2):
            points[i, j] = float(v.get(k, F()))
    return NativeChart(keys, _readonly(points), _readonly(origin), rays)


def native_symmetry(frame):
    """Exact carrier rotations/reflections that preserve every native normal.

    The tested transform is ``(turn, radius, normal) ->
    (sign*turn + offset, radius, normal)`` about the actual local origin.
    Multiplicity and zero-axis support are retained. These are symmetries of
    the full local chart under this declared transform family, not all O(n).
    """
    _, _, _, rays = _ray_data(frame)
    raw = Counter(rays)
    t0, r0, u0 = rays[0]
    return {sign: tuple(sorted(offset for offset in
                {(t-sign*t0) % 1 for t, r, u in raw if r == r0 and u == u0}
                if all(raw[((sign*t+offset) % 1, r, u)] == n
                       for (t, r, u), n in raw.items())))
            for sign in (1, -1)}


@dataclass(frozen=True, slots=True)
class RayIncidence:
    """Counts and angles for explicitly paired forward rays of one chart."""
    exact: int
    near: int
    pairs: tuple
    angles: tuple


def _coincident(a, b):
    t, r, u = a
    h, s, v = b
    x, y = dict(u), dict(v)
    return t == h and all(s*x.get(k, F()) == r*y.get(k, F())
                         for k in x.keys() | y.keys())


def frame_ray_incidence(frame, tolerance=F(), *, reference=None):
    """Measure full native origin rays; ``tolerance`` is a cone in turns.

    With no reference, visit each unordered pair once. An explicit reference
    selects one nonzero-radius ray in native radius order; no exit is invented
    for an unordered star. Coincidence is exact, using polar turn and rational
    normal slopes. Near incidence is a numerical angle in the full ambient
    chart, excludes exact coincidence, and does not use a distance cutoff.
    """
    if not 0 <= tolerance < F(1, 4):
        raise ValueError('near cone must stay in the forward half-plane')
    chart = chart_points(frame)
    rays = chart.rays
    p = chart.points[-len(rays):] - chart.origin
    if reference is not None:
        if type(reference) is not int or not 0 <= reference < len(rays):
            raise ValueError('reference must identify a nonzero-radius local ray')
        pairs = tuple((reference, j) for j in range(len(rays)) if j != reference)
    else:
        pairs = tuple((i, j) for i in range(len(rays)) for j in range(i+1, len(rays)))
    lengths = np.linalg.norm(p, axis=1)
    if not np.isfinite(p).all() or not np.isfinite(lengths).all() or np.any(lengths == 0):
        raise ArithmeticError('native ray coordinates exceed numerical range')
    exact = near = 0
    angles = []
    for i, j in pairs:
        same = _coincident(rays[i], rays[j])
        a, b = p[i]/lengths[i], p[j]/lengths[j]
        # atan2 of the difference/sum remains accurate for very small cones.
        angle = float(2*np.arctan2(np.linalg.norm(a-b), np.linalg.norm(a+b))/tau)
        angles.append(0. if same else angle)
        exact += same
        near += not same and 0 < angle <= float(tolerance)
    return RayIncidence(exact, near, pairs, tuple(angles))


@dataclass(frozen=True, slots=True, eq=False)
class AffineRayDistance:
    """Closest forward parameters and residual, with no incidence verdict."""
    left_parameter: float
    right_parameter: float
    left_point: np.ndarray
    right_point: np.ndarray
    residual: np.ndarray
    distance: float


def closest_affine_rays(origin_a, direction_a, origin_b, direction_b):
    """Closest points on ``origin + parameter*direction``, parameter >= 0.

    Both rays must already inhabit the same declared basis. Affine offsets
    and every native coordinate participate. The returned numerical residual
    is an observation, not an exact-incidence assertion. Callers may retain it
    without imposing an arbitrary tolerance or promoting it to exact geometry.
    """
    a, u, b, v = (np.asarray(x, dtype=float) for x in
                  (origin_a, direction_a, origin_b, direction_b))
    if (a.ndim != 1 or not len(a) or any(x.shape != a.shape for x in (u, b, v))
            or not all(np.isfinite(x).all() for x in (a, u, b, v))):
        raise ValueError('finite rays in one shared coordinate basis required')
    # Solve the two-dimensional constrained problem exactly for the supplied
    # binary Cartesian coordinates. A numerical rank cutoff would erase an
    # independent near-parallel direction and incorrectly report separation.
    aa, uu, bb, vv = (tuple(F(float(z)) for z in row) for row in (a, u, b, v))
    w = tuple(x-y for x, y in zip(aa, bb))
    def dot(x, y):
        return sum((p*q for p, q in zip(x, y)), F())
    u2, v2, uv, uw, vw = dot(uu, uu), dot(vv, vv), dot(uu, vv), dot(uu, w), dot(vv, w)
    if not u2 or not v2:
        raise ValueError('nonzero ray directions required')
    candidates = [(F(), max(F(), vw/v2)), (max(F(), -uw/u2), F())]
    determinant = u2*v2-uv*uv
    if determinant:
        left = (uv*vw-v2*uw)/determinant
        right = (u2*vw-uv*uw)/determinant
        if left >= 0 and right >= 0:
            candidates.append((left, right))
    def residual_at(st):
        return tuple(x+st[0]*p-st[1]*q for x, p, q in zip(w, uu, vv))
    left, right = min(candidates, key=lambda st: dot(residual_at(st), residual_at(st)))
    exact_residual = residual_at((left, right))
    x = np.array([float(z+left*p) for z, p in zip(aa, uu)])
    y = np.array([float(z+right*p) for z, p in zip(bb, vv)])
    residual = np.array([float(z) for z in exact_residual])
    distance = float(np.linalg.norm(residual))
    parameters = float(left), float(right)
    if (not all(np.isfinite(z).all() for z in (x, y, residual))
            or not np.isfinite(parameters).all() or not np.isfinite(distance)
            or (not distance and any(exact_residual))):
        raise ArithmeticError('affine closest points exceed numerical range')
    return AffineRayDistance(*parameters, _readonly(x), _readonly(y),
                             _readonly(residual), distance)


@dataclass(frozen=True, slots=True, eq=False)
class AffinePlacement:
    """Explicit full-coordinate child embedding candidate, never an isometry.

    Each step records (slot, turn, planar scale, normal scale, reference).
    Matrices are numerical realizations of those exact native descriptors.
    The source construction remains retained by the caller; it is not replaced
    by its transformed endpoint cloud.
    """
    source_axes: tuple
    target_axes: tuple
    matrix: np.ndarray
    offset: np.ndarray
    steps: tuple

    def apply(self, points):
        """Carry all points, including the child origin and every interior tip."""
        points = np.asarray(points, dtype=float)
        if points.ndim < 1 or points.shape[-1] != self.matrix.shape[1]:
            raise ValueError('points do not inhabit the declared source basis')
        if not np.isfinite(points).all():
            raise ValueError('finite points required')
        result = points @ self.matrix.T + self.offset
        if not np.isfinite(result).all():
            raise ArithmeticError('carried points exceed numerical range')
        return result

    def directions(self, vectors):
        """Linear part only: translation does not act on ray directions."""
        vectors = np.asarray(vectors, dtype=float)
        if vectors.ndim < 1 or vectors.shape[-1] != self.matrix.shape[1]:
            raise ValueError('directions do not inhabit the declared source basis')
        if not np.isfinite(vectors).all():
            raise ValueError('finite directions required')
        result = vectors @ self.matrix.T
        if not np.isfinite(result).all():
            raise ArithmeticError('carried directions exceed numerical range')
        return result

    def compose(self, lower):
        """Return self after lower, retaining both placement descriptions."""
        if not isinstance(lower, AffinePlacement) or self.source_axes != lower.target_axes:
            raise ValueError('affine maps do not share an intermediate native basis')
        matrix = self.matrix @ lower.matrix
        offset = self.matrix @ lower.offset + self.offset
        if (not np.isfinite(matrix).all() or not np.isfinite(offset).all()
                or np.any(np.max(np.abs(matrix), axis=0) == 0)):
            raise ArithmeticError('composed native placement exceeds numerical range')
        return AffinePlacement(lower.source_axes, self.target_axes,
            _readonly(matrix), _readonly(offset),
            (*lower.steps, *self.steps))


def child_placement(frame, index):
    """Construct the declared full-body affine extension of a native attachment.

    For a nonzero slot, polar scale is parent.radius / child.exit.radius;
    normal scale is parent.radius, matching normal_grid._advance. Rotation is
    the exit-heading difference. Normal translation is the parent endpoint
    minus the scaled, occurrence-prefixed child exit. All source axes survive.

    A centered zero-radius reference is distinct: unit scale retains the
    center's geometry, its normal axes receive the existing -1 prefix, and a
    planar translation places its exit at the stored centered origin.

    This is an explicit candidate affine extension, not a claim that one
    endpoint uniquely determines it or that anisotropic scaling is rigid.
    Index includes the centered origin and follows native radius order.
    """
    parent = chart_points(frame)
    ordered = tuple(sorted(frame, key=lambda s: (s.radius, s)))
    if type(index) is not int or not 0 <= index < len(ordered):
        raise ValueError('index must identify a native parent occurrence')
    spoke = ordered[index]
    if not spoke.interior:
        raise ValueError('an intact sequence child is required')
    child = chart_points(spoke.interior)
    return _child_placement_from_charts(ordered,index,parent,child)


def _child_placement_from_charts(ordered, index, parent, child):
    """Construct the same map from charts already built by the native owner.

    Internal construction reuse only. The public wrapper still validates and
    materializes both source frames; callers cannot supply it prepared charts.
    """
    spoke = ordered[index]
    exit_spoke = max(spoke.interior, key=lambda s: s.radius)
    reference = not spoke.radius
    simultaneous = spoke.radius == 1
    centered = not ordered[0].radius
    prefix = -1 if reference else (index-int(centered) if simultaneous else index)
    turn = F() if reference else (spoke.turn-exit_spoke.turn) % 1
    polar_scale = F(1) if reference else spoke.radius/exit_spoke.radius
    normal_scale = F(1) if reference else spoke.radius
    matrix = np.zeros((len(parent.axes)+2, len(child.axes)+2))
    exact_quarters = {F(): (1., 0.), F(1, 4): (0., 1.),
                      F(1, 2): (-1., 0.), F(3, 4): (0., -1.)}
    c, s = exact_quarters.get(turn, (cos(tau*float(turn)), sin(tau*float(turn))))
    matrix[:2, :2] = float(polar_scale)*np.array(((c, -s), (s, c)))
    positions = {key: j+2 for j, key in enumerate(parent.axes)}
    for j, key in enumerate(child.axes, 2):
        target = (prefix, *key)
        if target not in positions:
            raise ValueError('parent attachment omitted a child normal axis')
        matrix[positions[target], j] = float(normal_scale)
    # No receiving values replace child coordinates: the offset is fixed by
    # the retained construction and the complete exit-landing requirement.
    offset = parent.points[index] - matrix @ child.points[-1]
    if (not np.isfinite(matrix).all() or not np.isfinite(offset).all()
            or np.any(np.max(np.abs(matrix), axis=0) == 0)):
        raise ArithmeticError('native placement exceeds numerical range')
    return AffinePlacement(child.axes, parent.axes, _readonly(matrix),
        _readonly(offset), ((index, turn, polar_scale, normal_scale, reference),))
