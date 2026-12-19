"""Explicit five-channel interference on complete native Cartesian packets.

This candidate couples zero-scale, octave, reciprocal, exact-ray and near-ray
fields before directional readout. It does not alter historical ComplexSweep.
"""
# === MODULE_BUILD ===
# id: native_five_field
# module_name: native_five_field
# module_kind: engine
# summary: Retain full native packets and couple five channels before projection
# owner: UCNS
# public_surface: CHANNELS, PacketCloud, Observer, SpaceJoin, Interference, construct, observer, carry, carry_observer, attach, glue_space, select, combine_channels, interfere
# internal_surface: _identity, _injective, _angles, _octave, _cloud, _path, _snapshot, _mapped_context, _source_exact, _map_snapshot, _replay, _SpaceInputs, _chart, _construct, _observer, _glue_space
# tests: none
# rollout: explicit candidate import; historical ComplexSweep unchanged
# rollback: omit this candidate
# auth_boundary: geometry only; no domain labels or learned channel gains
# storage_boundary: none
# network_boundary: none
# user_data_boundary: supplied native configurations and attached counts
# admin_only: false
# === END MODULE_BUILD ===
# === CONTRACTS ===
# id: full_native_five_packets
# given: a valid native frame with explicit references for unordered charts
# then: retain every positive-radius occurrence, its full origin/tip/SPACE/reference geometry, exact path and actual recursive attachment before ray classification
# id: full_native_five_primary
# given: complete packet clouds in one explicitly shared basis and a carried observer
# then: add the base once, octave and reciprocal deviations, and raw exact/near subfields before the full-vector norm and directional readout
# === END CONTRACTS ===
from dataclasses import dataclass, replace
from fractions import Fraction as F
from math import tau

import numpy as np

from .native_observables import (
    AffinePlacement, chart_points, _coincident, _readonly,
    _child_placement_from_charts,
)

CHANNELS = ('zero-scale', 'octave', 'reciprocal', 'exact-ray', 'near-ray')


def _snapshot(value, dtype=None):
    return _readonly(np.array(value, dtype=dtype, copy=True))


def _mapped_context(context, placement):
    return ('coordinate-map', context, placement.source_axes, placement.target_axes,
            placement.matrix.shape, placement.matrix.tobytes(), placement.offset.tobytes())


def _map_snapshot(placement):
    return replace(placement,matrix=_snapshot(placement.matrix),offset=_snapshot(placement.offset))


def _chart(frame, cache):
    """Operation-local reuse of native owner construction, never of heat or paths."""
    key = ('chart',id(frame))
    if key not in cache:
        source = chart_points(frame)
        # Private cache owns immutable backing storage; no writable public array
        # can poison a later use. Every top-level replay starts a fresh cache.
        points = np.frombuffer(source.points.tobytes(),dtype=source.points.dtype).reshape(source.points.shape)
        origin = np.frombuffer(source.origin.tobytes(),dtype=source.origin.dtype).reshape(source.origin.shape)
        cache[key] = (frame,replace(source,points=points,origin=origin))
    retained,result = cache[key]
    if retained is not frame:
        raise ValueError('native chart cache source identity differs')
    return result


def _source_exact(frame, paths, references, chart_cache=None):
    chart_cache = {} if chart_cache is None else chart_cache
    charts = {}
    result = []
    for path, reference in zip(paths, references, strict=True):
        if not path or path[:-1] != reference[:-1]:
            raise ValueError('a packet and reference must belong to the same source chart')
        prefix = path[:-1]
        if prefix not in charts:
            local = frame
            for i in prefix:
                local = tuple(sorted(local,key=lambda s:(s.radius,s)))[i].interior
            ordered = tuple(sorted(local,key=lambda s:(s.radius,s)))
            charts[prefix] = dict(zip((i for i,s in enumerate(ordered) if s.radius),
                                     _chart(local,chart_cache).rays,strict=True))
        rays = charts[prefix]
        result.append(_coincident(rays[path[-1]],rays[reference[-1]]))
    return np.array(result,dtype=bool)


def _identity(axes):
    n = len(axes)+2
    return AffinePlacement(axes, axes, _readonly(np.eye(n)),
                           _readonly(np.zeros(n)), ())


