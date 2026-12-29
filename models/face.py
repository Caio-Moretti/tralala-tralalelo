"""A human head as one continuous surface: rings that follow the profile of a real face, then eye sockets, nose, lips and jaw pushed in or out of it.
Head units: chin at y = 1.55, eyes at 1.777, crown at 2.02, face towards +z."""
from lib import *

EYE, R, LID = (.0665, 1.777), .0285, .0108


def mouth(ax):
    """Height of the line between the lips: the corners turn up, half a smile."""
    return 1.6455 + .0014 * np.cos(ax / .012) * np.exp(-(ax / .02) ** 2) + .0042 * (ax / .045) ** 2.4


def bump(x, y, cx, cy, sx, sy):
    return np.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)


def curve(pts):
    """Smooth interpolation through (y, value) pairs."""
    p = np.array(pts, float)
    m = np.gradient(p[:, 1], p[:, 0])

    def f(y):
        i = np.clip(np.searchsorted(p[:, 0], y) - 1, 0, len(p) - 2)
        h = p[i + 1, 0] - p[i, 0]
        t = np.clip((y - p[i, 0]) / h, 0, 1)
        return (2 * t ** 3 - 3 * t ** 2 + 1) * p[i, 1] + (t ** 3 - 2 * t ** 2 + t) * h * m[i] + (3 * t ** 2 - 2 * t ** 3) * p[i + 1, 1] + (t ** 3 - t ** 2) * h * m[i + 1]
    return f


FRONT = curve([(1.548, .1), (1.556, .132), (1.572, .158), (1.59, .16), (1.612, .149), (1.645, .158), (1.69, .163), (1.74, .163), (1.777, .164), (1.82, .176), (1.87, .174), (1.92, .152), (1.965, .108), (2.0, .045), (2.018, -.03)])
BACK = curve([(1.548, .06), (1.572, .03), (1.6, .01), (1.64, -.03), (1.69, -.1), (1.75, -.19), (1.82, -.232), (1.89, -.228), (1.95, -.19), (2.0, -.11), (2.018, -.05)])
WIDE = curve([(1.548, .034), (1.556, .052), (1.572, .074), (1.6, .106), (1.645, .128), (1.69, .139), (1.74, .15), (1.79, .154), (1.85, .16), (1.91, .15), (1.96, .118), (2.0, .062), (2.018, .012)])


def almond(x, y, k):
    """Below zero inside the opening of the eye."""
    u = (x - k * EYE[0]) * k / .0275                 # -1 inner corner, 1 outer corner
    c = np.clip(1 - u * u, 0, 1)
    mid = EYE[1] + .0022 * u                          # the outer corner sits a little higher
    up, dn = mid + LID * c ** .62, mid - .0078 * c ** .8
    return np.where(np.abs(u) < 1, np.maximum(y - up, dn - y), .01)


def surface(rows=150, cols=132):
    s = np.linspace(0, 1, rows)
    d = np.interp(s, np.linspace(0, 1, 9), [1.548, 1.585, 1.63, 1.672, 1.712, 1.765, 1.815, 1.92, 2.018])   # denser rows where the features are
    u = np.linspace(-math.pi, math.pi, cols, endpoint=False)
    a = u - .56 * np.sin(u)
    Y, A = np.meshgrid(d, a, indexing='ij')
    zf, zb, w = FRONT(Y), BACK(Y), WIDE(Y)
    cz = np.minimum((zf + zb) / 2, zf - .5 * w - .02)
    c, n = np.cos(A), np.sin(A)
    e = np.where(c > 0, .86, .95)                     # the face is flatter than an ellipse
    X = w * np.sign(n) * np.abs(n) ** .94
    Z = cz + np.where(c > 0, zf - cz, cz - zb) * np.sign(c) * np.abs(c) ** e
    x, y = X, Y
    f = smooth(-.02, .06, Z)
    ax = np.abs(x)
    dz = np.zeros_like(X)
    # bone
    arch = 1.8165 + .008 * np.sin(np.clip((ax - .015) / .1, 0, 1) * math.pi)
    dz += .013 * np.exp(-((y - arch) / .0125) ** 2) * smooth(.0, .025, ax) * smooth(.135, .095, ax)
    dz -= .0045 * bump(ax, y, 0, 1.806, .012, .012)
    dz -= .018 * bump(ax, y, .06, 1.784, .034, .0205)
    dz += .0105 * bump(ax, y, .1, 1.74, .034, .019)
    dz -= .0105 * bump(ax, y, .098, 1.684, .026, .028)
    dz -= .005 * bump(ax, y, .15, 1.845, .03, .035)
    dz += .006 * bump(ax, y, .013, 1.576, .02, .014)
    # nose: bridge, tip, wings
    t = np.clip((1.806 - y) / (1.806 - 1.712), 0, 1.3)
    under = smooth(1.6855, 1.7065, y)
    ridge = (.012 + .032 * np.minimum(t, 1) ** 1.2 + .004 * np.sin(np.minimum(t, 1) * math.pi)) * smooth(1.822, 1.795, y) * under
    wid = .0112 + .0064 * np.minimum(t, 1) ** 1.6
    dz += ridge * np.exp(-(ax / wid) ** 2.2)
    dz += .0105 * bump(ax, y, 0, 1.7135, .0185, .0135) * under
    dz += .0235 * np.exp(-((ax - .0235) / .0118) ** 2 - ((y - 1.7055) / .0115) ** 2) * smooth(1.6885, 1.698, y)
    dz -= .004 * np.exp(-((ax - .0385 - (1.712 - y) * .3) / .0065) ** 2) * smooth(1.655, 1.68, y) * smooth(1.72, 1.7, y)
    # mouth
    lipw = np.exp(-(ax / .037) ** 4)
    line = mouth(ax)
    dz += .0125 * bump(ax, y, 0, 1.648, .056, .03)
    dz += .0072 * np.exp(-((y - line - .0078) / .0062) ** 2) * lipw * (1 - .22 * np.exp(-(ax / .006) ** 2))
    dz += .0098 * np.exp(-((y - line + .0098) / .0078) ** 2) * np.exp(-(ax / .031) ** 4)
    dz -= .0095 * np.exp(-((y - line) / .0024) ** 2) * np.exp(-(ax / .046) ** 8)
    dz -= .0045 * bump(ax, y, .053, 1.651, .008, .0085)
    dz -= .003 * np.exp(-(ax / .0055) ** 2) * smooth(1.659, 1.664, y) * smooth(1.692, 1.684, y)
    Z = Z + dz * f
    # lids lie on the eyeball
    ez = eye_z()
    for k in (-1, 1):
        r2 = (x - k * EYE[0]) ** 2 + ((y - EYE[1]) * 1.02) ** 2
        ball = ez + np.sqrt(np.clip((R * 1.09) ** 2 - r2, 0, None))
        q = smooth(R * 1.2, R * .78, np.sqrt(r2)) * (Z > 0)
        Z = Z * (1 - q) + np.maximum(Z, ball) * q
        m = almond(x, y, k)                           # crease above the upper lid
        Z -= .0032 * np.exp(-((m - .0078) / .0026) ** 2) * (y > EYE[1]) * (np.abs(x - k * EYE[0]) < .034) * f
        Z -= .0014 * np.exp(-((m - .0095) / .003) ** 2) * (y < EYE[1]) * (np.abs(x - k * EYE[0]) < .03) * f
    return X, Y, Z


