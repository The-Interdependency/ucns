# === MODULE_BUILD ===
# id: ucns_ordinal_placement
#   module_name: ordinal_placement
#   module_kind: geometry
#   summary: exact ordinal radius-halving placement of ordered Unicode scalar (or explicit-turn) occurrences, split out of attachment_stack
#   owner: Erin Spencer
#   public_surface: HEADING_RULES, PlacedRay, OrdinalPlacement, ordinal_radius, place_turns, place_scalars
#   internal_surface: exact Fraction validation
#   auth_boundary: none
#   storage_boundary: immutable in-memory values
#   network_boundary: none
#   user_data_boundary: caller-supplied glyphs stay in memory
#   admin_only: false
#   tests: checks/check_ordinal_placement.py
#   rollout: rebuild approved by Erin Spencer 2026-12-08 ("do both": split the correct ordinal placement out of attachment_stack)
#   rollback: remove this module; archive/src/ucns/attachment_stack.py keeps the historical code
#   requires: unicode_scalar_bearing
#   unresolved: which heading rule (composed or carrier) is canon for text; both are offered and must be named
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: ordinal_placement_radius_halving
#   given: n ordered occurrences in one closed frame of radius R
#   then: occurrence i (zero-based) has parent-frame radius R/2**(n-i) and disk depth n-i
# id: ordinal_placement_append_halves_earlier
#   given: one more occurrence appended to a frame
#   then: every earlier radius halves, every earlier depth grows by one, and the newest radius is R/2
# id: ordinal_placement_endpoint_nonzero
#   given: any finite placement
#   then: the newest radius R/2 strictly exceeds the sum R/2 - R/2**n of all earlier radii, so the placed endpoint is nonzero whatever the headings
# id: ordinal_placement_named_heading_rule
#   given: a heading rule
#   then: 'carrier' keeps each occurrence's own exact turn; 'composed' adds it to the preceding heading; no rule is chosen implicitly
# === END CONTRACTS ===
"""Exact ordinal radius-halving placement.

Spec: CANON.md (Erin Spencer's 2026-11-24 clarification): "UCHC uses ordinal
radius-halving for affixiation. Unaffixiated scalar bearings share the initial
radius. In a closed stack of length n, occurrence i (zero-based) has
parent-frame radius R / 2**(n-i)." Bearings come from ``scalar_bearing``.

Usage::

    p = place_scalars("abcd", heading="carrier")
    [ray.radius for ray in p.rays]   # [1/16, 1/8, 1/4, 1/2]

Radius here is ordinal placement radius only. It is not breadth, not
encoding width, and not the additive resultant (see attachment_stack).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from .scalar_bearing import unicode_scalar_turn

HEADING_RULES = ("carrier", "composed")


def _exact(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError(f"{name} must be an exact int or Fraction")
    return Fraction(value)


def ordinal_radius(radius, n, i):
    """Parent-frame radius R/2**(n-i) of occurrence i among n."""
    radius = _exact(radius, "radius")
    if radius <= 0:
        raise ValueError("radius must be positive")
    for value, name in ((n, "n"), (i, "i")):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
    if n < 1 or not 0 <= i < n:
        raise ValueError("occurrence must satisfy 0 <= i < n")
    return radius / (1 << (n - i))


@dataclass(frozen=True)
class PlacedRay:
    ordinal: int
    depth: int
    radius: Fraction
    turn: Fraction      # the occurrence's own exact bearing
    heading: Fraction   # the placed ray's exact heading under the named rule


@dataclass(frozen=True)
class OrdinalPlacement:
    radius: Fraction
    heading_rule: str
    rays: tuple

    def endpoint_dominance(self):
        """Exact proof data: (newest radius, sum of earlier radii)."""
        last = self.rays[-1].radius
        return last, sum((r.radius for r in self.rays[:-1]), Fraction(0))

    def endpoint_nonzero(self):
        last, earlier = self.endpoint_dominance()
        return last > earlier

    def append_turn(self, turn):
        return place_turns(tuple(r.turn for r in self.rays) + (turn,),
                           radius=self.radius, heading=self.heading_rule)


def place_turns(turns, *, radius=Fraction(1), heading):
    """Place ordered exact turns; ``heading`` must be named explicitly."""
    if heading not in HEADING_RULES:
        raise ValueError("HEADING_RULE_REQUIRED: 'carrier' or 'composed'")
    turns = tuple(_exact(t, "turn") % 1 for t in turns)
    if not turns:
        raise ValueError("at least one occurrence is required")
    n = len(turns)
    rays, accumulated = [], Fraction(0)
    for i, turn in enumerate(turns):
        accumulated = (accumulated + turn) % 1
        rays.append(PlacedRay(ordinal=i, depth=n - i,
                              radius=ordinal_radius(radius, n, i), turn=turn,
                              heading=accumulated if heading == "composed" else turn))
    return OrdinalPlacement(_exact(radius, "radius"), heading, tuple(rays))


def place_scalars(text, *, radius=Fraction(1), heading):
    """Place the Unicode scalars of ``text`` at their SPACE-relative bearings."""
    if not isinstance(text, str) or not text:
        raise ValueError("nonempty text required")
    return place_turns(tuple(unicode_scalar_turn(c) for c in text),
                       radius=radius, heading=heading)


__all__ = ["HEADING_RULES", "PlacedRay", "OrdinalPlacement", "ordinal_radius",
           "place_turns", "place_scalars"]