def _injective(placement):
    """Admit explicit native affine maps and common orthogonal basis changes.

    Nonzero mutually orthogonal columns prove injection without an SVD cutoff.
    A general shear is outside this map profile, not silently projected.
    """
    if not isinstance(placement, AffinePlacement):
        raise TypeError('an explicit native AffinePlacement is required')
    a = placement.matrix
    expected = (len(placement.target_axes)+2, len(placement.source_axes)+2)
    if a.shape != expected or placement.offset.shape != expected[:1]:
        raise ValueError('placement shape differs from its native bases')
    if not np.isfinite(a).all() or not np.isfinite(placement.offset).all():
        raise ArithmeticError('nonfinite native placement')
    scale = np.max(np.abs(a), axis=0)
    if np.any(scale == 0):
        raise ArithmeticError('collapsed native placement')
    unit = a/scale
    gram = unit.T@unit
    if not np.allclose(gram, np.diag(np.diag(gram)), atol=1e-12, rtol=1e-12):
        raise ValueError('placement must retain independent orthogonal source axes')


def _angles(vectors, references, exact, tolerance):
    sizes = np.linalg.norm(vectors, axis=1)
    other = np.linalg.norm(references, axis=1)
    if (not np.isfinite(vectors).all() or not np.isfinite(references).all()
            or not np.isfinite(sizes).all() or not np.isfinite(other).all()
            or np.any(sizes == 0) or np.any(other == 0)):
        raise ArithmeticError('nonfinite or collapsed full native ray')
    a, b = vectors/sizes[:, None], references/other[:, None]
    angles = 2*np.arctan2(np.linalg.norm(a-b, axis=1),
                         np.linalg.norm(a+b, axis=1))/tau
    if np.any((~exact) & (angles == 0)):
        raise ArithmeticError('distinct native rays collapse at numerical angular resolution')
    angles[exact] = 0.
    near = (~exact) & (angles > 0) & (angles <= float(tolerance))
    return _readonly(angles), _readonly(near)


def _octave(radius):
    if radius <= 0 or radius.numerator != 1 or radius.denominator.bit_count() != 1:
        raise ValueError('positive ordinal dyadic radius required')
    return 1-radius.denominator.bit_length()


@dataclass(frozen=True, slots=True, eq=False)
class PacketCloud:
    """Retained native geometry; no resultant replaces its occurrences.

    ``paths`` identify positive-radius packets in the original whole; references
    use the same radius-order occurrence paths. Octaves follow the product of
    positive ordinal radii along that path, as in the historical scale law.
    A centered zero-radius reference carries its child with unit scale phase.
    """
    frame: tuple
    axes: tuple
    paths: tuple
    reference_paths: tuple
    origins: np.ndarray
    tips: np.ndarray
    spaces: np.ndarray
    reference_origins: np.ndarray
    reference_tips: np.ndarray
    heat: tuple
    octaves: tuple
    exact: np.ndarray
    angles: np.ndarray
    near: np.ndarray
    tolerance: F
    attachment_steps: tuple
    context: object
    selection: tuple = ()
    construction: tuple = ()

    @property
    def coefficients(self):
        """Raw five-channel factors; exact/near are disjoint gated subfields."""
        exact = _source_exact(self.frame,self.paths,self.reference_paths)
        _,near = _angles(self.tips-self.origins,
                        self.reference_tips-self.reference_origins,exact,self.tolerance)
        z = np.array([(1, 1j, -1, -1j)[k % 4] for k in self.octaves])
        return _readonly(np.column_stack((np.ones(len(z)), z, z.conjugate(),
                                          exact, near)).astype(complex))


def _cloud(frame, axes, paths, refs, origins, tips, spaces, ref_origins,
           ref_tips, heat, octaves, exact, tolerance, steps, context, selection=(), chart_cache=None):
    arrays = [np.array(x, dtype=float, copy=True) for x in
              (origins, tips, spaces, ref_origins, ref_tips)]
    shape = (len(paths), len(axes)+2)
    if any(x.shape != shape for x in arrays):
        raise ValueError('packet arrays must retain every declared native coordinate')
    exact = _source_exact(frame,paths,refs,chart_cache)
    angles, near = _angles(arrays[1]-arrays[0], arrays[4]-arrays[3], exact, tolerance)
    return PacketCloud(frame, axes, tuple(paths), tuple(refs),
        *(_readonly(x) for x in arrays), tuple(heat), tuple(octaves),
        _readonly(exact), angles, near, tolerance, tuple(steps), context, tuple(selection))


