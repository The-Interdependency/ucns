"""Candidate angular incidence in the SPACE-aligned polar component of normal grids.

Register local origins and SPACE axes. This measures coincidence of forward
directions, ignoring radial extent and affine normal offsets. A child's exit
has already contributed to its parent's heading, so transport the interior
by the incoming heading only. Preserve multiplicity and depth.
"""
# === MODULE_BUILD ===
# id: ucns_ray_incidence
# module_name: ray_incidence
# owner: UCNS
# summary: Register recursive polar rays and measure forward incidence
# internal_surface: visit
# tests: none
# auth_boundary: none
# network_boundary: none
# storage_boundary: none
# user_data_boundary: none
# admin_only: false
# rollout: explicit import
# rollback: remove candidate module
# module_kind: geometry
# public_surface: rays, incidence, rotated_polar_rays, moving_incidence
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: registered_forward_rays
# given: normal_grid sequences or stars with exact turns
# then: count coincident and strictly nonzero near directions separately
# === END CONTRACTS ===
from fractions import Fraction
from .normal_grid import read


def rays(frame):
    read(frame)

    def visit(local, base, depth):
        incoming = base
        for spoke in sorted(local, key=lambda s: s.radius):
            heading = (base + spoke.turn) % 1
            yield depth, heading
            if spoke.interior:
                yield from visit(spoke.interior, incoming, depth + 1)
            if spoke.radius != 1:
                incoming = heading

    yield from visit(frame, Fraction(), 0)


def incidence(direction, marks, tolerance):
    """Return exact and near counts over an iterable of turn coordinates."""
    if not 0 <= tolerance < Fraction(1, 4):
        raise ValueError('near cone must stay in the forward half-plane')
    exact = near = 0
    for mark in marks:
        delta = (mark - direction) % 1
        if not delta:
            exact += 1
        elif min(delta, 1 - delta) <= tolerance:
            near += 1
    return exact, near


def rotated_polar_rays(x, y, rotor):
    """Unit polar rays after SPACE-axis rotation into the transverse plane.

    SPACE is the fixed x axis: (x,y) -> (x,y cos(phi),y sin(phi)).
    These remain polar projections, not affine normal vectors.
    """
    import numpy as np
    a, b, c = np.broadcast_arrays(x, y * rotor.real, y * rotor.imag)
    return np.stack((a, b, c), axis=-1)


def moving_incidence(directions, axis, tolerance):
    """Numerical coincidence and forward near cone of moving polar rays.

    Uses the actual rotated unit ray coordinates, not complex wave phases.
    Exact rational coincidence in a locked chart remains available via
    incidence(). No heat or lexical evidence enters this observation.
    """
    import numpy as np

    if not 0 <= tolerance < Fraction(1, 4):
        raise ValueError('near cone must stay in the forward half-plane')
    distance = np.linalg.norm(directions-axis, axis=-1)
    if not np.isfinite(distance).all():
        raise ValueError('nonfinite moving ray')
    coincident = distance <= 1e-12
    near = (~coincident) & (distance <= 2*np.sin(float(tolerance)*np.pi)+1e-12)
    return coincident, near
