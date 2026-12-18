"""Ephemeral measurements of recursive comparison charts."""
# === MODULE_BUILD ===
# id: comparison_shape
#   module_name: shape
#   module_kind: engine
#   summary: Inspect exact incidences and numerical diagnostics of comparison overlays
#   owner: UCNS
#   public_surface: inspect, local_shape, local_measurements
#   internal_surface: _leaf, _node, _overlay, _sector, _points
#   auth_boundary: none
#   storage_boundary: none
#   network_boundary: none
#   user_data_boundary: none
#   admin_only: false
#   tests: none
#   rollout: explicit comparison inspection
#   rollback: restore previous geometry revision
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: comparison_shape_incidence
# given: a validated comparison gonol
# then: measure each overlay locally, preserving exact sector incidence separately from estimates
# === END CONTRACTS ===
from fractions import Fraction as F
from math import tau, lgamma, log, exp
from collections import Counter
from itertools import combinations

import numpy as np

from .attention import Gonol, measure
from .normal_grid import normal_vectors


def _angles(a, b):
    scale = np.linalg.norm(a, axis=-1) * np.linalg.norm(b, axis=-1)
    cos = np.divide((a*b).sum(axis=-1), scale, out=np.full_like(scale, np.nan), where=scale > 0)
    return np.arccos(np.clip(cos, -1, 1))


def _cloud(p):
    """Euclidean diagnostics. Volume uses the simplex of all supplied points."""
    c = p.mean(axis=0)
    q = p-c
    _, s, basis = np.linalg.svd(q, full_matrices=False)
    rank = int((s > s[0]*max(q.shape)*np.finfo(float).eps).sum())
    n = len(p)-1
    log_volume = (float(np.log(s[:n]).sum()) + log(n+1)/2-lgamma(n+1)
                  if 0 < n == rank else None)
    volume = (exp(log_volume) if log_volume is not None else (None if not n else 0.0))
    return dict(centroid=c, balance=np.linalg.norm(c), rank=rank, spectrum=s,
                occupancy=rank/p.shape[1], basis=basis[:rank],
                simplex_dimension=n, volume=volume, log_volume=log_volume,
                density=len(p)/volume if volume else None)


def _walk(p):
    d = np.diff(p, axis=0)
    lengths = np.linalg.norm(d, axis=1)
    bends = _angles(d[:-1], d[1:])
    # Unsigned dihedral between consecutive edge planes in any dimension.
    v = d[1:-1]
    vv = (v*v).sum(axis=1, keepdims=True)
    def reject(x):
        return x-v*np.divide((x*v).sum(axis=1, keepdims=True), vv,
                             out=np.full_like(vv, np.nan), where=vv > 0)
    twist = _angles(-reject(d[:-2]), reject(d[2:]))
    a, b = p[:, :2].T
    cross = a*np.roll(b, -1)-b*np.roll(a, -1)
    return dict(length=lengths.sum(), closed_perimeter=lengths.sum()+np.linalg.norm(p[-1]-p[0]),
                signed_projected_area=cross.sum()/2, bends=bends, dihedrals=twist)


def _points(rays, axes):
    p = np.zeros((len(rays), 2+len(axes)))
    angles = np.array([float(t)*tau for t, _, _ in rays])
    radii = np.array([float(r) for _, r, _ in rays])
    p[:, 0], p[:, 1] = radii*np.cos(angles), radii*np.sin(angles)
    for row, (_, _, v) in zip(p, rays):
        for k, val in v.items():
            row[axes[k]] = float(val)
    return p


def _crossings(x, y):
    """Strict transverse crossings in projection with full-space separation."""
    def det(a,b):
        return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    u,v = np.diff(x, axis=0), np.diff(y, axis=0)
    d = y[None,:-1,:2]-x[:-1,None,:2]
    den = det(u[:,None],v)
    with np.errstate(invalid='ignore', divide='ignore'):
        t,s = det(d,v)/den, det(d,u[:,None])/den
    i,j = np.nonzero((0<t)&(t<1)&(0<s)&(s<1))
    gap = x[i]+t[i,j,None]*u[i]-y[j]-s[i,j,None]*v[j]
    return i,j,np.linalg.norm(gap,axis=1)