def construct(frame, *, ray_tolerance=F(), counts=None, references=None):
    """Construct one actual native configuration without synthetic spin phases.

    ``counts(frame, path)`` supplies one nonnegative integer per radius-order slot,
    so equal frames at distinct occurrences need not have equal exposure.
    ``references`` maps chart paths to positive-radius slot indices. A sequence
    defaults to its unique exit; a star or centered star requires an explicit
    reference. Exact means the same forward ray, not common-origin intersection.
    Near incidence excludes exact and is measured after full affine transport.
    The reference packet itself participates in the exact subfield.
    """
    return _construct(frame,ray_tolerance,counts,references,{})


def _construct(frame, ray_tolerance, counts, references, chart_cache):
    if not isinstance(ray_tolerance, F) or not 0 <= ray_tolerance < F(1, 4):
        raise ValueError('an exact forward cone in turns is required')
    references = {} if references is None else dict(references)
    if any(type(path) is not tuple or any(type(i) is not int or i < 0 for i in path)
           for path in references):
        raise ValueError('reference keys must be exact native occurrence paths')
    root = _chart(frame,chart_cache)
    data = [[] for _ in range(11)]
    used = set()
    captured_counts = []

    def visit(local, placement, path, octave):
        chart = _chart(local,chart_cache)
        ordered = tuple(sorted(local, key=lambda s:(s.radius,s)))
        active = [i for i,s in enumerate(ordered) if s.radius]
        if path in references:
            ref = references[path]; used.add(path)
        elif ordered[0].radius and ordered[-1].radius == F(1, 2):
            ref = len(ordered)-1
        else:
            raise ValueError('unordered chart needs an explicit reference at '+str(path))
        if type(ref) is not int or ref not in active:
            raise ValueError('reference must name a positive-radius native occurrence')
        weights = tuple(0 for _ in ordered) if counts is None else tuple(counts(local,path))
        if len(weights) != len(ordered) or any(type(h) is not int or h < 0 for h in weights):
            raise ValueError('one nonnegative integer count per native occurrence required')
        captured_counts.append((path,weights))
        origin = placement.apply(chart.origin)
        points = placement.apply(chart.points)
        space = np.zeros(len(chart.axes)+2); space[0] = 1.
        space = placement.directions(space)
        ray_by_slot = dict(zip(active, chart.rays, strict=True))
        for index, spoke in enumerate(ordered):
            level = octave + (_octave(spoke.radius) if spoke.radius else 0)
            if spoke.radius:
                row = ((*path,index), (*path,ref), origin, points[index], space,
                       origin, points[ref], weights[index], level,
                       _coincident(ray_by_slot[index],ray_by_slot[ref]),
                       (*path,index,placement.steps))
                for column,value in zip(data,row,strict=True): column.append(value)
            if spoke.interior:
                step = _child_placement_from_charts(ordered,index,chart,
                                                    _chart(spoke.interior,chart_cache))
                visit(spoke.interior,placement.compose(step),
                      (*path,index),level)
    visit(frame,_identity(root.axes),(),0)
    if used != references.keys():
        raise ValueError('reference path does not identify a retained chart')
    paths,refs,origins,tips,spaces,ro,rt,heat,octaves,exact,steps = data
    cloud = _cloud(frame,root.axes,paths,refs,origins,tips,spaces,ro,rt,
                  heat,octaves,exact,ray_tolerance,steps,('native-frame',frame),
                  chart_cache=chart_cache)
    return replace(cloud,construction=('construct',frame,ray_tolerance,
                   tuple(captured_counts),tuple(references.items())))


@dataclass(frozen=True, slots=True, eq=False)
class Observer:
    frame: tuple
    path: tuple
    ray: int | None
    axes: tuple
    origin: np.ndarray
    direction: np.ndarray
    attachment_steps: tuple
    context: object
    construction: tuple = ()


