"""Transport a pointed constituent-to-whole gonol into another local chart."""
# === MODULE_BUILD ===
# id: inter_scale
#   module_name: inter_scale
#   module_kind: engine
#   summary: Carry a joint through adjacent local charts under the point-landing control
#   owner: UCNS
#   public_surface: placements, transport, attention, centered_focus
#   internal_surface: _ordered, _placements, _chart, _lift, _descend
#   auth_boundary: none
#   storage_boundary: none
#   network_boundary: none
#   user_data_boundary: none
#   admin_only: false
#   tests: none
#   rollout: explicit placement diagnostics
#   rollback: restore previous geometry revision
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: inter_scale_closure
# given: nested native frames, with zero or more focused occurrence indices
# then: carry each lower joint into its parent's chart and retain exact landings
# === END CONTRACTS ===
from dataclasses import dataclass
from fractions import Fraction as F

from .attention import Gonol
from .normal_grid import _advance, Spoke, read, separate, sequence, star, centered


@dataclass(frozen=True, slots=True)
class Placement:
    comparison: Gonol
    index: int


@dataclass(frozen=True, slots=True)
class Landing:
    comparison: Gonol
    carried: Spoke
    actual: Spoke
    rigid: Spoke

    @property
    def closed(self):
        return self.carried == self.actual


def _ordered(frame):
    return tuple(sorted(frame, key=lambda s: (s.radius, s)))


def _placements(frame, focus):
    whole = _ordered(frame)
    indices = range(len(whole)) if focus is None else (focus,)
    for i in indices:
        if not 0 <= i < len(whole):
            raise IndexError(i)
        s = whole[i]
        if not s.radius:
            if focus is not None:
                raise ValueError('the origin is not a satellite')
            continue
        if s.interior:
            child = _ordered(s.interior)
        else:
            before = whole[0].turn if not whole[0].radius else F()
            if s.radius != 1 and i:
                before = whole[i-1].turn
            child = sequence([(s.turn-before) % 1])
        yield Placement(Gonol((child, whole)), i)


def placements(frame, focus=None):
    """Focus is in radius order, with ties in canonical spoke order."""
    if any(not s.radius for s in frame):
        separate(frame)
    else:
        read(frame)
    yield from _placements(frame, focus)


def _chart(leg, index):
    (_, child), (_, whole) = leg.spokes
    joint = whole[index]
    if joint.interior and child != joint.interior and child != _ordered(joint.interior):
        raise ValueError("detached interior")
    if not whole[0].radius:
        origin = whole[0]
        turn, offset = origin.turn, origin.vector
    else:
        turn = F() if whole[-1].radius == 1 else whole[-1].turn
        offset = ()
    # Remove only the centered origin, never the child normal coordinates.
    tip = Spoke(joint.turn, joint.radius, (), joint.vector[len(offset):])
    return tip, turn, whole[-1].radius


def _lift(point, source, target, index):
    """Transport parent axes, then embed the complete source on its new branch.

    The old child axes travel inside the source whole's terminal vector.
    Copying them again at the new parent level would duplicate that interior.
    Never take normal values from the receiving joint.
    """
    whole = target.branches[1]
    simultaneous = whole[index].radius == 1
    last = 0 if simultaneous else index
    axes = [(k,v) for k,v in point.vector if len(k) == 1]
    vector = []
    for i in range(last+1):
        if i or simultaneous:
            j = i - 1 + int(simultaneous)
            if j < len(axes):
                vector.append(axes[j])
        interior = source.branches[1] if i == last else whole[i].interior
        if interior:
            radius = point.radius / (1 << (last-i))
            terminal = max(interior, key=lambda p:p.radius).vector
            # Only the embedded directions. Parent directions came from
            # the source, including their exact zero components.
            vector.extend((k,v) for k,v in _advance((), F(), radius, i, terminal, simultaneous)
                          if len(k) > 1)
    vector.extend(axes[last+int(simultaneous):])
    return point._replace(vector=tuple(vector))


def transport(lower, upper):
    """Apply the lower placement to the upper origin, orientation and scale.

    Keep the two complete source gonols. Only the transported point is
    compared with the receiving point; their interiors are different scales.
    """
    pair = Gonol((lower.comparison, upper.comparison))
    (_, source), (_, target) = pair.spokes
    if source.branches[1] != target.branches[0]:
        raise ValueError("the lower whole must be the upper constituent")
    a, t, r = _chart(source, lower.index)
    b, h, s = _chart(target, upper.index)
    scale = s/r
    carried = Spoke((a.turn-t+h) % 1, a.radius*scale, (),
                    tuple((path, value*scale) for path,value in a.vector))
    return Landing(pair, _lift(carried, source, target, upper.index), b, carried)


def _descend(upper, focus, depth):
    child, whole = upper.comparison.branches
    if not whole[upper.index].interior:
        if focus:
            raise IndexError('focus extends below a primitive')
        return
    for lower in _placements(child, focus[0] if focus else None):
        yield depth, transport(lower, upper)
        yield from _descend(lower, focus[1:], depth+1)


def attention(frame, focus=()):
    """Compare every adjacent pair along the focused path and its descendants."""
    for top in placements(frame, focus[0] if focus else None):
        yield from _descend(top, focus[1:], 0)


def centered_focus(center, siblings):
    """Hold intact satellite geometry fixed while constructing one fresh branch.

    Centering operates independently on each spoke. Retain the actual new
    spoke even when its position coincides with a sibling.
    """
    siblings = tuple(siblings)
    fixed = centered(center, star(siblings))[1:] if siblings else ()

    def place(branch, focus=()):
        origin, fresh = centered(center, star([branch]))
        whole = (origin, fresh, *fixed)
        upper = Placement(Gonol((fresh.interior, whole)), 1)
        yield from _descend(upper, focus, 0)

    return place
