"""Exact local polar frames with independent affine normal axes (candidate).

The first ray and the fixed zero reference use the carrier plane. Further
occurrences use successive orthogonal coordinates. A normal's foot on the
unit circle is distinct from the ordered length of its radial spoke.
"""
# === MODULE_BUILD ===
# id: ucns_normal_grid
# module_name: normal_grid
# module_kind: geometry
# public_surface: sequence, star, read, axes, lifted_axes, normal_vectors, centered, separate
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: normal_grid_inverse
# given: exact turns or complete local frames
# then: radial lengths distinguish order from simultaneous equal-radius incidence
# === END CONTRACTS ===
from fractions import Fraction as F
from typing import NamedTuple
from functools import lru_cache
from .origin_lines import line


class Spoke(NamedTuple):
    turn: F
    radius: F
    interior: tuple
    rise2: F


@lru_cache(4096)
def _mark2(turn):
    # In the local unit line Gram matrix, |v|² - |foot|² = |turn*u|².
    return line(turn)[2][0][0] - 1


def _advance(before, foot, radius, normal, child):
    """Pythagoras in orthogonal local and descendant normal spaces."""
    own = _mark2(foot) if normal else F()
    return before + radius * radius * (own + child)


def _bearing(part):
    if type(part) is F and 0 <= part < 1:
        return part, (), F()
    if type(part) is tuple and part:
        read(part)
        part = tuple(sorted(part, key=lambda s: s.radius))
        if part[0].radius == 1:
            raise ValueError("a star has no distinguished exit")
        return part[-1].turn, part, part[-1].rise2
    raise ValueError("expected a unit turn or a closed sequence")


def sequence(parts):
    """Successive local turns, exact ordinal halving and retained interiors."""
    parts = tuple(parts)
    if not parts:
        raise ValueError("empty sequence")
    out = []
    heading = rise = F()
    for i, part in enumerate(parts):
        turn, child, depth = _bearing(part)
        heading = (heading + turn) % 1
        radius = F(1, 1 << (len(parts) - i))
        rise = _advance(rise, turn, radius, i > 0, depth)
        out.append(Spoke(heading, radius, child, rise))
    return tuple(out)


def star(parts):
    """Common origin, unit spokes, multiplicity preserved even at coincidence."""
    out = [Spoke(t, F(1), child, _advance(F(), t, F(1), True, depth))
           for t, child, depth in map(_bearing, parts)]
    if not out:
        raise ValueError("empty star")
    return tuple(sorted(out))


def read(frame):
    """Invert exact spokes in any storage order. No source names or order keys."""
    if type(frame) is not tuple or not frame:
        raise ValueError("nonempty frame required")
    for s in frame:
        if (type(s) is not Spoke or type(s.turn) is not F or not 0 <= s.turn < 1
                or type(s.radius) is not F or type(s.interior) is not tuple
                or type(s.rise2) is not F or s.rise2 < 0):
            raise ValueError("invalid spoke")
    equal = all(s.radius == 1 for s in frame)
    ordered = sorted(frame, key=lambda s: s.radius)
    previous = rise = F()
    parts = []
    for i, s in enumerate(ordered):
        if not equal and s.radius != F(1, 1 << (len(frame) - i)):
            raise ValueError("invalid radial progression")
        turn = s.turn if equal else (s.turn - previous) % 1
        previous = s.turn
        depth = F()
        if s.interior:
            kind, children = read(s.interior)
            if kind != "sequence" or max(s.interior, key=lambda x: x.radius).turn != turn:
                raise ValueError("interior exit differs from attachment")
            depth = max(s.interior, key=lambda x: x.radius).rise2
            parts.append(children)
        else:
            parts.append(turn)
        rise = _advance(F() if equal else rise, turn, s.radius, equal or i > 0, depth)
        if rise != s.rise2:
            raise ValueError("incompatible perpendicular placement")
    return ("star" if equal else "sequence"), tuple(parts)


def axes(frame):
    """Yield unit-circle foot turn, radial length, and sparse normal vector.

    Coordinate indices 0,1 span the shared plane. A sequence starts there.
    A star has no first member, so every spoke receives an independent normal.
    Dot products of distinct normal vectors vanish by disjoint support.
    """
    kind, _ = read(frame)
    star_frame = kind == "star"
    for i, s in enumerate(sorted(frame, key=lambda x: x.radius)):
        local = s.turn if star_frame else (s.turn - (previous if i else 0)) % 1
        previous = s.turn
        yield local, s.radius, ({i + 1 + int(star_frame): F(1)} if i or star_frame else {})


def lifted_axes(frame):
    """Local feet, radii, normal directions and squared height at each joint."""
    for (foot, r, axis), spoke in zip(axes(frame), sorted(frame, key=lambda x: x.radius)):
        yield foot, r, axis, spoke.rise2


def centered(center, satellites):
    """Orient a unit star in the exit frame of an intact sequence.

    The zero-radius spoke is the embedded origin. Its interior is the
    complete local sequence, not a position in the surrounding star.
    """
    turn, interior, rise = _bearing(center)
    if not interior or read(satellites)[0] != 'star':
        raise ValueError("sequence center and unit star required")
    return (Spoke(turn, F(), interior, rise), *sorted(
        Spoke((s.turn + turn) % 1, s.radius, s.interior, rise + s.rise2) for s in satellites))


def separate(frame):
    """Recover the origin and local star by radii and relative rotation."""
    if type(frame) is not tuple or not frame:
        raise ValueError("invalid centered frame")
    for s in frame:
        if (type(s) is not Spoke or type(s.turn) is not F or not 0 <= s.turn < 1
                or type(s.radius) is not F or type(s.interior) is not tuple
                or type(s.rise2) is not F or s.rise2 < 0):
            raise ValueError("invalid spoke")
    centers = [s for s in frame if not s.radius]
    if len(centers) != 1:
        raise ValueError("exactly one center required")
    origin = centers[0]
    turn, interior, rise = _bearing(origin.interior)
    if origin.turn != turn or origin.rise2 != rise:
        raise ValueError("center orientation differs")
    satellites = tuple(sorted(Spoke((s.turn - turn) % 1, s.radius, s.interior, s.rise2 - rise)
                              for s in frame if s.radius))
    if read(satellites)[0] != 'star':
        raise ValueError("unit spokes required")
    return interior, satellites


def normal_vectors(frame):
    """Resolve the joint coordinates in the orthogonal sum of local grids.

    Keys are local coordinate paths. No assigned global basis is needed.
    Successive joints inherit the preceding normal origin. Star spokes
    start independently at their common origin.
    """
    offset = {}
    for i, ((foot, r, direction, height), spoke) in enumerate(zip(
            lifted_axes(frame), sorted(frame, key=lambda x: x.radius))):
        if r == 1:
            offset = {}
        for axis, value in direction.items():
            offset[(axis,)] = r * foot * value
        if spoke.interior:
            for terminal in normal_vectors(spoke.interior):
                pass
            for path, value in terminal.items():
                offset[(i, *path)] = r * value
        if sum((v*v for v in offset.values()), F()) != height:
            raise ValueError("normal vector differs from joint")
        yield offset.copy()
