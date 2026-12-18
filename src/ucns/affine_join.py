"""Candidate amalgamation of two whole charts at an explicit shared child.

The common child coordinates occur once. Each parent's complete complementary
directions remain in a separate block, so no whole is reduced to that child.
"""
# === MODULE_BUILD ===
# id: affine_join
# module_name: affine_join
# module_kind: engine
# summary: Join complete native charts through one explicitly shared occurrence
# owner: UCNS
# public_surface: SharedCharts, SharedSupport, shared_occurrence, shared_support
# internal_surface: _path_map, _left_inverse, _join_map, _packets
# tests: none
# rollout: explicit source-occurrence coupling candidate
# rollback: omit candidate join
# auth_boundary: none
# storage_boundary: none
# network_boundary: none
# user_data_boundary: none
# admin_only: false
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: native_shared_occurrence_join
# given: two replayable native wholes and explicit paths to identical closed child geometry
# then: identify their child coordinate blocks while retaining separate complete complementary coordinates and both original constructions
# id: native_shared_support
# given: an explicit joined occurrence geometry
# then: carry all recursive origin-to-tip packets, count its shared subtree once, and expose signed forward/back complete-vector energy about shared SPACE before returning support
# === END CONTRACTS ===
from dataclasses import dataclass
import numpy as np
from .native_observables import AffinePlacement, chart_points, child_placement, _readonly


def _path_map(frame, path):
    chart = chart_points(frame)
    dim = len(chart.axes)+2
    placement = AffinePlacement(chart.axes, chart.axes, _readonly(np.eye(dim)),
                               _readonly(np.zeros(dim)), ())
    current = frame
    for index in path:
        step = child_placement(current, index)
        placement = placement.compose(step)
        current = tuple(sorted(current, key=lambda s: (s.radius, s)))[index].interior
    return current, placement


def _left_inverse(matrix):
    # These native placement columns are orthogonal: one rotated polar plane
    # plus independently prefixed normal axes. Preserve small nonzero scales
    # instead of letting an SVD rank cutoff delete complete dimensions.
    sizes = np.max(np.abs(matrix), axis=0)
    if not np.isfinite(matrix).all() or np.any(sizes == 0):
        raise ArithmeticError('nonfinite or collapsed native placement')
    unit = matrix / sizes
    norms = (unit*unit).sum(0)
    gram = unit.T @ unit
    if not np.allclose(gram, np.diag(norms), atol=1e-12, rtol=1e-12):
        raise ValueError('native placement columns must remain orthogonal')
    inverse = unit.T / (sizes*norms)[:, None]
    if not np.isfinite(inverse).all():
        raise ArithmeticError('native inverse exceeds numerical range')
    return inverse


def _join_map(placement, target_axes, shared_dim, block_start):
    inverse = _left_inverse(placement.matrix)
    dimension = placement.matrix.shape[0]
    complement = np.eye(dimension)-placement.matrix @ inverse
    matrix = np.zeros((len(target_axes)+2, dimension))
    matrix[:shared_dim] = inverse
    matrix[block_start:block_start+dimension] = complement
    offset = -matrix @ placement.offset
    return AffinePlacement(placement.target_axes, target_axes, _readonly(matrix),
                           _readonly(offset), placement.steps)


@dataclass(frozen=True, slots=True, eq=False)
class SharedCharts:
    """Both original wholes, explicit paths, shared child and injective maps.

    The first shared_dimension coordinates are in the child's own basis.
    The next left_dimension coordinates retain the left complement; the
    final right_dimension coordinates retain the right complement.
    Complement blocks are redundant ambient coordinates, not collapsed PCA.
    """
    left: tuple
    right: tuple
    left_path: tuple
    right_path: tuple
    shared: tuple
    left_attachment: AffinePlacement
    right_attachment: AffinePlacement
    left_map: AffinePlacement
    right_map: AffinePlacement
    shared_dimension: int
    left_dimension: int
    right_dimension: int

    @property
    def left_points(self):
        return self.left_map.apply(chart_points(self.left).points)

    @property
    def right_points(self):
        return self.right_map.apply(chart_points(self.right).points)

    def recover(self, points, *, side):
        """Recover an original parent from its shared and complementary blocks."""
        if side not in ('left', 'right'):
            raise ValueError('side must be left or right')
        attachment = self.left_attachment if side == 'left' else self.right_attachment
        start = self.shared_dimension + (0 if side == 'left' else self.left_dimension)
        dimension = self.left_dimension if side == 'left' else self.right_dimension
        points = np.asarray(points, dtype=float)
        if points.shape[-1] != self.shared_dimension+self.left_dimension+self.right_dimension:
            raise ValueError('points do not inhabit this joined chart')
        return (attachment.apply(points[..., :self.shared_dimension])
                + points[..., start:start+dimension])