def _overlay(a, b, walks):
    keys = sorted({k for ray in (*a, *b) for k in ray[2]})
    axes = {k:i+2 for i,k in enumerate(keys)}
    x, y = _points(a, axes), _points(b, axes)
    u, v = _cloud(x), _cloud(y)
    cos = np.linalg.svd(u['basis'] @ v['basis'].T, compute_uv=False)
    p = np.vstack((x,y))
    i, j = np.triu_indices(len(p), 1)
    # No quadratic-by-ambient-dimension intermediate for large stars.
    gram = p @ p.T
    norms = np.diag(gram)
    dist = np.sqrt(np.maximum(0, norms[i]+norms[j]-2*gram[i,j]))
    denom = np.sqrt(norms[i]*norms[j])
    angle = np.arccos(np.clip(np.divide(gram[i,j], denom,
                              out=np.full_like(denom,np.nan), where=denom>0), -1, 1))
    residuals = None
    if len(x) == len(y) and walks:
        # Equal ordinal correspondence, up to translation and orthogonal motion.
        gx, gy = x-u['centroid'], y-v['centroid']
        ga, gb = gx@gx.T, gy@gy.T
        na, nb = np.linalg.norm(ga), np.linalg.norm(gb)
        residuals = (np.linalg.norm(ga-gb),
                     np.linalg.norm(ga/na-gb/nb) if na and nb else None)
    return dict(axes=keys, left=u, right=v, union=_cloud(p), chords=dist,
                crossings=_crossings(x,y) if walks else None,
                congruence_similarity_residuals=residuals,
                ray_angles=angle, principal_angles=np.arccos(np.clip(cos, 0, 1)),
                centroid_distance=np.linalg.norm(u['centroid']-v['centroid']))


def _sector(a, b):
    t, r, u = a
    h, s, v = b
    # Scale-free ordered wedge with exact normal Gram entries.
    return (s/r, (h-t) % 1, sum(x*x for x in u.values())/(r*r),
            sum(x*x for x in v.values())/(s*s),
            sum(x*v.get(k, 0) for k,x in u.items())/(r*s))


def _symmetry(rays):
    # Planar carrier only. Preserve multiplicity and radius.
    raw = Counter((t,r) for t,r,_ in rays)
    t0,r0,_ = rays[0]
    return {sign: tuple(sorted(d for d in {(t-sign*t0)%1 for t,r in raw if r==r0}
                 if all(raw[(sign*t+d)%1,r]==n for (t,r),n in raw.items())))
            for sign in (1,-1)}


def _leaf(frame, nested=False, *, recursive=True):
    star = any(s.radius in (0,1) for s in frame)
    ordered = tuple(sorted(frame, key=lambda s:(s.radius, s)))
    vectors = list(normal_vectors(ordered)) if star else [dict(s.vector) for s in ordered]
    base = vectors[0] if not ordered[0].radius else {}
    rays = tuple((s.turn, s.radius, {k:x for k,x in v.items() if k not in base})
                 for s,v in zip(ordered, vectors) if s.radius)
    children = (tuple(_leaf(s.interior, True) for s in ordered if s.interior)
                if recursive else ())
    edges = combinations(rays, 2) if star else zip(rays, rays[1:])
    sectors = []
    fixed = set()
    for a,b in edges:
        sectors.append(_sector(a,b))
        fixed.add((a[1],sectors[-1]))
        if star:
            sectors.append(_sector(b,a))
            fixed.add((b[1],sectors[-1]))
    turns = [t for t,_,_ in rays]
    walk = None
    if not star or nested:
        axes = {k:i+2 for i,k in enumerate(sorted({k for _,_,v in rays for k in v}))}
        points = _points(rays, axes)
    if not star:
        walk = _walk(points)
        steps = [(b-a) % 1 for a,b in zip(turns, turns[1:])]
        walk['forward_turns'] = turns[0]+sum(steps)
        walk['closed_winding'] = (None if any((b-a)%1 == F(1,2) for a,b in
                                   zip(turns, turns[1:]+turns[:1])) else
                                   sum((b-a+F(1,2))%1-F(1,2)
                                       for a,b in zip(turns,turns[1:]+turns[:1])))
    motifs = Counter(sectors)
    for child in children:
        motifs.update(child['motifs'])
    return dict(projected={(w[0],w[1]) for w in sectors}, rays=rays, congruent=fixed, children=children, sectors=tuple(sectors), walk=walk,
                cloud=_cloud(points) if nested else None, symmetry=_symmetry(rays), handedness=tuple((w[1]<F(1,2))-(w[1]>F(1,2))
                    if w[1] else 0 for w in sectors),
                motifs=motifs)


