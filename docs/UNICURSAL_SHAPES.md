# Unicursal arity shapes — candidate

A regular unicursal shape is an exact closed, constant-stride traversal of an
explicit UCNS carrier. It is the finite shape family associated with the
intrinsic equidistant field, not a replacement for the existing sequential
ordinal affixiation rule. This candidate describes geometry only; it selects
no domain meaning or universal coupling policy.

## Construction

For arity `n >= 2`, start index `a` in `0..n-1`, and canonical stride
`1 <= s < n`, require `gcd(n, s) == 1`. Define

```
v_k = (a + k*s) mod n,  k = 0,...,n
v_n = a
```

Every carrier index is visited exactly once before closure. The edges are
`(v_k, v_(k+1))`, including the final return edge. Stride `n-s` reverses the
walk at the same start. For `n >= 3`, the directed stride is retained even when
an unoriented rendering would depict the same shape. A binary carrier is a
degenerate out-and-back traversal; it has no distinct reverse stride. A
singleton has no such coupling. Non-coprime strides belong to compound
multi-cycle constructions, rather than being silently admitted as unicursal.

The carrier distinguishes two exact geometric views:

- The circle projection of its index `j` has bearing `j/n` turns. Its ordered
  edges depict regular polygons and star polygons, including every coprime
  stride, not just the traditional named shapes.
- The intrinsic field distance between distinct carrier members is the same
  exact positive rational `p*R`, where `R` is the explicit parent reference
  radius and `p` is a positive exact coupling scale. This is the radius of the
  equal-field candidate and of its angular projection. `p=1/2` is the standard
  coupling; `p` is neither capped at one nor restricted to dyadic fractions.
  The projected planar chord lengths are not the intrinsic pair distances.

An arity-`n` field exposes `n*(n-1)/2` distinct unordered pair distances, but
a single authored `n`-ary construction is not that many binary relations.
Arity, walk, start, ordered carrier and exact scale survive independently.
The walk is not a proof that the complete native Möbius state has returned;
visible closure does not determine the sheet or a lifted winding path.

## Examples

| Arity | Representative directed strides | Names of the projected shapes |
| --- | --- | --- |
| 2 | 1 | Binary segment, out and back |
| 3 | 1, 2 | Triangle, reverse triangle |
| 4 | 1, 3 | Square |
| 5 | 1, 2, 3, 4 | Pentagon, pentagram and reverses |
| 6 | 1, 5 | Hexagon; stride 2 would form two triangles |
| 7 | 1, 2, 3, 4, 5, 6 | Heptagon and both heptagram families |
| 8 | 1, 3, 5, 7 | Octagon and octagram |
| 9 | 1, 2, 4, 5, 7, 8 | Nonagon and both nonagram families |
| 27 | all residues coprime to 27 | 27-point polygons and stars |

The English numerology family's nine-point stride is local stride 4, with
its three families' carrier positions mapped to `b + 3*j` on the 27-wheel.
Its 27-point star uses stride 13. Triangles in that already-declared profile
use scale 1; nine- and 27-point stars use scale 1/2. These are consumer
fixtures, not names or radius policies imposed by UCNS on another domain.

## Usage

```python
from fractions import Fraction
from ucns.ordinal_affixiation import Carrier
from ucns.unicursal import build_unicursal_shape, replay_unicursal_shape

carrier = Carrier(tuple(f'v{i}' for i in range(5)), 'example:five')
star = build_unicursal_shape(carrier, stride=2)
assert star.vertices == (0, 2, 4, 1, 3)
assert star.edges[-1] == (3, 0)
assert star.pair_distance('v0', 'v3') == Fraction(1, 2)
assert replay_unicursal_shape(star.record()).record() == star.record()
far = build_unicursal_shape(carrier, stride=2, coupling_scale=100)
assert far.radius == 100
```

Run `.venv/bin/python -m pytest -q tests/test_unicursal.py` for the focused
candidate checks. Follow the repository's full test/outcome, metadata, build
and Twine gates before a broader claim.

## hmmm

- This candidate retains carrier member identities and walk geometry. It does
  not yet define a general typed coupling of recursively closed heterogeneous
  gonol interiors or a bridge from UCHC ordinal `DiskStack`s and EPAC's
  independently declared oriented couplings.
- How simultaneous arity coupling composes with distinct sequential
  affixiation and native complete-state lifts remains unselected.
- Non-regular unicursal paths, variable strides, and declared multi-cycle
  compounds are outside this particular family.

## Version 2

The ordered turns determine the start and directed stride on the declared
carrier. Replay derives both from the first two turns and checks the entire
walk. The parent radius and coupling scale remain explicit because their
product alone cannot identify both. Rebuild older records from their producer.