def shared_occurrence(left, left_path, right, right_path):
    """Join two declared occurrence contexts without corpus labels or phases.

    Paths contain native radius-order slots, including a centered origin.
    The caller explicitly chooses the identification; equality of geometry
    alone does not assert source-event identity. Multiplicity remains in paths.

    The candidate ambient metric is the direct sum of the shared child's local
    coordinates and each full parent's residual coordinates. This is an
    explicit geometric choice, not a claim of a unique cross-context metric.
    """
    if not isinstance(left_path, tuple) or not isinstance(right_path, tuple):
        raise TypeError('explicit occurrence paths must be tuples')
    child_a, a = _path_map(left, left_path)
    child_b, b = _path_map(right, right_path)
    if child_a != child_b or a.source_axes != b.source_axes:
        raise ValueError('declared occurrences do not share identical closed geometry')
    d = a.matrix.shape[1]
    n, m = a.matrix.shape[0], b.matrix.shape[0]
    # The two shared polar coordinates remain first. Every remaining block
    # is addressed by its actual source basis and embedding role, not meaning.
    axes = (tuple((0, *key) for key in a.source_axes)
            + tuple((1, j) for j in range(n))
            + tuple((2, j) for j in range(m)))
    am = _join_map(a, axes, d, d)
    bm = _join_map(b, axes, d, d+n)
    return SharedCharts(left, right, left_path, right_path, child_a, a, b,
                        am, bm, d, n, m)


def _packets(frame, placement, path, stop, role):
    if path == stop:
        return
    local = chart_points(frame)
    ordered = tuple(sorted(frame, key=lambda s: (s.radius, s)))
    for i, spoke in enumerate(ordered):
        if spoke.radius:
            yield (placement.apply(local.origin), placement.apply(local.points[i]),
                   (role, *path, i))
        if spoke.interior:
            yield from _packets(spoke.interior,
                placement.compose(child_placement(frame, i)), (*path, i), stop, role)


@dataclass(frozen=True, slots=True, eq=False)
class SharedSupport:
    """Full recursive packets and the declared geometric directional readout."""
    construction: SharedCharts
    origins: np.ndarray
    tips: np.ndarray
    addresses: tuple
    amplitudes: np.ndarray
    front_mask: np.ndarray
    back_mask: np.ndarray
    front_field: np.ndarray
    back_field: np.ndarray
    front_energy: float
    back_energy: float
    margin: float
    supported: bool
    observer_path: tuple | None
    observer_origin: np.ndarray
    observer_axis: np.ndarray


def shared_support(join, *, observer_path=None):
    """Candidate forward/back complete-vector interference about shared SPACE.

    Visit each positive-radius native occurrence at every recursive scale.
    Parent charts retain their own packets; the identified child subtree is
    included once, in its original local basis, not once per context. Every
    packet retains both its carried origin and tip. No corpus identifier,
    role count, answer, ranking score or reconstructed text enters this law.

    Embed each displacement as (x+i*y, normal coordinates), divide all vectors
    by their common positive total squared-mass root, and sum separately in
    the forward and backward SPACE halfspaces of the shared origin. Support
    requires positive front-minus-back squared norm. Boundary packets remain
    visible but belong to neither open halfspace. A zero net vector is a
    represented cancellation, never a deleted or undefined packet.

    By default the observer is the common child's origin and SPACE axis. An
    explicit observer_path selects a closed occurrence in the right whole;
    its actual origin and SPACE direction travel through the same full affine
    maps as its geometry. The source match and observer can be different
    occurrences without relabeling either one's placement.

    The 1e-12 margin is a numerical resolution guard, not a learned threshold.
    This candidate readout is distinct from historical scalar SPACE support.
    """
    if not isinstance(join, SharedCharts):
        raise TypeError('an explicit SharedCharts construction is required')
    dimension = len(join.left_map.target_axes)+2
    embed = np.zeros((dimension, join.shared_dimension))
    embed[:join.shared_dimension] = np.eye(join.shared_dimension)
    common = AffinePlacement(join.left_attachment.source_axes,
        join.left_map.target_axes, _readonly(embed), _readonly(np.zeros(dimension)), ())
    packets = [*_packets(join.left, join.left_map, (), join.left_path, 'left'),
               *_packets(join.right, join.right_map, (), join.right_path, 'right'),
               *_packets(join.shared, common, (), None, 'shared')]
    origins = np.stack([p[0] for p in packets])
    tips = np.stack([p[1] for p in packets])
    vectors = tips-origins
    mass = float((vectors*vectors).sum())
    if not np.isfinite(vectors).all() or not np.isfinite(mass) or mass <= 0:
        raise ArithmeticError('complete native packet mass is not finite and positive')
    amplitudes = np.column_stack((vectors[:, 0]+1j*vectors[:, 1], vectors[:, 2:]))/np.sqrt(mass)
    if observer_path is None:
        origin = common.apply(chart_points(join.shared).origin)
        axis = embed[:, 0]
    else:
        if not isinstance(observer_path, tuple):
            raise TypeError('observer occurrence path must be a tuple')
        observer, placement = _path_map(join.right, observer_path)
        carried = join.right_map.compose(placement)
        origin = carried.apply(chart_points(observer).origin)
        local_space = np.zeros(len(placement.source_axes)+2)
        local_space[0] = 1.
        axis = carried.directions(local_space)
    position = tips-origin
    # SPACE is an actual mapped native direction, never a semantic label.
    guard = 1e-12*np.linalg.norm(position, axis=1)*np.linalg.norm(axis)
    projection = position @ axis
    front_mask, back_mask = projection > guard, projection < -guard
    front = amplitudes[front_mask].sum(0)
    back = amplitudes[back_mask].sum(0)
    fe, be = float(np.vdot(front, front).real), float(np.vdot(back, back).real)
    margin = fe-be
    return SharedSupport(join, _readonly(origins), _readonly(tips),
        tuple(p[2] for p in packets), _readonly(amplitudes),
        _readonly(front_mask), _readonly(back_mask), _readonly(front), _readonly(back),
        fe, be, margin, bool(margin > 1e-12), observer_path,
        _readonly(origin), _readonly(axis))
