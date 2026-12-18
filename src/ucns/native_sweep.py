"""Candidate full orbits of oriented normal-grid walks. No display projection."""
# === MODULE_BUILD ===
# id: native_sweep
#   module_name: native_sweep
#   module_kind: engine
#   summary: Construct axial orbit profiles and intersect their open angular cells.
#   owner: UCNS
#   public_surface: orbits, Sweep, SpaceSweep, HarmonicSweep, PerspectiveSweep, NestedSweep, ComplexSweep
#   internal_surface: _walk, _layers, _profile, _interference, _cells, _intersection, _angles, _space_cells, _carry, _octaves, _waves, _width, _spin_coefficients
#   tests: hmmm
#   rollout: explicit import
#   rollback: omit native sweep
#   auth_boundary: none
#   storage_boundary: none
#   network_boundary: none
#   user_data_boundary: none
#   admin_only: false
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: native_orbit_support
# given: nested comparison, aligned sequence placements and centered star with attached multiplicities
# then: intersect positive-width support across axial sweeps and recursively enclosing charts
# === END CONTRACTS ===
from fractions import Fraction as F
from functools import lru_cache
from math import cos, sin, tau, atan2, log2, isfinite

import numpy as np

from .attention import Gonol, compare
from .normal_grid import centered, sequence, star


@lru_cache(maxsize=8192)
def _angles(t):
    return cos(tau * float(t)), sin(tau * float(t))


