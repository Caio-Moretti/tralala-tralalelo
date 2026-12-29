"""Small modelling kit on top of Blender. Everything is in game space: +y up, characters face +z."""
import base64, json, math, random
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector, Euler
from mathutils.bvhtree import BVHTree

rad = math.radians


def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Geo:
    """Triangles plus paint. Paint = fixed colour C + weight W of a tint slot K chosen by the game."""

    def __init__(self, V, F, col='#ffffff'):
        self.V = np.asarray(V, float).reshape(-1, 3)
        tri = []
        for f in F:
            for i in range(1, len(f) - 1):
                tri.append((f[0], f[i], f[i + 1]))
        self.F = np.asarray(tri, int).reshape(-1, 3)
        self.flat = False
        self.paint(col)

    def paint(self, col):
        n = len(self.V)
        self.C, self.W, self.K = np.zeros((n, 3)), np.zeros(n), np.zeros(n, int)
        if callable(col):
            col(self)
            return self
        shade = 1
        if isinstance(col, tuple):
            col, shade = col
        if col.startswith('T'):
            self.W[:] = shade
            self.K[:] = int(col[1:])
        else:
            self.C[:] = rgb(col) * shade
        return self

    def mix(self, col, t):
        """Blend a colour in by weight t (per vertex)."""
        t = np.clip(t, 0, 1)
        shade = 1
        if isinstance(col, tuple):
            col, shade = col
        if col.startswith('T'):
            self.C *= (1 - t)[:, None]
            k = int(col[1:])
            self.W = np.where(self.K == k, self.W * (1 - t) + t * shade, np.where(t > .5, t * shade, self.W * (1 - t)))
            self.K = np.where(t > .5, k, self.K)
        else:
            self.C = self.C * (1 - t)[:, None] + rgb(col)[None] * shade * t[:, None]
            self.W = self.W * (1 - t)
        return self

    def shade(self, k):
        k = np.broadcast_to(k, len(self.V))
        self.C = self.C * k[:, None]
        self.W = self.W * k
        return self

    def tf(self, p=(0, 0, 0), r=(0, 0, 0), s=(1, 1, 1)):
        s = (s,) * 3 if np.isscalar(s) else s
        m = np.array(Euler(r, 'XYZ').to_matrix()) @ np.diag(s)
        self.V = self.V @ m.T + np.asarray(p)
        if np.linalg.det(m) < 0:
            self.F = self.F[:, ::-1]
        return self

    def copy(self):
        g = Geo.__new__(Geo)
        g.__dict__ = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in self.__dict__.items()}
        return g

    def mirror(self):
        return self.copy().tf(s=(-1, 1, 1))

    def normals(self):
        a, b, c = (self.V[self.F[:, i]] for i in range(3))
        fn = np.cross(b - a, c - a)
        n = np.zeros_like(self.V)
        for i in range(3):
            np.add.at(n, self.F[:, i], fn)
        return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]

    # -- Blender round trip
    def obj(self):
        me = bpy.data.meshes.new('g')
        me.from_pydata(self.V.tolist(), [], self.F.tolist())
        me.update()
        o = bpy.data.objects.new('g', me)
        bpy.context.collection.objects.link(o)
        return o