def _path(frame, path, chart_cache=None):
    if type(path) is not tuple or any(type(i) is not int or i < 0 for i in path):
        raise ValueError('observer needs an exact native occurrence path')
    chart_cache = {} if chart_cache is None else chart_cache
    placement = _identity(_chart(frame,chart_cache).axes)
    local = frame
    for i in path:
        ordered = tuple(sorted(local,key=lambda s:(s.radius,s)))
        if not 0 <= i < len(ordered) or not ordered[i].interior:
            raise ValueError('observer path must identify an intact child')
        child = ordered[i].interior
        step = _child_placement_from_charts(ordered,i,_chart(local,chart_cache),
                                           _chart(child,chart_cache))
        placement = placement.compose(step)
        local = child
    return local,placement


def observer(frame, path=(), *, ray=None):
    """Carry actual local SPACE, or an explicitly selected native ray."""
    return _observer(frame,path,ray,{})


def _observer(frame, path, ray, chart_cache):
    local,placement = _path(frame,path,chart_cache)
    chart = _chart(local,chart_cache)
    direction = np.zeros(len(chart.axes)+2)
    if ray is None:
        direction[0] = 1.
    else:
        ordered = tuple(sorted(local,key=lambda s:(s.radius,s)))
        if type(ray) is not int or not 0 <= ray < len(ordered) or not ordered[ray].radius:
            raise ValueError('observer ray must be a positive-radius native occurrence')
        direction = chart.points[ray]-chart.origin
    return Observer(frame,path,ray,placement.target_axes,_snapshot(placement.apply(chart.origin)),
                    _snapshot(placement.directions(direction)),placement.steps,('native-frame',frame),
                    ('observer',frame,path,ray))


def carry(cloud, placement):
    """Change coordinates of packets and references; remeasure full near angles.

    This does not add a physical ordinal attachment or scale phase. Use attach
    for a child occurrence in an actual parent configuration.
    """
    _injective(placement)
    if cloud.axes != placement.source_axes:
        raise ValueError('cloud and placement source bases differ')
    result = _cloud(cloud.frame,placement.target_axes,cloud.paths,cloud.reference_paths,
        placement.apply(cloud.origins),placement.apply(cloud.tips),
        placement.directions(cloud.spaces),placement.apply(cloud.reference_origins),
        placement.apply(cloud.reference_tips),cloud.heat,cloud.octaves,cloud.exact,
        cloud.tolerance,(*cloud.attachment_steps,placement.steps),
        _mapped_context(cloud.context,placement),cloud.selection)
    return replace(result,construction=('carry',cloud,_map_snapshot(placement)))


def carry_observer(value, placement):
    _injective(placement)
    if value.axes != placement.source_axes:
        raise ValueError('observer and placement source bases differ')
    return replace(value,axes=placement.target_axes,
        origin=_snapshot(placement.apply(value.origin)),direction=_snapshot(placement.directions(value.direction)),
        attachment_steps=(*value.attachment_steps,placement.steps),
        context=_mapped_context(value.context,placement),
        construction=('carry-observer',value,_map_snapshot(placement)))


def attach(cloud, parent, path):
    """Place an intact intrinsic child in its actual parent, including scale phase."""
    child,placement = _path(parent,path)
    if child != cloud.frame or cloud.context != ('native-frame',cloud.frame):
        raise ValueError('attachment requires the actual intrinsic child frame')
    shift = 0
    local = parent
    for i in path:
        spoke = tuple(sorted(local,key=lambda s:(s.radius,s)))[i]
        shift += _octave(spoke.radius) if spoke.radius else 0
        local = spoke.interior
    moved = carry(cloud,placement)
    result = _cloud(parent,moved.axes,tuple((*path,*p) for p in moved.paths),
        tuple((*path,*p) for p in moved.reference_paths),moved.origins,moved.tips,
        moved.spaces,moved.reference_origins,moved.reference_tips,moved.heat,
        tuple(k+shift for k in moved.octaves),moved.exact,moved.tolerance,
        moved.attachment_steps,('native-frame',parent),
        tuple(tuple((*path,*p) for p in group) for group in moved.selection))
    return replace(result,construction=('attach',cloud,parent,path))