def orbits(points, starts):
    """Rows are tips, starts are the preceding walk points (zero at a root).

    About each fixed unit u, the full stabilizer orbit of a segment a..b
    has height linear in s and squared transverse radius quadratic in s.
    Return endpoint heights, quadratic Bernstein coefficients and integrated
    squared section radii for both the walk and the origin spokes.
    """
    p = np.asarray(points, dtype=float)
    a = np.asarray(starts, dtype=float)
    if p.ndim != 2 or a.shape != p.shape or not len(p) or p.shape[1] < 2:
        raise ValueError('paired native points required')
    lengths = np.linalg.norm(p, axis=1)
    if (not np.isfinite(p).all() or not np.isfinite(a).all()
            or not np.all(lengths) or not np.isfinite(lengths).all()):
        raise ValueError('finite nonzero tips and finite starts required')
    # SO(2) has no nontrivial rotations fixing a line. In a purely planar
    # chart use only its origin orbit. Otherwise keep every native coordinate
    # and every occurrence axis, including repeated directions.
    if p.shape[1] == 2:
        h = k = np.zeros((len(p), 1))
    else:
        directions = p / lengths[:, None]
        h = np.column_stack((a, a @ directions.T))
        k = np.column_stack((p, p @ directions.T))
    aa = (a*a).sum(1)[:, None] - h*h
    ab = (a*p).sum(1)[:, None] - h*k
    bb = (p*p).sum(1)[:, None] - k*k
    # Subtraction loses narrow orbits near an axis. Form the transverse
    # vectors directly for those sections instead of dropping small radii.
    if p.shape[1] > 2:
        scale = (a*a+p*p).sum(1)[:, None]
        rows, columns = np.nonzero(aa+bb <= 1e-9*scale)
        # A collinear walk can select every pair. Bound each temporary
        # matrix to 2**17 doubles, or one vector for very wide charts.
        batch = max(1, (1 << 17) // p.shape[1])
        for first in range(0, len(rows), batch):
            i = rows[first:first+batch]
            j = columns[first:first+batch]
            axes = np.zeros((len(i), p.shape[1]))
            coord = j < p.shape[1]
            axes[np.flatnonzero(coord), j[coord]] = 1
            axes[~coord] = directions[j[~coord]-p.shape[1]]
            x = a[i] - h[i, j, None]*axes
            y = p[i] - k[i, j, None]*axes
            aa[i, j] = (x*x).sum(1)
            ab[i, j] = (x*y).sum(1)
            bb[i, j] = (y*y).sum(1)
    # Integral along a..b is (aa+ab+bb)/3. A separate 0..b contributes
    # bb/3 only when the incoming walk is not already that spoke.
    mass = (aa + ab + bb + np.any(a, axis=1)[:, None]*bb) / 3
    return (h, k), (aa, ab, bb), np.maximum(mass, 0)


def _walk(frame, heat):
    return [(s.turn, s.radius, s.vector, n, i > 0)
            for i, (s, n) in enumerate(zip(frame, heat, strict=True))]


def _layers(node, counts):
    if not isinstance(node, Gonol):
        return _walk(node, next(counts))
    left, right = (_layers(child, counts) for child in node.branches)
    # Intersections are themselves available to the enclosing comparison.
    rays = left + right
    for t, r, u, _, _ in left:
        for angle, length, v, _, _ in right:
            if t != angle:
                continue
            a, b = dict(u), dict(v)
            if all(a.get(k, 0)*length == b.get(k, 0)*r for k in a.keys() | b.keys()):
                rays.append((t, min(r, length), u if r <= length else v, 0, False))
    return rays


def _profile(rows, phase, *, axial=False):
    # Preserve normal paths (including zero-valued axes) through the spin.
    keys = sorted({key for _, _, vector, _, _ in rows for key, _ in vector})
    columns = {key: i+2 for i, key in enumerate(keys)}
    p = np.zeros((len(rows), len(keys)+2))
    starts = np.zeros_like(p)
    heat = []
    events = {}
    initial = []
    for i, (t, r, vector, n, linked) in enumerate(rows):
        if type(n) is not int or n < 0:
            raise ValueError('nonnegative integer multiplicity required')
        x, y = _angles(t)
        if axial and t % 1 == F(1, 2):
            y = 0.0  # sin(pi) is exactly zero on the SPACE line.
        p[i, :2] = float(r)*x, float(r)*y
        for key, value in vector:
            p[i, columns[key]] = float(value)
        if linked:
            starts[i] = p[i-1]
        heat.append(1+n)
        lo, hi = (t-phase-F(1, 4)) % 1, (t-phase+F(1, 4)) % 1
        initial.append(1 if lo > hi else -1)
        events.setdefault(lo, []).append((i, 2))
        events.setdefault(hi, []).append((i, -2))
    return p, starts, heat, events, initial


def _interference(events, initial, weights):
    angles = sorted(events.keys() | {F()})
    steps = np.zeros((len(angles), len(initial)))
    steps[0] = initial
    for j, angle in enumerate(angles):
        for i, change in events.get(angle, ()):
            steps[j, i] += change
    positive = steps.cumsum(0) @ weights > 1e-12 * weights.sum(0)
    return angles, positive


def _cells(rows, phase=F()):
    p, starts, heat, events, initial = _profile(rows, phase)
    _, _, mass = orbits(p, starts)
    heat = np.asarray(heat, dtype=float)[:, None]
    raw = (p*p).sum(1)[:, None]
    # Ignore only axes with numerically zero transverse extent. Resolve
    # near-balanced cells conservatively, never by proposal order.
    keep = mass.sum(0) > 1e-28 * raw.sum()
    if not keep.any():
        raise ArithmeticError('unresolved orbit extent')
    mass = mass[:, keep]
    count = mass.shape[1]
    weights = np.column_stack((mass*heat, mass, raw*heat))
    angles, positive = _interference(events, initial, weights)
    flags = (positive[:, :count].all(1), positive[:, count:-1].all(1), positive[:, -1])
    bounds = list(zip(angles, angles[1:]+[F(1)], strict=True))
    return tuple([ab for ab, ok in zip(bounds, lane, strict=True) if ok] for lane in flags)


def _intersection(left, right):
    i = j = 0
    result = []
    while i < len(left) and j < len(right):
        a, b = left[i]
        c, d = right[j]
        if max(a, c) < min(b, d):
            result.append((max(a, c), min(b, d)))
        i += b <= d
        j += d <= b
    return result


class Sweep:
    """Prepare a centered chart once per gap. No moving proposal is cached."""

    def __init__(self, center, siblings):
        self.origin, trigger = center
        if (not self.origin or self.origin[-1].radius != F(1, 2)
                or any(a.radius >= b.radius for a, b in zip(self.origin, self.origin[1:]))):
            raise ValueError('sequence center required')
        self.size = len(siblings)
        self.fixed = [self._place(b, n, i) for i, (b, n) in enumerate(siblings)]
        for i, s in enumerate(self.origin):
            vector = tuple(((-1, *key), v) for key, v in s.vector)
            self.fixed.append((s.turn, s.radius, vector, trigger, i > 0))

    def _place(self, frame, heat, i):
        # Same orthogonal path placement as normal_grid.normal_vectors.
        # Bind equal-radius satellites singly so heat never moves between ties.
        base, s = centered(self.origin, star((frame,)))
        local = s.vector[len(base.vector):]
        vector = base.vector + tuple(((i+2,) if len(k) == 1 else (i, *k[1:]), v)
                                     for k, v in local)
        return s.turn, s.radius, vector, heat, False

    def paths(self, candidate, neighbors, local_heat, window, whole, *, positions=None):
        """Return widths in turns for full, cold and unswept support."""
        for parts, _, heat, extra in (window, whole):
            if len(parts) != len(heat) or any(type(n) is not int or n < 0 for n in (*heat, extra)):
                raise ValueError('one nonnegative count per occurrence and span required')
        if any(not frame or frame[-1].radius != F(1, 2)
               or any(a.radius >= b.radius for a, b in zip(frame, frame[1:]))
               for frame in (candidate, *neighbors)):
            raise ValueError('ordered sequence frames required')
        start = whole[1] - window[1]
        end = start + len(window[0])
        if (start < 0 or not 0 <= window[1] < len(window[0])
                or whole[0][start:end] != window[0] or whole[2][start:end] != window[2]
                or window[0][window[1]] != candidate):
            raise ValueError('detached focus')
        # Use adjacent occurrences by default. Consumers that keep
        # intervening structure must bind their operands explicitly.
        parts, focus = window[:2]
        offsets = tuple(d for d in (-1, 1) if 0 <= focus+d < len(parts))
        if positions is None:
            positions = tuple(focus+d for d in offsets)
        if len(positions) != len(offsets) or any(
                type(i) is not int or not 0 <= i < len(parts) or (i-focus)*d <= 0
                for i, d in zip(positions, offsets)):
            raise ValueError('comparison positions must flank the focus')
        expected = tuple(parts[i] for i in positions)
        if not neighbors or neighbors != expected or len(local_heat) != 1+len(neighbors):
            raise ValueError('missing or detached comparison')
        return self._support(candidate, neighbors, local_heat, window, whole)

    def _support(self, candidate, neighbors, local_heat, window, whole):
        other = neighbors[0] if len(neighbors) == 1 else compare(*neighbors)
        tree = compare(candidate, other)
        charts = [_cells(_layers(tree, iter(local_heat)))]
        if len(neighbors) == 2:
            charts.append(_cells(_layers(other, iter(local_heat[1:]))))
        for parts, index, heat, extra in (window, whole):
            chart = sequence(parts)
            charts.append(_cells(_walk(chart, (*heat[:-1], heat[-1]+extra))))
        phase = chart[index].turn - candidate[-1].turn
        rays = [*self.fixed, self._place(chart, extra, self.size)]
        charts.append(_cells(rays, phase))
        widths = []
        for lane in zip(*charts, strict=True):
            cells = lane[0]
            for other_cells in lane[1:]:
                cells = _intersection(cells, other_cells)
            widths.append(sum((b-a for a, b in cells), F()))
        return tuple(widths)


def _space_cells(rows):
    p, starts, heat, events, initial = _profile(rows, F(), axial=True)
    # The directed SPACE spoke is coordinate zero in each native chart.
    # Integrate the transverse squared norm along the incoming segment
    # and, for a linked tip, its additional spoke from the origin.
    a, b = starts[:, 1:], p[:, 1:]
    bb = (b*b).sum(1)
    mass = ((a*a + a*b).sum(1) + bb*(1 + np.asarray(
        [int(row[-1]) for row in rows]))) / 3
    weights = np.column_stack((mass*np.asarray(heat), mass))
    angles, positive = _interference(events, initial, weights)
    bounds = list(zip(angles, angles[1:]+[F(1)], strict=True))
    return tuple([(lo, hi) for (lo, hi), ok in zip(bounds, lane, strict=True) if ok]
                  for lane in positive.T)


def _carry(cells, turn):
    moved = []
    for a, b in cells:
        left = (a + turn) % 1
        right = left + (b-a)
        moved.append((left, min(right, F(1))))
        if right > 1:
            moved.append((F(), right-1))
    return sorted(moved)


# === CONTRACTS ===
# id: space_wave_support
# given: native charts with SPACE at turn zero and attached occurrence heat
# then: transport signed wave support along joints and retain both control widths
# === END CONTRACTS ===
class SpaceSweep(Sweep):
    """SPACE-axis second moment and signed half-turn waves.

    Return common widths for transported heat, transported unit copies,
    and heated charts with independent zero phases (transport ablation).
    """

    def _support(self, candidate, neighbors, local_heat, window, whole):
        other = neighbors[0] if len(neighbors) == 1 else compare(*neighbors)
        charts = [(_layers(compare(candidate, other), iter(local_heat)), F())]
        if len(neighbors) == 2:
            charts.append((_layers(other, iter(local_heat[1:])), F()))
        for parts, index, heat, extra in (window, whole):
            chart = sequence(parts)
            offset = chart[index].turn - candidate[-1].turn
            charts.append((_walk(chart, (*heat[:-1], heat[-1]+extra)), offset))
        # The definition is a satellite. Its parent adds the center exit.
        tip = self._place(chart, extra, self.size)
        charts.append(([*self.fixed, tip], offset + tip[0] - chart[-1].turn))
        return self._widths(charts, window, whole)

    def _widths(self, charts, window, whole):
        support = [[(F(), F(1))] for _ in range(3)]
        for rows, offset in charts:
            full, cold = _space_cells(rows)
            for i, lane in enumerate((_carry(full, -offset), _carry(cold, -offset), full)):
                support[i] = _intersection(support[i], lane)
        return tuple(sum((b-a for a, b in lane), F()) for lane in support)


@lru_cache(maxsize=8192)
def _octaves(radius):
    if radius <= 0:
        raise ValueError('phase requires positive radius')
    return log2(radius.numerator) - log2(radius.denominator)


def _waves(rows, offset, depth):
    """Pull the local first harmonic back to the common candidate frame."""
    p, starts, heat, _, _ = _profile(rows, F(), axial=True)
    a, b = starts[:, 1:], p[:, 1:]
    mass = ((a*a + a*b).sum(1) + (b*b).sum(1) *
            np.array([1 + row[-1] for row in rows])) / 3
    turns = np.array([float(t) for t, *_ in rows]) - float(offset)
    scale = (np.array([_octaves(row[1]) for row in rows]) - depth) / 4
    hot = mass * heat
    phases = np.stack((turns+scale, turns-scale, turns, scale, turns+scale))
    weights = np.stack((hot, hot, hot, hot, mass))
    return (weights * np.exp(1j * tau * phases)).sum(1), weights.sum(1)


def _width(lane):
    # Intersection of positive cosine semicircles on the unit circle.
    angles = []
    for z, total in lane:
        if not isfinite(total) or not isfinite(abs(z)):
            raise ValueError('nonfinite harmonic field')
        if abs(z) <= 1e-12 * total:
            return 0.0
        angles.append(atan2(z.imag, z.real) / tau)
    angles.sort()
    gap = max(b-a for a, b in zip(angles, angles[1:] + [angles[0]+1]))
    return gap - 0.5 if gap > 0.5 + 1e-12 else 0.0


# === CONTRACTS ===
# id: spatial_harmonic_support
# given: attached SPACE charts with positive ordinal radii
# then: interfere before intersecting positive directional supports
# === END CONTRACTS ===
class HarmonicSweep(SpaceSweep):
    """Angular, signed quarter-turn per octave, and heat controls."""

    def _widths(self, charts, window, whole):
        # Candidate exit at 1/2 becomes the focus spoke in each sequence.
        # The whole exit at 1/2 in turn becomes a unit star satellite.
        w, h = (1 + index - len(parts) for parts, index, *_ in (window, whole))
        depths = [0] * (len(charts)-3) + [w, h, h+1]
        fields = [_waves(rows, offset, depth)
                  for (rows, offset), depth in zip(charts, depths, strict=True)]
        return tuple(_width(zip(z, total, strict=True))
                     for z, total in zip(*(np.stack(x).T for x in zip(*fields)), strict=True))


def _spin_coefficients(rows, origin, depth):
    """Transport each wave into the examined exit frame before summing."""
    p, starts, heat, _, _ = _profile(rows, F(), axial=True)
    a, b = starts[:, 1:], p[:, 1:]
    mass = ((a*a + a*b).sum(1) + (b*b).sum(1) *
            np.array([1 + row[-1] for row in rows])) / 3
    orders = []
    for _, radius, *_ in rows:
        if radius <= 0 or radius.numerator != 1 or radius.denominator.bit_count() != 1:
            raise ValueError('positive ordinal dyadic radius required')
        orders.append(1 - radius.denominator.bit_length() - depth)
    phases = np.array([float((t-origin) % 1) for t, *_ in rows])
    weights = np.stack((mass * heat, mass))
    if not np.isfinite(weights).all():
        raise ValueError('nonfinite spin weights')
    return np.array(orders), weights * np.exp(1j * tau * phases), weights.sum(1)


# === CONTRACTS ===
# id: perspective_spin
# given: attached SPACE charts and the examined sequence occurrence
# then: intersect simultaneous directional support in two moving frames
# === END CONTRACTS ===
class PerspectiveSweep(SpaceSweep):
    """Sample one relative turn in candidate and enclosing exit frames."""

    def _widths(self, charts, window, whole):
        focus = whole[0][whole[1]][-1]
        w, h = (1 + index - len(parts) for parts, index, *_ in (window, whole))
        depths = [0] * (len(charts)-3) + [w, h, h+1]
        fields = [_spin_coefficients(rows, offset + focus.turn, depth-1)
                  for (rows, offset), depth in zip(charts, depths, strict=True)]
        # In the whole chart the final spoke is the enclosing exit.
        order, rows = -h, charts[-2][0]
        turn = rows[-1][0] - rows[whole[1]][0]
        degree = max(max(abs(k).max(), abs(k-order).max()) for k, _, _ in fields)
        samples = max(256, 8 * (int(degree)+1))
        observer = np.exp(-1j*tau*(float(turn) + order*np.arange(samples)/samples))
        live = np.ones((3, samples), dtype=bool)
        for k, waves, totals in fields:
            bins = np.zeros((2, samples), complex)
            for lane in range(2):
                np.add.at(bins[lane], k % samples, waves[lane])
            hot, cold = np.fft.ifft(bins, axis=1, norm='forward')
            live[0] &= hot.real > 1e-12 * totals[0]
            live[1] &= (hot * observer).real > 1e-12 * totals[0]
            live[2] &= cold.real > 1e-12 * totals[1]
        return (float(live[0].mean()), float(live[1].mean()), float(live[0, 0]),
                float(live[2].mean()), float(live[0, ::2].mean()))


# === CONTRACTS ===
# id: nested_rotors
# given: native ordered interiors, attached heat and a centered star
# then: compose independent SPACE rotations before measuring support
# === END CONTRACTS ===
class NestedSweep(Sweep):
    """Simultaneous configurations, with no phase trajectory or winding law."""

    def __init__(self, center, siblings, counts, *, samples=128, seed=1729,
                 coupled=False):
        super().__init__(center, siblings)
        if samples < 2 or samples % 2:
            raise ValueError('positive even sample count required')
        if any(type(h) is not int or h < 0 for _, h in (center, *siblings)):
            raise ValueError('invalid center or satellite heat')
        self.counts = counts
        self.samples = samples
        self.seed = seed
        self.cache = {}
        self.root = self._rotor((0,))
        self.parent = self._rotor((4,))
        self.window, self.comparison, self.inner = (
            (1, 1, 1) if coupled else tuple(self._rotor((i,)) for i in (5, 6, 7)))
        self.anchor, self.base = self._frame(self.origin, (1,))
        self.base = self.base.copy()
        self.base[0] *= 1 + center[1]
        for i, (frame, heat) in enumerate(siblings):
            self.base += self._branch(frame, heat, i)

    def _rotor(self, path):
        # Slot keyed draws keep shared occurrences aligned across alternatives.
        rng = np.random.default_rng(np.random.SeedSequence(self.seed, spawn_key=path))
        return np.exp(1j*tau*np.r_[0., rng.random(self.samples)])

    @staticmethod
    def _moment_components(frame, spins, heat):
        """Rotate each transverse y into an extra orthogonal coordinate.

        Normal-grid prefix coordinates are common to consecutive points.
        Their dot product is the earlier squared norm. New normal axes
        are disjoint. Only the transverse plane needs an explicit rotation.
        """
        turns = np.array([complex(*_angles(s.turn)) for s in frame])
        radii = np.array([float(s.radius) for s in frame])
        rise = np.array([float(s.rise2) for s in frame])
        y = np.array([0. if s.turn % 1 == F(1, 2) else z.imag
                      for s, z in zip(frame, turns, strict=True)])
        tips = (radii*y)[:, None] * spins
        norm = rise + (radii*y)**2
        mass = np.broadcast_to(norm[:, None], spins.shape).copy()
        mass[1:] += (norm[:-1] + rise[:-1] + norm[1:])[:, None]
        mass[1:] += (tips[:-1].conj()*tips[1:]).real
        waves = mass * turns[:, None] * spins / 3
        weights = np.asarray(heat)
        if len(weights) != len(frame) or any(type(x) is not int or x < 0 for x in heat):
            raise ValueError('invalid occurrence heat')
        return radii, waves, weights, turns.real, y

    def _moment(self, frame, spins, heat, lower):
        radii, waves, weights, _, _ = self._moment_components(frame, spins, heat)
        fields = np.stack(((waves*(1+weights[:, None])).sum(0), waves.sum(0)))
        if lower:
            # Restore each child's local exit to its parent heading.
            for s, r, child in zip(frame, radii, lower, strict=True):
                if child is None:
                    continue
                fields += r*r*complex(*_angles(s.turn-s.interior[-1].turn))*child
        return fields

    def _frame(self, frame, path):
        key = path, frame
        if key not in self.cache:
            rotor = self._rotor(path)
            children = [self._frame(s.interior, (*path, i)) if s.interior
                        else (self._rotor((*path, i)), None) for i, s in enumerate(frame)]
            spins = np.stack([x[0] for x in children])
            values = [x[1] for x in children] if any(s.interior for s in frame) else []
            field = self._moment(frame, spins, self.counts(frame), values)
            self.cache[key] = rotor, rotor*field
        return self.cache[key]

    def _satellite(self, tip, rotor, field, exit_turn):
        t, r, vector, heat, _ = tip
        y = 0. if t % 1 == F(1, 2) else _angles(t)[1]
        mass = (float(r)**2*y*y + float(sum(v*v for _, v in vector))) / 3
        wave = mass * complex(*_angles(t)) * rotor
        return np.stack(((1+heat)*wave, wave)) + complex(*_angles(t-exit_turn))*field

    def _branch(self, frame, heat, i):
        rotor, field = self._frame(frame, (2, i))
        return self._satellite(self._place(frame, heat, i), self.anchor*rotor,
                               self.anchor*field, frame[-1].turn)

    def _support(self, candidate, neighbors, local_heat, window, whole):
        # Both charts refer to the same occurrence slots in the definition.
        parts, focus, _, extra = whole
        children = [self._frame(p, (3, i)) for i, p in enumerate(parts)]
        parent = self.parent
        joint = self.root*self.anchor*parent*complex(*_angles(self.origin[-1].turn))
        fields = []
        for level, (pieces, index, heat, span) in enumerate((window, whole)):
            chart = sequence(pieces)
            start = focus-index
            subset = children[start:start+len(pieces)]
            body = self._moment(chart, np.stack([x[0] for x in subset]),
                                (*heat[:-1], heat[-1]+span), [x[1] for x in subset])
            if level == 0:
                local_turn = chart[index].turn
                local = body
        offset = chart[focus].turn-local_turn
        fields.append(joint*self.window*complex(*_angles(offset))*local)
        fields.append(joint*body)
        tip = self._place(chart, extra, self.size)
        fields.append(self.root*(self.base + self._satellite(
            tip, self.anchor*parent, self.anchor*parent*body, chart[-1].turn)))
        # Outer endpoints include all intervening structure in the window.
        lo = focus-window[1]
        hi = lo+len(window[0])-1
        slots = [i for i in (lo, hi) if i != focus]
        if tuple(parts[i] for i in slots) != neighbors:
            raise ValueError('nested comparison requires window endpoints')
        if tuple(self.counts(x) for x in (candidate, *neighbors)) != local_heat:
            raise ValueError('detached local heat')
        adjacent = [children[i][1] for i in slots]
        align = joint*complex(*_angles(chart[focus].turn-candidate[-1].turn))
        align = align*self.window*self.comparison
        other = sum(adjacent)
        if len(adjacent) == 2:
            other = self.inner*other
            fields.append(align*other)
        fields.append(align*(children[focus][1]+other))
        observer = joint*children[focus][0]*complex(*_angles(chart[focus].turn))
        enclosing = joint*complex(*_angles(chart[-1].turn))
        data = np.stack(fields)
        if not np.isfinite(data).all():
            raise ValueError('nonfinite nested field')

        return self._measure(data, observer, enclosing)

    def _measure(self, data, observer, enclosing):
        def support(axis, lane):
            values = data[:, lane]
            return ((values*axis.conj()).real > 1e-12*np.abs(values)).all(0)

        hot = support(observer, 0)
        return (float(hot[1:].mean()), float(support(enclosing, 0)[1:].mean()),
                float(hot[0]), float(support(observer, 1)[1:].mean()),
                float(hot[1::2].mean()))


# === CONTRACTS ===
# id: coherent_nested_fields
# given: matched recursive occurrences, angles and observer-relative complex fields
# then: sum amplitudes across three carriers before testing directional support
# === END CONTRACTS ===
class ComplexSweep(NestedSweep):
    """Matched native SPACE fields, retaining both quadratures and log-scale lanes.

    The three scale lanes use the existing non-time harmonic candidate:
    zero phase, +1/4 turn per dyadic octave, and its reciprocal. The latter
    two interfere at equal gain in the signed-scale lane, not as votes.
    Two additional complex channels retain only locally incident and near
    ray contributions, using the native exit direction at each frame. They
    are geometric controls and do not gate the full signed field.
    No new winding speed or semantic weighting is imposed.
    """

    def __init__(self, center, siblings, counts, *, ray_tolerance, **kwargs):
        if not 0 <= ray_tolerance < F(1, 4):
            raise ValueError('invalid forward ray cone')
        self.ray_tolerance = ray_tolerance
        super().__init__(center, siblings, counts, **kwargs)

    @staticmethod
    def _log_phase(radius):
        if radius <= 0 or radius.numerator != 1 or radius.denominator.bit_count() != 1:
            raise ValueError('positive ordinal dyadic radius required')
        octave = 1-radius.denominator.bit_length()
        z = (1, 1j, -1, -1j)[octave % 4]
        return np.array([1., z, z.conjugate(), 1., 1.])[:, None]

    def _phased_occurrences(self, frame, spins, heat):
        from .ray_incidence import moving_incidence, rotated_polar_rays

        radii, waves, weights, x, y = self._moment_components(frame, spins, heat)
        directions = rotated_polar_rays(x[:, None], y[:, None], spins)
        phases = np.stack([self._log_phase(s.radius)[:, 0] for s in frame])
        phased = waves[:, None, :] * phases[:, :, None]
        # The local exit is the native examined ray of this recursive frame.
        # The incident and near wave channels are observations of that geometry,
        # not external scores or gates on the full signed field.
        exact, near = moving_incidence(directions, directions[-1], self.ray_tolerance)
        phased[:, 3] *= exact
        phased[:, 4] *= near
        return radii, phased, weights

    def occurrence_fields(self, frame, spins, heat, lower):
        """Retain each existing native contribution before its frame sum.

        Shape: (occurrence, hot/cold, octave lane, draw). Each entry contains
        its local wave and, when present, its corresponding transported child.
        This exposes the existing construction; it adds no phase or gain law.
        Summing entries agrees with _moment to floating summation precision.
        _moment keeps its historical sum-then-child-add order unchanged.
        """
        radii, phased, weights = self._phased_occurrences(frame, spins, heat)
        fields = np.stack((phased*(1+weights[:, None, None]), phased), axis=1)
        if lower and len(lower) != len(frame):
            raise ValueError('one lower field per occurrence required')
        for i, (s, r, child) in enumerate(zip(frame, radii, lower)):
            if child is None:
                continue
            fields[i] += (r*r*complex(*_angles(s.turn-s.interior[-1].turn))
                          *self._log_phase(s.radius)*child)
        return fields

    def _moment(self, frame, spins, heat, lower):
        radii, phased, weights = self._phased_occurrences(frame, spins, heat)
        fields = np.stack(((phased*(1+weights[:, None, None])).sum(0), phased.sum(0)))
        # Scale phase and radius propagate through the same attachment that
        # transports the child field, not through a post-hoc similarity score.
        for s, r, child in zip(frame, radii, lower):
            if child is None:
                continue
            fields += (r*r*complex(*_angles(s.turn-s.interior[-1].turn))
                       *self._log_phase(s.radius)*child)
        return fields

    def _satellite(self, tip, rotor, field, exit_turn):
        t, r, vector, heat, _ = tip
        y = 0. if t % 1 == F(1, 2) else _angles(t)[1]
        mass = (float(r)**2*y*y + float(sum(v*v for _, v in vector))) / 3
        wave = mass * complex(*_angles(t)) * rotor
        from .ray_incidence import moving_incidence, rotated_polar_rays

        own = np.stack(((1+heat)*wave, wave))[:, None, :] * self._log_phase(r)
        center_turn = self.origin[-1].turn
        cx, cy = _angles(center_turn)
        if center_turn % 1 == F(1, 2):
            cy = 0.
        exact, near = moving_incidence(rotated_polar_rays(_angles(t)[0], y, rotor),
            rotated_polar_rays(cx, cy, self.anchor), self.ray_tolerance)
        own[:, 3] *= exact
        own[:, 4] *= near
        return own + complex(*_angles(t-exit_turn))*field*self._log_phase(r)

    def _measure(self, data, observer, enclosing):
        return np.stack((data[:, 0]*observer.conj(), data[:, 0]*enclosing.conj(),
                         data[:, 1]*observer.conj()))

    @staticmethod
    def interfere(*fields):
        """Project only after the three fields have been added.

        The operand shape is (observer/temperature, chart, octave lane,
        draw). The signed scale lane sums the reciprocal phase pair before
        support; the zero-scale lane retains the recovered earlier candidate.
        """
        if len(fields) != 3 or any(f.shape != fields[0].shape for f in fields):
            raise ValueError('unmatched nested spin charts')
        a = np.stack(fields)
        if not np.isfinite(a).all():
            raise ValueError('nonfinite superposition')
        combined = a.sum(0)
        bound = np.abs(a).sum(0)
        coherent = (combined.real > 1e-12*bound).all(axis=1)
        signed = combined[:, :, 1:3].sum(axis=2)
        signed_bound = bound[:, :, 1:3].sum(axis=2)
        live = (signed.real > 1e-12*signed_bound).all(1)
        single = [(f[0, :, 0].real > 1e-12*np.abs(f[0, :, 0])).all(0)
                  for f in fields]
        joint = single[0] & single[1] & single[2]
        return (float(live[0,1:].mean()), float(live[1,1:].mean()),
                float(live[0,0]), float(live[2,1:].mean()),
                float(live[0,1::2].mean()),
                float(coherent[0,0,1:].mean()),
                float(coherent[0,1,1:].mean()), float(coherent[0,2,1:].mean()),
                float(coherent[0,3,1:].mean()), float(coherent[0,4,1:].mean()),
                *(float(x[1:].mean()) for x in (*single, joint)))
