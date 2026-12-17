"""Candidate. Intersect oriented half-disks along one recursive placement.

See the joint attention section of README.md for the geometry and limits.
"""
# === MODULE_BUILD ===
# id: joint_attention
#   module_name: joint_attention
#   module_kind: engine
#   summary: Carry each ray through a comparison tree and its enclosing charts.
#   owner: UCNS
#   public_surface: Surround, Trace
#   internal_surface: _field, _local, _moments
#   tests: hmmm
#   rollout: explicit import
#   rollback: omit joint attention
#   auth_boundary: none
#   storage_boundary: none
#   network_boundary: none
#   user_data_boundary: none
#   admin_only: false
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: simultaneous_placements
# given: closed frames, occurrence indices and nonnegative integer copies per ray
# then: preserve a single focused path through all charts, with exact signs per lane
# === END CONTRACTS ===
from dataclasses import dataclass
from fractions import Fraction as F
from math import lcm

from .attention import compare
from .normal_grid import centered, star, sequence
from .shape import inspect


@dataclass(frozen=True, slots=True)
class Trace:
    """One bit per constituent, in radius order. Lanes never mix."""
    overlay: tuple
    local: tuple
    window: tuple
    whole: tuple
    surround: tuple
    without_center: tuple
    without_siblings: tuple

    def paths(self, outer=None):
        last = self.surround if outer is None else outer
        return tuple(a & b & c & d for a, b, c, d in
                     zip(self.local, self.window, self.whole, last, strict=True))


def _validate(copies, lanes):
    if len(copies) != lanes or any(type(n) is not int or n < 0 for n in copies):
        raise ValueError('nonnegative integer multiplicities required per lane')


