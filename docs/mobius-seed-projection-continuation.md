# Seed center projection continuation — candidate v1

**Standing:** implemented projection candidate, selection effect `none`. UCNS
owns the geometric chart and its source relations. No exterior Möbius band,
braid lift, boundary contact, canonical Flower-of-Life construction, traversal
permission, or construction-state change is asserted.

## Source and relation

UCNS [`ee8addc0af36f02b64b42cb355734cb72a126ea5`](https://github.com/The-Interdependency/ucns/tree/ee8addc0af36f02b64b42cb355734cb72a126ea5)
constructs seven equal-radius band centers and twenty-one pairs, of which
twelve pairs are structural vesicas. [#218](https://github.com/The-Interdependency/ucns/pull/218)
and [#219](https://github.com/The-Interdependency/ucns/pull/219) leave later
Flower-of-Life construction unresolved. [#255](https://github.com/The-Interdependency/ucns/issues/255)
requests an outward geometric witness separately from that construction.

The provisional domain claim `ucns.seed.center_projection_site` identifies
one address in a versioned chart of the exact Seed projection. The chart's
origin is the projection of the CENTER band center, not Structural Null. Its
ordered basis consists of the source displacements CENTER to RING_0 and CENTER
to RING_1. At the source unit radius these are `(1,0)` and
`(1/2,sqrt(3)/2)` respectively. A site `(q,r)` for integer `q,r` has exact
coordinate `(q+r/2, r*sqrt(3)/2)` in the existing `Qsqrt3` representation.

The continuation candidate translates the six center-to-ring displacements
of the original structural ledger to other chart sites. It checks the native
seven center locations and all twelve structural relations against those
displacements before admitting a site. Interior edges retain the actual
source structural-vesica relation IDs. An exterior edge retains the oriented
center-to-ring source relation that witnesses its translation and the distinct
standing `translated-center-projection-candidate`. Inverses translate the
opposing source displacement. The first outward path in the RING_0 direction
is `(1,0) → (2,0) → (3,0)`; its inverse reverses both edges.

This is a lazy chart, not a declared finite world or list of constructed
bands. Coordinate coincidence is not occurrence identity: a historical petal
event can coincide with a new candidate chart site, but its original
nonvertex standing, incident bands, and lift occurrences are unchanged. The
known band center sites can likewise coincide with projection events without
becoming those events. No exterior frame, chirality, seam phase, or lift is
assigned, so the native 360°/720° and occurrence distinctions are not silently
replaced by this chart. The seven-slot construction ledger remains unchanged.

The historical Stack UCNS experiment falsifying the radius-two hex disk as
a 157/2881 recurrence predictor remains falsified in that scope. This
candidate concerns equal-radius translated center projections only; it is
neither a recursive gonol scale law nor a repair of that predictor.

## Usage and falsifiers

```python
from ucns.mobius_seed import BandSlot
from ucns.mobius_seed_projection import (
    site_for_slot, seed_projection_neighbors, replay_seed_projection_path,
    site_from_identity, seed_projection_edge,
)

start = site_for_slot(BandSlot.RING_0)
first = seed_projection_neighbors(start)[0]
second = seed_projection_neighbors(first)[0]
path = [site.identity for site in (start, first, second, first, start)]
edges = replay_seed_projection_path(path)
assert len(edges) == 4
assert first.seed_slot is None
assert site_from_identity(first.identity) == first
assert seed_projection_edge(start, second) is None
```

Persist the exact `seed-projection-site-v1:<q>:<r>` identities and pin this
producer revision in a consuming record. Do not persist a float projection
as identity. `site_from_identity` refuses malformed, noncanonical and foreign
identities; `seed_projection_edge` reports `None` for nonadjacent valid sites;
path replay refuses every missing edge. Source geometry, historical slots and
projection event identities remain independently available.

Run `python -m pytest tests/test_mobius_seed_projection.py`. The suite checks
the complete interior pair ledger including incidental negatives, two outward
edges with inverses, a lazy remote location, invalid identity and nonadjacent
rejection, replay in a fresh Python process, and the occurrence/construction
boundary. The repository's complete outcome and contract gates apply as well.

Consumers own discovery, movement rules, ownership, and rendering decisions.
They may bind this exact projection candidate explicitly without claiming a
transfer of geometric authority or stronger standing.

**hmmm:** source-admitted complete exterior bands, frame/lift and occurrence
schedule, contact certification, recursive Flower-of-Life expansion law and
scoped ratification are unresolved. This candidate does not close them.