def take(o, col='#ffffff'):
    """Evaluate modifiers, read the mesh back and delete the object."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = o.evaluated_get(dg).to_mesh()
    g = Geo([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons], col)
    data = o.data
    bpy.data.objects.remove(o)
    (bpy.data.curves if isinstance(data, bpy.types.Curve) else bpy.data.meshes).remove(data)
    return g


def join(parts):
    parts = [p for p in flat_list(parts)]
    g = Geo.__new__(Geo)
    off, F = 0, []
    for p in parts:
        if p.flat:
            p = facet(p)
        F.append(p.F + off)
        off += len(p.V)
    parts = [facet(p) if p.flat else p for p in parts]
    for k in 'VCWK':
        setattr(g, k, np.concatenate([getattr(p, k) for p in parts]))
    g.F = np.concatenate(F)
    g.flat = False
    return g


def flat_list(x):
    for p in x:
        if isinstance(p, Geo):
            yield p
        else:
            yield from flat_list(p)


def facet(p):
    q = Geo.__new__(Geo)
    i = p.F.ravel()
    q.V, q.C, q.W, q.K = p.V[i], p.C[i], p.W[i], p.K[i]
    q.F = np.arange(len(i)).reshape(-1, 3)
    q.flat = False
    return q


# ---------- primitives
def grid(rings, col, cap=True, closed=True):
    """Skin a list of equal-length rings."""
    n, V, F = len(rings[0]), [tuple(p) for r in rings for p in r], []
    for i in range(len(rings) - 1):
        for j in range(n if closed else n - 1):
            k = (j + 1) % n
            F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    if cap:
        for i, flip in ((0, True), (len(rings) - 1, False)):
            c = len(V)
            V.append(tuple(np.mean(rings[i], axis=0)))
            for j in range(n):
                a, b = i * n + j, i * n + (j + 1) % n
                F.append((c, b, a) if flip else (c, a, b))
    g = Geo(V, F, col)
    a, b, c = (g.V[g.F[:, i]] for i in range(3))
    if (np.einsum('ij,ij->i', a, np.cross(b, c)).sum()) < 0:  # negative volume: turn inside out
        g.F = g.F[:, ::-1]
    return g


def lathe(col, prof, seg=20):
    return grid([[(r * math.sin(a), y, r * math.cos(a)) for a in np.linspace(0, math.tau, seg, endpoint=False)] for r, y in prof], col)


def ell(col, c, s, r=(0, 0, 0), seg=18, rows=12):
    return lathe(col, [(max(1e-4, math.sin(t)), -math.cos(t)) for t in np.linspace(0.02, math.pi - .02, rows)], seg).tf(c, r, s)


def cyl(col, c, s, r=(0, 0, 0), seg=16, bev=.15, top=1):
    """Cylinder along y with rounded rims. s = radius, length, radius."""
    rx, l, rz = s
    k = min(bev * min(rx, l), l / 2.01)
    pr = [(rx - k, -l / 2), (rx - k * .3, -l / 2 + k * .3), (rx, -l / 2 + k), (rx * top, l / 2 - k), (rx * top - k * .3, l / 2 - k * .3), (rx * top - k, l / 2)]
    return lathe(col, [(1e-4, -l / 2)] + pr + [(1e-4, l / 2)], seg).tf(c, r, (1, 1, rz / rx))


def rod(col, a, b, ra, rb=None, seg=14, bev=.15):
    a, b = Vector(a), Vector(b)
    d = b - a
    q = Vector((0, 1, 0)).rotation_difference(d.normalized()).to_euler()
    if seg <= 6:  # thin bars: a plain prism is enough
        top = (rb or ra)
        return lathe(col, [(ra, -d.length / 2), (top, d.length / 2)], seg).tf((a + b) / 2, q)
    return cyl(col, (a + b) / 2, (ra, d.length, ra), q, seg, bev, (rb or ra) / ra)


def box(col, c, s, r=(0, 0, 0), bev=.18, seg=2):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    if bev:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev * min(s), segments=seg, profile=.5, affect='EDGES')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    g = Geo([v.co[:] for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], col)
    bm.free()
    if not bev:
        g.flat = True
    return g.tf(c, r)


def torus(col, c, R, t, r=(0, 0, 0), seg=28, k=8, arc=math.tau, squash=1):
    full = arc >= math.tau - 1e-6
    rings = [[((R + t * math.cos(b)) * math.cos(a), t * squash * math.sin(b), (R + t * math.cos(b)) * math.sin(a)) for b in np.linspace(0, math.tau, k, endpoint=False)] for a in np.linspace(0, arc, seg + 1)]
    return grid(rings, col, cap=not full).tf(c, r)


def spline(pts, n):
    p = [np.asarray(q, float) for q in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(n):
        u = i / (n - 1) * (len(p) - 3)
        k = min(int(u), len(p) - 4)
        t = u - k
        a, b, c, d = p[k:k + 4]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def tube(col, pts, radii, seg=12, n=None, squash=(1, 1), round_ends=True):
    n = n or len(pts) * 4
    P = spline(pts, n)
    Rr = [max(1e-4, x[0]) for x in spline([(q,) for q in radii], n)]
    if round_ends:
        for end in (0, -1):
            d = P[0] - P[1] if end == 0 else P[-1] - P[-2]
            d = d / np.linalg.norm(d)
            r0, base = Rr[end], P[end]
            extra = [(base + d * r0 * math.sin(a), max(1e-4, r0 * math.cos(a))) for a in (.5, 1, 1.5)]
            if end == 0:
                P, Rr = [e[0] for e in extra[::-1]] + P, [e[1] for e in extra[::-1]] + Rr
            else:
                P, Rr = P + [e[0] for e in extra], Rr + [e[1] for e in extra]
    rings, up = [], None
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        if up is None:
            up = np.array([1., 0, 0]) if abs(d[0]) < .9 else np.array([0, 1., 0])
        up = up - d * np.dot(up, d)
        up /= np.linalg.norm(up)
        side = np.cross(d, up)
        rings.append([p + Rr[i] * (squash[0] * up * math.cos(a) + squash[1] * side * math.sin(a)) for a in np.linspace(0, math.tau, seg, endpoint=False)])
    return grid(rings, col)


def fin(col, sections, k=10):
    """Loft of lens-shaped sections: (leading edge, trailing edge, thickness, thickness direction)."""
    rings = []
    for a, b, t, n in sections:
        a, b, n = map(lambda q: np.asarray(q, float), (a, b, n))
        ring = []
        for u in np.linspace(0, math.tau, k, endpoint=False):
            x = (1 - math.cos(u)) / 2
            ring.append(a + (b - a) * x + n * t * math.sin(u) * (1.25 - .75 * x) / 2)
        rings.append(ring)
    return grid(rings, col)


def plate(col, pts, depth, bev=.02, c=(0, 0, 0), r=(0, 0, 0), res=2, smooth_pts=False, holes=()):
    """Side profile given as (z, y), thickness along x, with bevelled edges."""
    cu = bpy.data.curves.new('c', 'CURVE')
    cu.dimensions, cu.fill_mode = '2D', 'BOTH'
    cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = max(0, depth / 2 - bev), bev, res - 1, -bev
    for ring in (pts, *holes):
        sp = cu.splines.new('BEZIER' if smooth_pts else 'POLY')
        if smooth_pts:
            sp.bezier_points.add(len(ring) - 1)
            for q, (z, y) in zip(sp.bezier_points, ring):
                q.co, q.handle_left_type, q.handle_right_type = (z, y, 0), 'AUTO', 'AUTO'
            sp.resolution_u = 3
        else:
            sp.points.add(len(ring) - 1)
            for q, (z, y) in zip(sp.points, ring):
                q.co = (z, y, 0, 1)
        sp.use_cyclic_u = True
    o = bpy.data.objects.new('c', cu)
    bpy.context.collection.objects.link(o)
    g = take(o, col)
    g = weld(g)
    # curve plane (z, y, normal) -> (x, y, z)
    g.V = g.V[:, [2, 1, 0]]
    g.F = g.F[:, ::-1]
    a, b, d = (g.V[g.F[:, i]] for i in range(3))
    if np.einsum('ij,ij->i', a - g.V.mean(0), np.cross(b - g.V.mean(0), d - g.V.mean(0))).sum() < 0:
        g.F = g.F[:, ::-1]
    return g.tf(c, r)


def weld(g, eps=1e-4):
    key = np.round(g.V / eps).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    F = inv[g.F]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
    q = Geo.__new__(Geo)
    q.V, q.C, q.W, q.K, q.F, q.flat = g.V[first], g.C[first], g.W[first], g.K[first], F, g.flat
    return q


def blend(parts, voxel, tris, col, relax=4, cut=()):
    """Fuse shapes into one continuous skin, optionally carve others out of it, then simplify."""
    o = join(parts).obj()
    m = o.modifiers.new('r', 'REMESH')
    m.mode, m.voxel_size = 'VOXEL', voxel
    if relax:
        s = o.modifiers.new('s', 'CORRECTIVE_SMOOTH' if False else 'SMOOTH')
        s.factor, s.iterations = .5, relax
    tools = []
    for c in cut:
        t = c.obj()
        b = o.modifiers.new('b', 'BOOLEAN')
        b.operation, b.object, b.solver = 'DIFFERENCE', t, 'EXACT'
        t.hide_render = True
        tools.append(t)
    d = o.modifiers.new('t', 'TRIANGULATE')
    n = len(take_count(o))
    d = o.modifiers.new('d', 'DECIMATE')
    d.ratio = min(1, tris / n)
    g = weld(take(o))
    for t in tools:
        me = t.data
        bpy.data.objects.remove(t)
        bpy.data.meshes.remove(me)
    return g.paint(col)


def take_count(o):
    dg = bpy.context.evaluated_depsgraph_get()
    return list(o.evaluated_get(dg).to_mesh().polygons)


# ---------- light baked into the paint
def occlude(g, dist, strength=.6, rays=40, others=()):
    """Darken creases: cosine-weighted rays against the model itself."""
    allg = join([g, *others]) if others else g
    tree = BVHTree.FromPolygons(allg.V.tolist(), allg.F.tolist())
    N = g.normals()
    rng = random.Random(7)
    dirs = []
    for i in range(rays):
        u, a = (i + .5) / rays, i * 2.399963
        q = math.sqrt(u)
        dirs.append((q * math.cos(a), q * math.sin(a), math.sqrt(1 - u)))
    ao = np.ones(len(g.V))
    for i, (p, n) in enumerate(zip(g.V, N)):
        n = Vector(n)
        if n.length < .5:
            continue
        t = n.orthogonal().normalized()
        b = n.cross(t)
        o = Vector(p) + n * dist * .012
        hit = 0
        for x, y, z in dirs:
            r = tree.ray_cast(o, t * x + b * y + n * z, dist)
            if r[0] is not None:
                hit += 1 - (r[3] / dist) * .7
        ao[i] = 1 - strength * hit / rays
    return g.shade(ao)


# ---------- output
MODELS = {}


def model(name, parts, ao=.6, dist=.5, others=()):
    g = join(parts if isinstance(parts, (list, tuple)) else [parts])
    if ao:
        occlude(g, dist, ao, others=[join([others])] if others else ())
    MODELS[name] = g
    print(f'{name:14s} {len(g.V):6d} verts {len(g.F):6d} tris', flush=True)
    return g


def simpler(name, new, tris):
    """Distant version: decimate, then copy the paint from the closest original vertex."""
    from mathutils.kdtree import KDTree
    g = MODELS[name]
    w = weld(g, 1e-3)
    o = w.obj()
    d = o.modifiers.new('d', 'DECIMATE')
    d.ratio = min(1, tris / len(w.F))
    q = take(o)
    t = KDTree(len(g.V))
    for i, v in enumerate(g.V):
        t.insert(v, i)
    t.balance()
    i = np.array([t.find(v)[1] for v in q.V])
    q.C, q.W, q.K = g.C[i], g.W[i], g.K[i]
    MODELS[new] = q
    print(f'{new:14s} {len(q.V):6d} verts {len(q.F):6d} tris', flush=True)


def save(path):
    blob, info = bytearray(), {}
    for name, g in MODELS.items():
        V = g.V.astype(np.float32)
        lo, hi = V.min(0), V.max(0)
        size = np.maximum(hi - lo, 1e-6)
        n = len(V)
        start = len(blob)
        blob += np.round((V - lo) / size * 65535).astype('<u2').tobytes()
        blob += np.round(g.normals() * 127).astype('i1').tobytes()
        blob += np.round(np.clip(g.C, 0, 1) * 255).astype('u1').tobytes()
        blob += np.round(np.clip(g.W, 0, 1) * 255).astype('u1').tobytes()
        blob += g.K.astype('u1').tobytes()
        if len(blob) % 2:
            blob += b'\0'
        i = len(blob)
        assert n < 65536
        blob += g.F.astype('<u2').tobytes()
        info[name] = [start, n, i, len(g.F) * 3, *[round(float(x), 5) for x in (*lo, *size)]]
    with open(path, 'w') as f:
        f.write('// Generated by models/build.py in Blender. Do not edit.\n')
        f.write('window.MODELS=' + json.dumps({'at': info, 'data': base64.b64encode(bytes(blob)).decode()}, separators=(',', ':')) + ';\n')
    print('saved', path, len(blob) // 1024, 'KB', sum(len(g.F) for g in MODELS.values()), 'tris')
