# Exact finite axes

Version 0.2 places a unit ray at turn k/N around a native Point. Its endpoint
is the origin plus the ray vector. Subtracting the origin recovers the
direction. Multiplying the turn by N must yield an integer.

Supply origin, axis_count and axis_ordinal to build_axis_circle_position.
Supply origin, axis_count and endpoint to replay_axis_circle_position.
BitCircle takes the same Point as its first argument. The old origin digest
cannot be inverted into a point. Callers need the original geometry.

The native point algebra combines terms of identical direction. Recovery
requires one exact unit term after subtraction. It does not approximate or
solve arbitrary sums of roots of unity.
