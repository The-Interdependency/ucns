# Shared-occurrence fields (candidate)

`ucns.affine_join.shared_occurrence(left, left_path, right, right_path)` constructs
one chart containing two complete native wholes around explicitly identified
equal child geometry. Paths select actual native occurrences, including a
centered reference where applicable. The caller supplies the identification;
equal geometry does not itself prove that two source events are the same.
Repeated equal participants remain distinguishable by their occurrence paths.

Each child-to-parent placement has injective linear part `A` and offset `b`.
For a whole-chart point `x`, the candidate keeps both:

```
shared coordinate = A⁺ (x - b)
complement        = (I - A A⁺) (x - b)
```

The joined chart identifies the shared coordinate block and preserves separate
complete left and right complement blocks. Neither whole is projected away.
The original point is recoverable as `b + A*shared + complement`. The common
child maps identically from either side. The original constructions, paths and
placement descriptors remain attached to the result.

Native placement columns are orthogonal under the declared affine extension.
The implementation computes their left inverse without an SVD rank cutoff;
small nonzero dimensions cannot silently disappear. Nonfinite inverse geometry
or inconsistent bases are refused. All Cartesian values remain numerical.

The ambient metric is explicitly the direct sum of the shared child's local
coordinates and each full parent's residual coordinates. This is a candidate
geometric extension, not a unique natural metric. It introduces no corpus
names, semantic role coordinates, count weights or label-derived phase.

## Geometric support

`shared_support(join)` carries every positive-radius origin-to-tip packet at
every recursive scale through the declared affine maps. Both context charts
retain their local occurrences. The identified child subtree is included once
in its native local basis. All packet origins, endpoints and occurrence
addresses remain inspectable.

The declared readout uses the shared SPACE axis and origin. A displacement
becomes the complete complex vector `(x + i*y, normal coordinates)`; a single
positive total squared-mass normalization applies to all packets. Packets in
the open forward and backward halfspaces contribute to separate summed vector
fields. Support is positive forward-minus-backward squared field norm, with
`1e-12` reserved as a numerical resolution guard. Boundary packets remain
present, with no directional support in either open halfspace. Cancellation
is a represented field result, never an undefined phase that deletes packets.

The result retains the raw packets, normalized amplitudes, halfspace masks,
both complex fields, energies, margin and support Boolean. The consumer may
retain every supported candidate and ambiguity; this operator supplies no
semantic ranking or answer-label comparison. This readout is a new candidate,
separate from historical scalar SPACE support.

An optional `observer_path` selects a closed occurrence in the right whole as
the perspective. Its native origin and SPACE direction travel through its
actual occurrence placement and the right whole's join map. Thus a source
match can be a center, definition or other nested constituent while the
proposed candidate remains the observer. The result retains this path and the
carried observer origin and direction. Omitting it preserves shared-child
perspective.

## Construction checks

Direct checks established identical shared-child placement, recovery of both
whole charts, complete parent map rank, and composition through nested paths.
A finite geometry intervention showed that complete native normal coordinates
can change the support decision: one fixture had native margin
`-0.12375289091764463` but planar-only margin `0.07499473920366806`.
The native field therefore refuses support that the planar projection admits.
These are geometric construction observations, not semantic quality evidence.

## hmmm

Empirical usefulness on source-bound inference remains the consumer's separate
question. Exact Cartesian incidence involving transcendental values remains
outside this numerical candidate. The explicit choice of ambient metric and
halfspace readout is retained with the result rather than promoted to a unique
law of cross-context meaning.