def _mirror(w):
    return (w[0], -w[1] % 1, *w[2:])


def _node(obj):
    if not isinstance(obj, Gonol):
        return _leaf(obj)
    a,b = map(_node, obj.branches)
    x,y = a['rays'], b['rays']
    left, right = set(a['sectors']), set(b['sectors'])
    shared = left & right
    reflected = left & {_mirror(w) for w in right}
    # Exact common polar radial boundaries in the plane; the full rays
    # also coincide along this interval iff their normal slopes agree.
    boundaries = []
    for t,r,u in x:
        for h,s,v in y:
            if t == h:
                aligned = all(u.get(k,0)*s == v.get(k,0)*r for k in u.keys() | v.keys())
                boundaries.append((t, min(r,s), aligned))
    congruent = a['congruent'] & b['congruent']
    return dict(rays=x+y, children=(a,b), overlay=_overlay(
                    x,y,a.get('walk') is not None and b.get('walk') is not None), boundaries=boundaries,
                motifs=a['motifs'] & b['motifs'], congruent=congruent,
                sectors=shared, reflected=reflected,
                projected=a['projected'] & b['projected'])


def inspect(gonol):
    """Return exact local incidence and a fresh, disposable measurement tree."""
    return measure(gonol), _node(gonol)


def local_shape(frame):
    """Inspect this chart only, for callers already visiting every occurrence.

    Local rays, sectors, walk and projected symmetry are unchanged. Descendant
    observations are not recomputed or silently claimed as local results.
    Full recursive inspection remains the default in inspect and _leaf.
    """
    return _leaf(frame, recursive=False)


def local_measurements(frame):
    """Local walk, handedness and projected symmetry without unused Gram work.

    This narrower observation retains the same local values as local_shape.
    It does not claim sector, motif, cloud or descendant measurements. It is
    intended for callers that already carry full native geometry separately.
    """
    star = any(s.radius in (0, 1) for s in frame)
    ordered = tuple(sorted(frame, key=lambda s: (s.radius, s)))
    vectors = list(normal_vectors(ordered)) if star else [dict(s.vector) for s in ordered]
    base = vectors[0] if not ordered[0].radius else {}
    rays = tuple((s.turn, s.radius, {k:x for k,x in v.items() if k not in base})
                 for s,v in zip(ordered, vectors) if s.radius)
    handedness = []
    for a, b in (combinations(rays, 2) if star else zip(rays, rays[1:])):
        angles = ((b[0]-a[0]) % 1, (a[0]-b[0]) % 1) if star else ((b[0]-a[0]) % 1,)
        handedness.extend((t < F(1,2))-(t > F(1,2)) if t else 0 for t in angles)
    walk = None
    if not star:
        axes = {k:i+2 for i,k in enumerate(sorted({k for _,_,v in rays for k in v}))}
        walk = _walk(_points(rays, axes))
        turns = [t for t,_,_ in rays]
        steps = [(b-a) % 1 for a,b in zip(turns, turns[1:])]
        walk['forward_turns'] = turns[0]+sum(steps)
        walk['closed_winding'] = (None if any((b-a) % 1 == F(1,2) for a,b in
            zip(turns, turns[1:]+turns[:1])) else sum((b-a+F(1,2)) % 1-F(1,2)
            for a,b in zip(turns, turns[1:]+turns[:1])))
    return dict(rays=rays, walk=walk, symmetry=_symmetry(rays), handedness=tuple(handedness))