def _moments(rays, lanes):
    # Polar second moments of rays, including the perpendicular components.
    # Use one common integer unit for exact half-space tests in this chart.
    rows = []
    unit = 1
    for turn, square, copies in rays:
        _validate(copies, lanes)
        rows.append((turn, square, copies))
        unit = lcm(unit, square.denominator)
    if not rows:
        raise ValueError('empty field')
    for turn, square, copies in rows:
        scale = square.numerator * (unit // square.denominator)
        # The original ray is present even at zero exposure.
        yield turn, tuple(scale * (n + 1) for n in copies)


def _field(axes, rays, lanes):
    points = tuple(_moments(rays, lanes))
    result = [0] * lanes
    for i, axis in enumerate(axes):
        balance = [0] * lanes
        for t, area in points:
            # sign cos(t-axis) without trigonometry or a numerical tolerance.
            den = t.denominator * axis.denominator
            d = 4 * ((t.numerator * axis.denominator -
                      axis.numerator * t.denominator) % den)
            if d == den or d == 3 * den:
                continue
            if den < d < 3 * den:
                for j, m in enumerate(area):
                    balance[j] -= m
            else:
                for j, m in enumerate(area):
                    balance[j] += m
        for j, m in enumerate(balance):
            if m > 0:
                result[j] |= 1 << i
    return tuple(result)


def _local(node, frames, lanes):
    """Overlay the intact charts and their recursively shared radial segments."""
    if 'overlay' in node:
        for child in node['children']:
            yield from _local(child, frames, lanes)
        for turn, length, aligned in node['boundaries']:
            if aligned:
                yield turn, length * length, (0,) * lanes
    else:
        copies = next(frames)
        for (t, r, vector), n in zip(node['rays'], copies, strict=True):
            yield t, r*r + sum(v*v for v in vector.values()), n


def _sequence_rays(frame, copies, exit_copies):
    # A sequence keeps the preceding axes verbatim. Integrate each new
    # perpendicular component once instead of repeatedly squaring the prefix.
    normal = F()
    offset = 0
    for p, n in zip(frame, copies, strict=True):
        normal += sum(v*v for _, v in p.vector[offset:])
        offset = len(p.vector)
        if p is frame[-1]:
            _validate(n, len(exit_copies))
            _validate(exit_copies, len(n))
            n = tuple(a+b for a,b in zip(n, exit_copies, strict=True))
        yield p.turn, p.radius*p.radius + normal, n


def _point(p, copies):
    return p.turn, p.radius*p.radius + p.rise2, copies


class Surround:
    """Fixed portion of a centered star. Each sibling retains its own axes.

    The source uses the same local charts as attention.compare. The target
    uses the actual placed rays, including the center displacement. Keep
    occurrences separate even for identical spokes. No labels enter here.
    """

    def __init__(self, center, siblings, center_copies, sibling_copies):
        self.center = center
        self.lanes = len(center_copies)
        if not self.lanes:
            raise ValueError('empty multiplicity vector')
        # Build singly to keep multiplicities attached through equal-radius ties.
        local, placed = [], []
        for branch, copies in zip(siblings, sibling_copies, strict=True):
            satellite = star((branch,))
            local.append(_point(satellite[0], copies))
            placed.append(_point(centered(center, satellite)[1], copies))
        self.local = tuple(local)
        self.placed = tuple(placed)
        # The zero-radius origin retains its own intact interior chart.
        self.origin = tuple(_point(p, center_copies) for p in center)

    def trace(self, candidate, neighbors, local_copies, window, whole):
        """Measure a fresh proposal. Arguments are in occurrence order.

        neighbors contains one or two directly compared frames. local_copies
        contains one array per frame (candidate first), one vector per spoke.
        window and whole are (parts, index, copies per part, exit copies).
        """
        start = whole[1] - window[1]
        stop = start + len(window[0])
        if (start < 0 or whole[0][start:stop] != window[0]
                or whole[2][start:stop] != window[2]):
            raise ValueError('window must be an aligned slice of the whole')
        sides = window[0][:window[1]] + window[0][window[1]+1:]
        if any(f not in sides for f in neighbors) or (
                len(neighbors) == 2 and (neighbors[0] not in window[0][:window[1]]
                                         or neighbors[1] not in window[0][window[1]+1:])):
            raise ValueError('neighbor outside the intact window')
        if len(neighbors) not in (1, 2):
            raise ValueError('one or two comparison frames required')
        other = neighbors[0] if len(neighbors) == 1 else compare(*neighbors)
        _, tree = inspect(compare(candidate, other))
        frames = (candidate, *neighbors)
        if any(tuple(sorted(f, key=lambda p: p.radius)) != f or f[-1].radius != F(1, 2)
               for f in frames):
            raise ValueError('ordered sequence frames required')
        if len(local_copies) != len(frames):
            raise ValueError('one local array per chart required')
        ordered = iter(local_copies)
        axes = tuple(p.turn for p in candidate)
        overlay = _field(axes, _local(tree, ordered, self.lanes), self.lanes)
        local = overlay
        if len(neighbors) == 2:
            # The intact comparison is itself a chart. Its open half-disks
            # must carry the very same ray into the enclosing comparison.
            interior = _local(tree['children'][1], iter(local_copies[1:]), self.lanes)
            facing = _field(axes, interior, self.lanes)
            local = tuple(a & b for a, b in zip(overlay, facing, strict=True))
        if next(ordered, None) is not None:
            raise ValueError('unused local chart')

        def enclosing(spec):
            parts, i, copies, extra = spec
            if not 0 <= i < len(parts) or parts[i] != candidate:
                raise ValueError('detached focus')
            chart = sequence(parts)
            return chart, _field(axes, _sequence_rays(chart, copies, extra), self.lanes)

        _, near = enclosing(window)
        definition, full = enclosing(whole)
        # Carry each surviving axis in the orientation of its actual joint.
        # Do not rotate it by the receiving star's center as well.
        phase = definition[whole[1]].turn - candidate[-1].turn
        carried = tuple((t + phase) % 1 for t in axes)
        fresh = star((definition,))
        ray = _point(centered(self.center, fresh)[1], whole[3])
        main = _field(carried, (ray, *self.origin, *self.placed), self.lanes)
        bare = _field(carried, (_point(fresh[0], whole[3]), *self.local), self.lanes)
        alone = _field(carried, (ray, *self.origin), self.lanes)
        return Trace(overlay, local, near, full, main, bare, alone)
