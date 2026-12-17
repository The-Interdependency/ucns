"""Transient comparison stars over exact local normal-grid charts."""
# === MODULE_BUILD ===
# id: recursive_attention
#   module_name: attention
#   module_kind: engine
#   summary: Build and measure nested comparison gonols
#   owner: UCNS
#   public_surface: compare, measure
#   internal_surface: _check, _chart, _canonical, _pair, _measure
#   auth_boundary: none
#   storage_boundary: none
#   network_boundary: none
#   user_data_boundary: none
#   admin_only: false
#   tests: none
#   rollout: recursive shape comparisons
#   rollback: restore previous geometry revision
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: comparison_incidence
# given: two normal-grid frames or nested comparison gonols
# then: preserve both unit branches and measure aligned local joints without flattening
# === END CONTRACTS ===
from dataclasses import dataclass
from fractions import Fraction as F

from .normal_grid import read, separate


@dataclass(frozen=True, slots=True)
class Gonol:
    """Two unit branches in perpendicular charts. No distinguished exit."""
    branches: tuple
    @property
    def spokes(self):
        return tuple(((axis, F(1)), child) for axis, child in enumerate(self.branches))


@dataclass(frozen=True, slots=True)
class Shape:
    # Joint coordinates in the shared local chart. The normal axis support
    # matters even when a component is zero.
    arities: tuple
    joints: tuple
    branches: tuple
    contact: frozenset
    common: frozenset
    differences: frozenset


def _check(frame):
    if isinstance(frame, Gonol):
        if len(frame.branches) != 2:
            raise ValueError('two branches required')
        for branch in frame.branches:
            _check(branch)
    elif not isinstance(frame, tuple) or not frame:
        raise ValueError("nonempty tuple required")
    elif any(s.radius == 0 for s in frame):
        separate(frame)
    else:
        read(frame)


def compare(a, b):
    """Embed intact operands at equal radius. Comparisons can themselves nest."""
    _check(a)
    _check(b)
    return Gonol((a, b))


def _chart(frame):
    # Resolve by physical radius, retaining all equal-radius incidences.
    chart = {}
    for spoke in frame:
        chart.setdefault(spoke.radius, []).append(spoke)
    return chart


def _canonical(frame):
    return tuple(sorted(s._replace(interior=_canonical(s.interior)) for s in frame))


def _pair(a, b):
    left, right = _chart(a), _chart(b)
    joints, contacts, differences = [], set(), set()
    for radius in sorted(left.keys() & right.keys()):
        for x in left[radius]:
            for y in right[radius]:
                u, v = dict(x.vector), dict(y.vector)
                delta = tuple((k, u.get(k, 0) - v.get(k, 0))
                              for k in sorted(u.keys() | v.keys()))
                turn = (x.turn - y.turn) % 1
                child = _pair(x.interior, y.interior) if x.interior and y.interior else None
                joints.append((radius, turn, delta, u.keys() == v.keys(), child))
                if u.keys() == v.keys():
                    differences.add(((radius,), turn, delta))
                if not turn and u == v and _canonical(x.interior) == _canonical(y.interior):
                    contacts.add((radius,))
                if child:
                    differences.update(((radius, *p), t, d) for p, t, d in child.differences)
                    contacts.update((radius, *p) for p in child.contact)
    hits = frozenset(contacts)
    return Shape((len(a), len(b)), tuple(joints), (), hits, hits, frozenset(differences))


def _measure(star):
    (_, a), (_, b) = star.spokes
    if not isinstance(a, Gonol) and not isinstance(b, Gonol):
        return _pair(a, b)
    # A plain chart facing a nested star meets each of its branches.
    if isinstance(a, Gonol) and isinstance(b, Gonol):
        branches = (_measure(a), _measure(b))
    elif isinstance(a, Gonol):
        branches = tuple(_measure(Gonol((x, b))) for x in a.branches)
    else:
        branches = tuple(_measure(Gonol((a, y))) for y in b.branches)
    x, y = branches
    return Shape((2, 2), (), branches, x.contact | y.contact, x.common & y.common,
                 x.differences & y.differences)


def measure(star):
    """Read angular and vector differences and coincident radial paths afresh."""
    if not isinstance(star, Gonol):
        raise TypeError('expected comparison gonol')
    _check(star)
    return _measure(star)
