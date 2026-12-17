"""Exact local polar frames with independent affine normal axes (candidate).

The first ray and the fixed zero reference use the carrier plane. Further
occurrences use successive orthogonal coordinates. A normal's foot on the
unit circle is distinct from the ordered length of its radial spoke.
"""
# === MODULE_BUILD ===
# id: ucns_normal_grid
# module_name: normal_grid
# module_kind: geometry
# public_surface: sequence, star, read, axes, centered, separate
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: normal_grid_inverse
# given: exact turns or complete local frames
# then: radial lengths distinguish order from simultaneous equal-radius incidence
# === END CONTRACTS ===
from fractions import Fraction as F
from typing import NamedTuple


class Spoke(NamedTuple):
    turn: F
    radius: F
    interior: tuple


def _bearing(part):
    if type(part) is F and 0 <= part < 1:
        return part, ()
    if type(part) is tuple and part:
        read(part)
        part = tuple(sorted(part, key=lambda s: s.radius))
        if part[0].radius == 1:
            raise ValueError("a star has no distinguished exit")
        return part[-1].turn, part
    raise ValueError("expected a unit turn or a closed sequence")


def sequence(parts):
    """Successive local turns, exact ordinal halving and retained interiors."""
    parts = tuple(parts)
    if not parts:
        raise ValueError("empty sequence")
    out = []
    heading = F()
    for i, part in enumerate(parts):
        turn, child = _bearing(part)
        heading = (heading + turn) % 1
        out.append(Spoke(heading, F(1, 1 << (len(parts) - i)), child))
    return tuple(out)


def star(parts):
    """Common origin, unit spokes, multiplicity preserved even at coincidence."""
    out = [Spoke(t, F(1), child) for t, child in map(_bearing, parts)]
    if not out:
        raise ValueError("empty star")
    return tuple(sorted(out))


def read(frame):
    """Invert exact spokes in any storage order. No source names or order keys."""
    if type(frame) is not tuple or not frame:
        raise ValueError("nonempty frame required")
    for s in frame:
        if (type(s) is not Spoke or type(s.turn) is not F or not 0 <= s.turn < 1
                or type(s.radius) is not F or type(s.interior) is not tuple):
            raise ValueError("invalid spoke")
    equal = all(s.radius == 1 for s in frame)
    ordered = sorted(frame, key=lambda s: s.radius)
    previous = F()
    parts = []
    for i, s in enumerate(ordered):
        if not equal and s.radius != F(1, 1 << (len(frame) - i)):
            raise ValueError("invalid radial progression")
        turn = s.turn if equal else (s.turn - previous) % 1
        previous = s.turn
        if s.interior:
            kind, children = read(s.interior)
            if kind != "sequence" or max(s.interior, key=lambda x: x.radius).turn != turn:
                raise ValueError("interior exit differs from attachment")
            parts.append(children)
        else:
            parts.append(turn)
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


def centered(center, satellites):
    """Orient a unit star in the exit frame of an intact sequence.

    The zero-radius spoke is the embedded origin. Its interior is the
    complete local sequence, not a position in the surrounding star.
    """
    turn, interior = _bearing(center)
    if not interior or read(satellites)[0] != 'star':
        raise ValueError("sequence center and unit star required")
    return (Spoke(turn, F(), interior), *sorted(
        Spoke((s.turn + turn) % 1, s.radius, s.interior) for s in satellites))


def separate(frame):
    """Recover the origin and local star by radii and relative rotation."""
    if type(frame) is not tuple or not frame:
        raise ValueError("invalid centered frame")
    for s in frame:
        if (type(s) is not Spoke or type(s.turn) is not F or not 0 <= s.turn < 1
                or type(s.radius) is not F or type(s.interior) is not tuple):
            raise ValueError("invalid spoke")
    centers = [s for s in frame if not s.radius]
    if len(centers) != 1:
        raise ValueError("exactly one center required")
    origin = centers[0]
    turn, interior = _bearing(origin.interior)
    if origin.turn != turn:
        raise ValueError("center orientation differs")
    satellites = tuple(sorted(Spoke((s.turn - turn) % 1, s.radius, s.interior)
                              for s in frame if s.radius))
    if read(satellites)[0] != 'star':
        raise ValueError("unit spokes required")
    return interior, satellites