@dataclass(frozen=True, slots=True, eq=False)
class _SpaceInputs:
    clouds: tuple
    observers: tuple


@dataclass(frozen=True, slots=True, eq=False)
class SpaceJoin:
    """Explicit common-line field; not a normal_grid star with invented exits."""
    source_clouds: tuple
    source_observers: tuple
    coordinate_roles: tuple
    placements: tuple
    clouds: tuple
    observers: tuple
    observer: Observer


def glue_space(clouds, observers):
    """Isometrically identify actual origins and SPACE lines, retain complements.

    For each unit SPACE direction u, the map has shared row u.T and its own
    complete block I-u*u.T. Offset maps the actual origin to zero. The retained
    block is redundant by one coordinate but loses no source coordinate:
    x = origin + u*y_shared + y_own_block. Carrier blocks never align by index.
    This explicit candidate assumes a common oriented SPACE line; it does not
    assert semantic correspondence or an existing closed-gonol parent.
    """
    return _glue_space(clouds,observers,{})


def _glue_space(clouds, observers, chart_cache):
    clouds,observers = tuple(clouds),tuple(observers)
    if not clouds or len(clouds) != len(observers):
        raise ValueError('one actual SPACE observer per complete carrier required')
    sizes = [len(c.axes)+2 for c in clouds]
    roles = (('common-SPACE',),)+tuple(('carrier-complement',i,k)
                  for i,n in enumerate(sizes) for k in range(n))
    axes = roles[2:]
    context = object()  # constructed target identity, never inferred from key equality
    inputs = _SpaceInputs(clouds,observers)
    placements=[]; moved=[]; carried=[]
    start=1
    for cloud,value,n in zip(clouds,observers,sizes,strict=True):
        if (not isinstance(value,Observer) or value.ray is not None
                or value.axes != cloud.axes or value.context != cloud.context):
            raise ValueError('gluing requires actual SPACE in each carrier context')
        norm = float(np.linalg.norm(value.direction))
        if (not np.isfinite(value.origin).all() or not np.isfinite(norm) or norm<=0):
            raise ArithmeticError('SPACE gluing requires finite origin and nonzero direction')
        unit = value.direction/norm
        matrix = np.zeros((len(roles),n))
        matrix[0] = unit
        matrix[start:start+n] = np.eye(n)-np.outer(unit,unit)
        offset = -matrix@value.origin
        placement = AffinePlacement(cloud.axes,axes,_snapshot(matrix),_snapshot(offset),
                                    (('common-SPACE-isometry',len(placements)),))
        placements.append(placement)
        # This map is constructed here from the validated nonzero SPACE unit:
        # T.T*T = u*u.T + (I-u*u.T)**2 = I. No arbitrary map or caller-supplied
        # validation flag enters this path. Public carry retains its Gram guard.
        # Keep the original dense application association: an algebraically
        # factored (x-o) projection can change signed rounding at a boundary.
        result = _cloud(cloud.frame,axes,cloud.paths,cloud.reference_paths,
            placement.apply(cloud.origins),placement.apply(cloud.tips),placement.directions(cloud.spaces),
            placement.apply(cloud.reference_origins),placement.apply(cloud.reference_tips),
            cloud.heat,cloud.octaves,cloud.exact,cloud.tolerance,
            (*cloud.attachment_steps,placement.steps),context,cloud.selection,chart_cache)
        moved.append(replace(result,context=context,
                             construction=('space-cloud',inputs,len(moved))))
        carried.append(replace(value,axes=axes,origin=_snapshot(placement.apply(value.origin)),
                               direction=_snapshot(placement.directions(value.direction)),
                               attachment_steps=(*value.attachment_steps,placement.steps),context=context,
                               construction=('space-observer',inputs,len(carried))))
        start += n
    first = carried[0]
    common = replace(first,origin=_snapshot(np.zeros(len(roles))),
                     direction=_snapshot(np.eye(1,len(roles),0)[0]),
                     construction=('space-common',inputs))
    for value in carried:
        if (not np.allclose(value.origin,common.origin,atol=1e-12,rtol=1e-12)
                or not np.allclose(value.direction/np.linalg.norm(value.direction),
                                   common.direction,atol=1e-12,rtol=1e-12)):
            raise ArithmeticError('SPACE gluing did not resolve the common oriented line')
    return SpaceJoin(clouds,observers,roles,tuple(placements),tuple(moved),tuple(carried),common)