def eye_z():
    return .1395


def skin(col, tris=11000):
    X, Y, Z = surface()
    n, m = X.shape
    # slide the grid so its lines follow the edge of the eyelids
    for k in (-1, 1):
        for _ in range(3):
            v = almond(X, Y, k)
            near = (np.abs(v) < .0021) & (Z > 0) & (np.abs(X - k * EYE[0]) < .0268)
            Y = np.where(near, Y - v * np.sign(Y - EYE[1]), Y)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij')
    a, b, c, d = (i * m + j).ravel(), (i * m + (j + 1) % m).ravel(), ((i + 1) * m + (j + 1) % m).ravel(), ((i + 1) * m + j).ravel()
    F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    mid = V[F].mean(1)
    open_ = np.zeros(len(F), bool)
    for k in (-1, 1):
        open_ |= (almond(mid[:, 0], mid[:, 1], k) < 0) & (mid[:, 2] > 0)
    F = F[~open_]
    lo, hi = len(V), len(V) + 1
    V = np.concatenate([V, [V[:m].mean(0), V[-m:].mean(0) + (0, .002, 0)]])
    r = np.arange(m)
    F = np.concatenate([F, np.stack([np.full(m, lo), (r + 1) % m, r], 1), np.stack([np.full(m, hi), (n - 1) * m + r, (n - 1) * m + (r + 1) % m], 1)])
    g = Geo(V, F, col)
    o = g.obj()
    q = o.modifiers.new('d', 'DECIMATE')
    q.ratio = min(1, tris / len(F))
    return weld(take(o)).paint(col)


def depth(g):
    """Height of the face at (x, y), read from the finished mesh."""
    t = BVHTree.FromPolygons(g.V.tolist(), g.F.tolist())

    def z(x, y):
        h = t.ray_cast(Vector((x, y, 1)), Vector((0, 0, -1)))
        return h[0].z if h[0] is not None else 0
    return z


def lidline(k, up, n=13, out=.0):
    """Points along the edge of an eyelid, from the inner to the outer corner."""
    p = []
    for u in np.linspace(-.985, .985, n):
        c = max(0, 1 - u * u)
        x, m = k * (EYE[0] + u * .0275), EYE[1] + .0022 * u
        y = m + (LID * c ** .62 if up else -.0078 * c ** .8)
        d = (x - k * EYE[0]) ** 2 + (y - EYE[1]) ** 2
        p.append((x, y, eye_z() + math.sqrt(max(0, (R * 1.075) ** 2 - d)) + out))
    return p


def ear(k, col, tris=1500):
    """Outer rim, inner fold, lobe and the hollow between them."""
    c = np.array([k * .153, 1.752, -.022])

    def at(y, z, o):
        return c + (k * (o + .012 - z * .32), y, z)
    rim = tube(col, [at(-.006, .03, .0), at(.02, .034, .006), at(.044, .018, .012), at(.05, -.01, .015), at(.034, -.032, .017), at(.004, -.034, .015), at(-.024, -.018, .01), at(-.044, .004, .004), at(-.046, .018, .0), at(-.03, .024, -.002)], [.006, .0072, .0075, .0078, .0078, .007, .0068, .009, .0095, .006], 8, 40)
    fold = tube(col, [at(.03, .008, .006), at(.022, -.012, .01), at(-.004, -.017, .01), at(-.024, -.002, .006)], [.005, .0068, .0068, .005], 7, 16)
    tragus = ell(col, at(-.006, .022, .005), (.006, .009, .006), seg=8, rows=6)
    plate_ = ell(col, at(.002, -.002, .001), (.009, .047, .032), (0, k * .3, 0), 16, 12)
    g = blend([rim, fold, tragus, plate_], .0042, tris, col, 1)
    d = np.abs(g.V - c)
    q = smooth(.026, .008, np.hypot((g.V[:, 1] - 1.752) * .8, g.V[:, 2] + .018))
    return g.mix('#a8604a', q * .55).mix('#d9866c', smooth(.03, .05, d[:, 1]) * .3)
