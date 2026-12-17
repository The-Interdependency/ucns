"""Exact local polar frames with independent affine normal axes (candidate).

The first ray and the fixed zero reference use the carrier plane. Further
occurrences use successive orthogonal coordinates. A normal's foot on the
unit circle is distinct from the ordered length of its radial spoke.
"""
# === MODULE_BUILD ===
# id: ucns_normal_grid
#   module_name: normal_grid
#   module_kind: engine
#   summary: Construct and invert polar sequences and centered stars
#   owner: UCNS
#   public_surface: sequence, star, read, axes, lifted_axes, normal_vectors, centered, separate
#   internal_surface: _advance, _anchor, _bearing, _exact
#   auth_boundary: none
#   storage_boundary: none
#   network_boundary: none
#   user_data_boundary: none
#   admin_only: false
#   tests: none
#   rollout: normal-grid constructors
#   rollback: restore previous geometry revision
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
    vector: tuple

    @property
    def rise2(self):
        """Legacy measurement. Never used to admit a child."""
        return sum((v*v for _, v in self.vector), F())


def _exact(vector):
    return type(vector) is tuple and all(
        type(pair) is tuple and len(pair) == 2 and type(pair[0]) is tuple
        and pair[0] and all(type(i) is int for i in pair[0])
        and type(pair[1]) is F for pair in vector)


def _advance(before, foot, radius, index, child, simultaneous=False):
    """Direct sum in occurrence-local bases, including zero components.

    Each star branch has its own local chart. normal_vectors places
    these charts on mutually perpendicular axes in the common grid.
    """
    own = (((index + 1 + int(simultaneous),), radius * foot),) if index or simultaneous else ()
    return before + own + tuple(((index, *path), radius * v) for path, v in child)


def _anchor(vector):
    return tuple(((-1, *path), v) for path, v in vector)


def _bearing(part):
    if type(part) is F and 0 <= part < 1:
        return part, (), ()
    if type(part) is tuple and part:
        read(part)
        part = tuple(sorted(part, key=lambda s: s.radius))
        if part[0].radius == 1:
            raise ValueError("a star has no distinguished exit")
        return part[-1].turn, part, part[-1].vector
    raise ValueError("expected a unit turn or a closed sequence")


def sequence(parts):
    """Successive local turns, exact ordinal halving and retained interiors."""
    parts = tuple(parts)
    if not parts:
        raise ValueError("empty sequence")
    out = []
    heading, offset = F(), ()
    for i, part in enumerate(parts):
        turn, child, terminal = _bearing(part)
        heading = (heading + turn) % 1
        radius = F(1, 1 << (len(parts) - i))
        offset = _advance(offset, turn, radius, i, terminal)
        out.append(Spoke(heading, radius, child, offset))
    return tuple(out)


def star(parts):
    """Common origin, unit spokes, multiplicity preserved even at coincidence."""
    out = [Spoke(t, F(1), child, _advance((), t, F(1), 0, terminal, True))
           for t, child, terminal in map(_bearing, parts)]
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
                or not _exact(s.vector)):
            raise ValueError("invalid spoke")
    equal = all(s.radius == 1 for s in frame)
    ordered = sorted(frame, key=lambda s: s.radius)
    previous, offset = F(), ()
    parts = []
    for i, s in enumerate(ordered):
        if not equal and s.radius != F(1, 1 << (len(frame) - i)):
            raise ValueError("invalid radial progression")
        turn = s.turn if equal else (s.turn - previous) % 1
        previous = s.turn
        terminal = ()
        if s.interior:
            kind, children = read(s.interior)
            if kind != "sequence" or max(s.interior, key=lambda x: x.radius).turn != turn:
                raise ValueError("interior exit differs from attachment")
            terminal = max(s.interior, key=lambda x: x.radius).vector
            parts.append(children)
        else:
            parts.append(turn)
        offset = _advance(() if equal else offset, turn, s.radius, 0 if equal else i, terminal, equal)
        if offset != s.vector:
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
    turn, interior, terminal = _bearing(center)
    if not interior or read(satellites)[0] != 'star':
        raise ValueError("sequence center and unit star required")
    return (Spoke(turn, F(), interior, _anchor(terminal)), *sorted(
        Spoke((s.turn + turn) % 1, s.radius, s.interior, _anchor(terminal) + s.vector) for s in satellites))


def separate(frame):
    """Recover the origin and local star by radii and relative rotation."""
    if type(frame) is not tuple or not frame:
        raise ValueError("invalid centered frame")
    for s in frame:
        if (type(s) is not Spoke or type(s.turn) is not F or not 0 <= s.turn < 1
                or type(s.radius) is not F or type(s.interior) is not tuple
                or not _exact(s.vector)):
            raise ValueError("invalid spoke")
    centers = [s for s in frame if not s.radius]
    if len(centers) != 1:
        raise ValueError("exactly one center required")
    origin = centers[0]
    turn, interior, terminal = _bearing(origin.interior)
    if origin.turn != turn or origin.vector != _anchor(terminal):
        raise ValueError("center orientation differs")
    n = len(origin.vector)
    if any(s.vector[:n] != origin.vector for s in frame):
        raise ValueError("satellite origin differs")
    satellites = tuple(sorted(Spoke((s.turn - turn) % 1, s.radius, s.interior, s.vector[n:])
                              for s in frame if s.radius))
    if read(satellites)[0] != 'star':
        raise ValueError("unit spokes required")
    return interior, satellites


def normal_vectors(frame):
    """Resolve exact joints, embedding each independent branch in a shared basis."""
    ordered = sorted(frame, key=lambda s: s.radius)
    if any(not s.radius for s in ordered):
        separate(frame)
        base = dict(ordered[0].vector)
        yield base.copy()
        branches = ordered[1:]
    elif read(frame)[0] == "sequence":
        for spoke in ordered:
            yield dict(spoke.vector)
        return
    else:
        base = {}
        branches = ordered
    for i, spoke in enumerate(branches):
        yield base | {(i+2,) if len(path) == 1 else (i, *path[1:]): v
                      for path, v in spoke.vector[len(base):]}