def select(cloud, *, prefixes):
    """Select explicit occurrence subtrees while retaining their complete context."""
    prefixes = tuple(prefixes)
    if not prefixes or any(type(p) is not tuple or any(type(i) is not int or i<0 for i in p)
                           for p in prefixes):
        raise ValueError('explicit occurrence prefixes required')
    keep = [i for i,path in enumerate(cloud.paths)
            if any(path[:len(prefix)]==prefix for prefix in prefixes)]
    if not keep or any(not any(p[:len(prefix)]==prefix for p in cloud.paths) for prefix in prefixes):
        raise ValueError('selection names an absent native occurrence subtree')
    result = _cloud(cloud.frame,cloud.axes,tuple(cloud.paths[i] for i in keep),
        tuple(cloud.reference_paths[i] for i in keep),cloud.origins[keep],cloud.tips[keep],
        cloud.spaces[keep],cloud.reference_origins[keep],cloud.reference_tips[keep],
        tuple(cloud.heat[i] for i in keep),tuple(cloud.octaves[i] for i in keep),
        cloud.exact[keep],cloud.tolerance,cloud.attachment_steps,cloud.context,
        (*cloud.selection,prefixes))
    return replace(result,construction=('select',cloud,prefixes))


def _replay(value, cache):
    """Reconstruct geometry from retained inputs before using any cached fields."""
    key = ('value',id(value))
    if key in cache:
        return cache[key]
    if not isinstance(value,(PacketCloud,Observer)) or not value.construction:
        raise ValueError('retained native construction required')
    operation,*args = value.construction
    if operation == 'construct':
        frame,tolerance,counts,references = args
        count_map = dict(counts)
        result = _construct(frame,tolerance,lambda local,path:count_map[path],
                            dict(references),cache)
    elif operation == 'observer':
        frame,path,ray = args
        result = _observer(frame,path,ray,cache)
    elif operation == 'carry':
        result = carry(_replay(args[0],cache),args[1])
    elif operation == 'carry-observer':
        result = carry_observer(_replay(args[0],cache),args[1])
    elif operation == 'attach':
        result = attach(_replay(args[0],cache),args[1],args[2])
    elif operation == 'select':
        result = select(_replay(args[0],cache),prefixes=args[1])
    elif operation in ('space-cloud','space-observer','space-common'):
        inputs = args[0]
        join_key = ('space',id(inputs))
        if join_key not in cache:
            cache[join_key] = _glue_space(tuple(_replay(c,cache) for c in inputs.clouds),
                                        tuple(_replay(o,cache) for o in inputs.observers),cache)
        join = cache[join_key]
        result = (join.observer if operation == 'space-common' else
                  join.clouds[args[1]] if operation == 'space-cloud' else join.observers[args[1]])
    else:
        raise ValueError('unknown retained native construction')
    if type(result) is not type(value):
        raise ValueError('native construction result type differs')
    scalars = ('frame','axes','paths','reference_paths','heat','octaves','tolerance') if isinstance(value,PacketCloud) else ('frame','path','ray','axes')
    arrays = ('origins','tips','spaces','reference_origins','reference_tips','exact','angles','near') if isinstance(value,PacketCloud) else ('origin','direction')
    if any(getattr(value,name) != getattr(result,name) for name in scalars):
        raise ValueError('retained native construction inputs differ from cached fields')
    if any(not np.array_equal(getattr(value,name),getattr(result,name)) for name in arrays):
        raise ValueError('retained native construction differs from cached geometry')
    cache[key] = result
    return result


@dataclass(frozen=True, slots=True, eq=False)
class Interference:
    clouds: tuple
    observer: Observer
    addresses: tuple
    normalization: float
    amplitudes: np.ndarray
    coefficients: np.ndarray
    residual_coefficients: np.ndarray
    front_mask: np.ndarray
    back_mask: np.ndarray
    raw_front: np.ndarray
    raw_back: np.ndarray
    residual_front: np.ndarray
    residual_back: np.ndarray
    primary_front: np.ndarray
    primary_back: np.ndarray
    front_energy: float
    back_energy: float
    margin: float
    supported: bool

    @property
    def raw_channels(self):
        """Expand retained coefficient/vector factors without dropping packets."""
        return _readonly(self.coefficients[:,:,None]*self.amplitudes[:,None,:])


def combine_channels(channels):
    """Apply the declared mixed-baseline law to full vector channel amplitudes.

    The penultimate axis names the five raw channels. This is a linear vector
    operation; a synthetic slot intervention is not itself a native frame.
    """
    raw = np.asarray(channels,dtype=complex)
    if raw.ndim < 2 or raw.shape[-2] != 5 or not np.isfinite(raw).all():
        raise ValueError('five finite full-vector channels required')
    residual = raw.copy()
    residual[...,1:3,:] -= raw[...,0,None,:]
    return _snapshot(residual.sum(axis=-2))


def interfere(*clouds, observer, resolution=1e-12):
    """Add full-vector channels before norm: C0+(C+-C0)+(C--C0)+Ce+Cn.

    The two scale channels have baseline C0. Exact/near are raw gated subfields
    with baseline zero. M=sum ||(1+count)*d||² counts each packet once, never
    once per channel. Componentwise complexification retains all Cartesian
    coordinates. A caller must explicitly place every cloud and the observer
    into one common chart; no carrier basis alignment is inferred here.
    """
    if not clouds or not isinstance(observer,Observer):
        raise ValueError('complete packet clouds and explicit observer required')
    cache = {}
    clouds = tuple(_replay(c,cache) for c in clouds)
    observer = _replay(observer,cache)
    if not np.isfinite(resolution) or resolution < 0:
        raise ValueError('finite nonnegative numerical resolution required')
    if any(not isinstance(c,PacketCloud) or c.axes != observer.axes
           or c.context != observer.context for c in clouds):
        raise ValueError('all clouds and observer must share an explicitly constructed target context')
    directions = np.vstack([c.tips-c.origins for c in clouds])
    heat = np.array([1+h for c in clouds for h in c.heat],dtype=float)
    weighted = directions*heat[:,None]
    mass = float((weighted*weighted).sum())
    axis_size = float(np.linalg.norm(observer.direction))
    if (not np.isfinite(weighted).all() or not np.isfinite(mass) or mass<=0
            or not np.isfinite(observer.origin).all() or not np.isfinite(axis_size) or axis_size<=0):
        raise ArithmeticError('native packet normalization and observer must be finite and nonzero')
    amplitudes = weighted.astype(complex)/np.sqrt(mass)
    coefficients = np.vstack([c.coefficients for c in clouds])
    residuals = coefficients.copy(); residuals[:,1:3] -= coefficients[:,0,None]
    tips = np.vstack([c.tips for c in clouds])
    position = tips-observer.origin
    dots = position@observer.direction
    bound = resolution*np.linalg.norm(position,axis=1)*axis_size
    if not all(np.isfinite(x).all() for x in (position,dots,bound)):
        raise ArithmeticError('native directional readout exceeds numerical range')
    front,back = dots>bound,dots < -bound
    raw_front,raw_back = (coefficients[mask].T@amplitudes[mask] for mask in (front,back))
    res_front,res_back = (residuals[mask].T@amplitudes[mask] for mask in (front,back))
    primary_front,primary_back = combine_channels(raw_front),combine_channels(raw_back)
    forward = float(np.vdot(primary_front,primary_front).real)
    backward = float(np.vdot(primary_back,primary_back).real)
    margin = forward-backward
    if not np.isfinite([forward,backward,margin]).all():
        raise ArithmeticError('native interference exceeds numerical range')
    addresses = tuple((i,*path) for i,c in enumerate(clouds) for path in c.paths)
    return Interference(tuple(clouds),observer,addresses,mass,
        *(_readonly(x) for x in (amplitudes,coefficients,residuals,front,back,
            raw_front,raw_back,res_front,res_back,primary_front,primary_back)),
        forward,backward,margin,margin>resolution)
