"""Other clothes for the player: T-shirt, bare chest, bare arms, bare feet, flip-flops and tattoos.
Paint slots: 5 skin, 7 skin that an arm tattoo turns to ink (index.html model())."""
from hero import *
import hero


def ink(g, amount, slot):
    """Skin that a tattoo can darken; W holds how much, so the edges of the drawing are soft."""
    m = (g.K == 5) & (amount > .02)
    g.K[m], g.W[m] = slot, amount[m]
    return g


def soft(f, a, b, da, db, n=5):
    """Average of a drawing over a small patch round each vertex."""
    q = (np.arange(n) + .5) / n - .5
    return np.mean([f(a + i * da, b + j * db) for i in q for j in q], 0)


def skinned(g):
    """Uneven, living skin instead of one flat colour."""
    x, y, z = g.V.T
    g.mix('#d98f76', smooth(.3, 1.5, np.sin(x * 31 + 2 * np.sin(y * 17)) + np.sin(y * 23 + z * 29)) * .16)
    return mark(g, 5)


def tribal(s, a):
    """Rings and thorns. s = 0 at the shoulder, 1 at the wrist; a = angle round the arm."""
    saw = np.abs(((a / math.tau * 6) % 1) - .5) * 2
    big = np.abs(((a / math.tau * 4) % 1) - .5) * 2
    return ((s > .2) & (s < .225)) | ((s > .235) & (s < .25 + .1 * saw)) | ((s > .62) & (s < .64)) | ((s > .655) & (s < .67 + .1 * big)) | ((s > .845 - .1 * (1 - big)) & (s < .86)) | ((s > .875) & (s < .893))


def along(g, P):
    """Where each vertex is along the line P, and its angle round it."""
    P = np.array(P)
    i = np.array([np.argmin(((P - v) ** 2).sum(1)) for v in g.V])
    d = np.gradient(P, axis=0)[i]
    d /= np.linalg.norm(d, axis=1)[:, None]
    up = np.array([0, 1., 0]) - d * d[:, 1:2]
    up /= np.linalg.norm(up, axis=1)[:, None]
    o = g.V - P[i]
    return i / (len(P) - 1), np.arctan2((o * np.cross(d, up)).sum(1), (o * up).sum(1))


def rig():
    """Neck, backpack and straps, shared with the jacket."""
    _, _, neck, pack, straps = hero.body()
    return neck, pack, straps


def tee():
    neck, pack, straps = rig()
    t = blend([ell('T1', (0, 1.26, -.005), (.288, .205, .185), seg=26), ell('T1', (0, 1.02, 0), (.232, .24, .166), seg=26), *[ell('T1', (k * .285, 1.352, -.015), (.095, .088, .1)) for k in (-1, 1)], *[ell('T1', (k * .115, 1.285, .092), (.128, .085, .08)) for k in (-1, 1)],
               *[tube('T1', [(k * .06, 1.485, -.04), (k * .16, 1.44, -.038), (k * .28, 1.395, -.025)], [.055, .07, .066], 10, 8) for k in (-1, 1)], cyl('T1', (0, .86, 0), (.25, .13, .184), seg=26)], .016, 6400, 'T1', 3)
    x, y, z = t.V.T
    f = np.sin(x * 22 + 3 * np.sin(y * 8 + z * 5)) * smooth(1.25, 1.0, y) * .8 + np.sin((np.abs(x) * .8 + y) * 55) * smooth(.14, .26, np.abs(x)) * smooth(1.4, 1.3, y) * smooth(1.08, 1.2, y) * .7
    t.V += t.normals() * (.0045 * f)[:, None]
    t.mix('T2', smooth(.3, 1.1, -f) * .3)
    t.mix('T2', (np.abs(y - .815) < .006) * .9)
    band = tube('T2', [(.108 * math.sin(a), 1.478 - .028 * math.cos(a), -.018 + .118 * math.cos(a)) for a in np.linspace(0, math.tau, 26)], [.013] * 26, 7, 44, round_ends=False)
    return [t, band, neck, pack, straps]


def decal(t):
    """The skin of the upper chest once more, a hair above it: index.html puts the drawing of the shark on this."""
    g = t.copy()
    g.V = g.V + t.normals() * .0016
    ok = (np.abs(t.V[:, 0]) < .175) & (np.abs(t.V[:, 1] - 1.31) < .125) & (t.V[:, 2] > .03)
    g.F = g.F[ok[g.F].all(1)]
    keep = np.unique(g.F)
    to = np.zeros(len(g.V), int)
    to[keep] = np.arange(len(keep))
    q = Geo(g.V[keep], to[g.F], '#ffffff')
    return q


def chest():
    neck, pack, straps = rig()
    S = SKIN
    t = blend([ell(S, (0, 1.25, -.012), (.262, .215, .168), seg=30, rows=20), ell(S, (0, 1.02, -.004), (.218, .24, .148), seg=30, rows=20), *[ell(S, (k * .278, 1.35, -.015), (.088, .088, .092)) for k in (-1, 1)], *[ell(S, (k * .108, 1.288, .092), (.118, .076, .068), (0, k * .2, k * .12)) for k in (-1, 1)], *[ell(S, (k * .175, 1.2, -.045), (.095, .17, .105)) for k in (-1, 1)],
               *[tube(S, [(k * .06, 1.5, -.045), (k * .16, 1.44, -.045), (k * .28, 1.395, -.028)], [.058, .062, .058], 12, 8) for k in (-1, 1)], *[tube(S, [(k * .028, 1.418, .092), (k * .11, 1.43, .07), (k * .2, 1.438, .012)], [.014, .0125, .014], 8, 10) for k in (-1, 1)], cyl(S, (0, .86, 0), (.222, .12, .158), seg=30)], .0125, 11500, S, 3)
    x, y, z = t.V.T
    ax, front = np.abs(x), smooth(.03, .08, z)
    d = -.007 * np.exp(-(x / .011) ** 2) * smooth(1.19, 1.24, y) * smooth(1.39, 1.35, y)          # between the pecs
    d -= .005 * np.exp(-(x / .008) ** 2) * smooth(.93, .97, y) * smooth(1.19, 1.15, y)               # line down the belly
    for q in (1.155, 1.095, 1.035):
        d -= .0042 * np.exp(-((y - q - .012 * np.cos(ax * 30)) / .0075) ** 2) * smooth(.082, .06, ax)
    d -= .004 * np.exp(-((ax - .088 - (1.1 - y) * .08) / .012) ** 2) * smooth(.94, 1.0, y) * smooth(1.18, 1.13, y)
    d -= .006 * np.exp(-((y - 1.208 - .3 * (ax - .1) ** 2 * 10) / .011) ** 2) * smooth(.02, .05, ax) * smooth(.2, .17, ax)      # under the pecs
    d -= .012 * np.exp(-(x / .009) ** 2 - ((y - .985) / .011) ** 2)
    t.V += t.normals() * (d * front)[:, None]
    skinned(t)
    t.mix('#a55f4a', smooth(1.15, .8, np.hypot((ax - .125) / .0145, (y - 1.262) / .0125)) * front * .8)
    t.mix('#8a4d3a', np.exp(-(x / .008) ** 2 - ((y - .985) / .01) ** 2) * front * .8)
    t.mix('#c07a60', np.clip(-d / .007, 0, 1) * front * .4)
    global PATCH
    PATCH = decal(t)
    return [t, neck, pack, straps]


def hips():
    """Waistband of the trousers, in the trousers' own material, and a belt."""
    t = cloth(lathe('#46525c', [(.0001, .775), (.2, .775), (.243, .8), (.246, .85), (.238, .915), (.226, .917), (.0001, .9)], 40).tf(s=(1, 1, .73)), .003, '#2f3941')
    belt = lathe('#241c17', [(.246, .868), (.2515, .872), (.2505, .9), (.243, .904)], 40).tf(s=(1, 1, .735))
    return [t, belt, box('#b9a05a', (0, .886, .186), (.055, .042, .012), bev=.25), *[box('#3b464f', (k * .13, .886, .162), (.016, .055, .02), (0, k * .5, 0), .2, 1) for k in (-1, 1)]]


def arms_(sleeve):
    out = []
    for pts, h, o, make in (([(-.27, .05, -.06), (-.41, -.15, .06), (-.42, -.25, .26), (-.311, -.207, .488)], (-.275, -.195, .55), -1, grip), ([(.27, .05, -.06), (.38, -.18, .14), (.27, -.27, .42), (-.112, -.207, .712)], (-.2, -.185, .78), 1, cradle)):
        P = spline(pts, 10)
        n = 2 if sleeve else 0
        a = tube(SKIN, P[n:], [.078, .08, .074, .066, .058, .064, .062, .053, .042, .0335][n:], 22, 78 - 8 * n)
        s, t = along(a, spline(pts, 200))
        a.V += a.normals() * (.004 * np.exp(-((s - .27) / .09) ** 2) * np.cos(t) + .0022 * np.sin(t * 2 + 1) * np.exp(-((s - .62) / .1) ** 2))[:, None]      # biceps, forearm
        skinned(a)
        a.mix('#c98068', np.exp(-((s - .45) / .03) ** 2) * (np.cos(t) < -.3) * .35)                 # elbow
        ink(a, soft(tribal, s, t, .013, .27), 7)
        out += [a, mark(make(o), 5).tf(h)]
        if sleeve:
            c, b = np.array(P[0]), np.array(P[0]) - np.array(P[1])
            b = b / np.linalg.norm(b)
            q = tube('T1', [c + b * .075, c + b * .055, c + b * .02, *P[:4]], [.004, .06, .092, .098, .0965, .093, .092], 22, 30, round_ends=False)
            f = np.sin(q.V[:, 0] * 60 + 3 * np.sin(q.V[:, 1] * 24))
            q.V += q.normals() * (.0035 * f)[:, None]
            q.mix('T2', smooth(.2, 1.1, -f) * .28)
            e, b = np.array(P[3]), np.array(P[3]) - np.array(P[2])
            b = b / np.linalg.norm(b)
            out += [q, tube('T2', [e - b * .014, e - b * .004, e + b * .003], [.0945, .0955, .0925], 22, 5, round_ends=False)]
    return out


def bare_fists(k, sleeve):
    up = skinned(tube(SKIN, [(0, -.05 if sleeve else .03, 0), (0, -.08, .004), (0, -.14, .006), (0, -.24, 0), (0, -.31, 0)], [.074, .076, .072, .06, .056], 24, 46))
    a, y = np.arctan2(up.V[:, 0], up.V[:, 2]), up.V[:, 1]
    ink(up, soft(tribal, (.03 - y) / .34 * .5, a, .011, .25), 7)
    parts = [up]
    if sleeve:
        q = tube('T1', [(0, .1, 0), (0, .082, 0), (0, .045, 0), (0, -.05, .002), (0, -.135, .004)], [.004, .055, .086, .092, .09], 20, 22, round_ends=False)
        q.V += q.normals() * (.003 * np.sin(q.V[:, 1] * 70 + 3 * np.sin(q.V[:, 0] * 30)))[:, None]
        parts += [q, tube('T2', [(0, -.122, .004), (0, -.138, .004)], [.0925, .091], 20, 4, round_ends=False)]
    low = skinned(tube(SKIN, [(0, .03, 0), (0, -.05, .003), (0, -.12, .003), (0, -.2, .002), (0, -.275, 0)], [.057, .064, .06, .05, .041], 24, 46))
    a, y = np.arctan2(low.V[:, 0], low.V[:, 2]), low.V[:, 1]
    ink(low, soft(tribal, .5 + (.03 - y) / .305 * .5, a, .011, .25), 7)
    return parts, [low, hero.fists(k)[1][1]]


def ankle():
    """Lower leg without the boot: the trousers end above the ankle."""
    t = cloth(tube('#46525c', [(0, .02, 0), (0, -.09, -.004), (0, -.22, -.028), (0, -.35, -.034), (0, -.48, -.034), (0, -.585, -.036)], [.12, .117, .126, .118, .11, .106], 20, 32, round_ends=False), .008, '#2f3941')
    pad = [box('#23292d', (0, -.03, .1), (.17, .2, .07), (-.06, 0, 0), .42, 3), box('#343d42', (0, -.03, .134), (.11, .12, .025), (-.06, 0, 0), .4), *[torus('#23292d', (0, y, -.005), .12, .01, seg=18, k=4) for y in (.035, -.1)]]
    return [t, pad, tube('#2f3941', [(0, -.555, -.036), (0, -.59, -.036)], [.112, .11], 20, 4, round_ends=False)]


def foot(lift=0):
    """Bare foot, sole on the ground at SOLE. The big toe is on the inside (-x); the game mirrors the other leg."""
    S = SKIN
    p = [tube(S, [(0, -.5, -.036), (0, -.6, -.038), (0, -.68, -.036)], [.071, .061, .062], 16, 10), ell(S, (0, -.742, -.075), (.052, .056, .056)), *[ell(S, (k * .055, -.672 - .008 * k, -.03), (.02, .024, .022)) for k in (-1, 1)],
         tube(S, [(0, -.69, -.02), (-.006, -.722, .05), (-.008, -.752, .125), (-.004, -.768, .19)], [.062, .054, .043, .032], 14, 14), ell(S, (-.004, -.768, .165), (.079, .032, .075)), ell(S, (.022, -.77, .05), (.05, .03, .09)), ell(S, (-.012, -.758, .05), (.044, .034, .09))]
    nails = []
    for i in range(5):
        x, z, r = (-.054, -.018, .01, .035, .058)[i], (.292, .288, .272, .25, .224)[i], (.0215, .0152, .0146, .0138, .0134)[i]
        p.append(tube(S, [(x * .92, -.77, .19), (x, -.768, z - .035), (x, -.8 + r * 1.05, z)], [r * 1.05, r, r * .98], 9, 10))
        nails.append(ell('#f3d3bd', (x, -.8 + r * 1.95, z + r * .5), (r * .62, r * .22, r * .6), (.25, 0, 0), 8, 5))
    f = blend(p, .0072, 2600, S, 1)
    f.V[:, 1] = np.maximum(f.V[:, 1], SOLE + .001)
    x, y, z = f.V.T
    skinned(f)
    f.mix('#c98068', smooth(.25, .3, z) * .4 + smooth(-.1, -.13, z) * .35 + smooth(-.775, -.8, y) * .3)
    return [g.tf((0, lift, 0)) for g in (f, *[mark(n, 5) for n in nails])]


def flipflop():
    out = [(-.034, .345), (-.078, .32), (-.094, .25), (-.088, .16), (-.07, .06), (-.066, -.04), (-.058, -.115), (0, -.148), (.058, -.115), (.066, -.04), (.08, .06), (.096, .15), (.092, .23), (.066, .285), (.02, .33)]
    sole = plate('T3', [(z, x) for x, z in out], .026, .006, (0, SOLE + .014, 0), (0, 0, -math.pi / 2), smooth_pts=True)
    top = plate('#e9e4d8', [(z * .985, x * .97) for x, z in out], .007, .002, (0, SOLE + .029, 0), (0, 0, -math.pi / 2), smooth_pts=True)
    straps = [tube('T3', [(-.036, SOLE + .03, .238), (-.034, SOLE + .072, .222), (k * .05 - .004, SOLE + .098, .135), (k * .088, SOLE + .062, .05), (k * .078, SOLE + .028, .02)], [.008, .0095, .0125, .0115, .009], 8, 22) for k in (-1, 1)]
    return [foot(.03), sole, top, straps]


def build_extra(h):
    """h: the light head, which these clothes always wear: it looks the same and keeps the file small."""
    model('herohead', h, .6, .18)
    model('herotee', lean(tee()), .6, .18, others=h)
    model('herobare', lean(chest()), .55, .16, others=h)
    model('herohips', lean(hips()), .5, .1)
    model('herodecal', lean([PATCH]), 0)
    low = join(thigh())                                  # legs that stop at the belt instead of going up inside a jacket
    low.V[:, 1] = np.minimum(low.V[:, 1], -.005)
    model('herothighS', low, .5, .2)
    model('herotarms', arms_(True), .5, .16)
    model('herobarms', arms_(False), .45, .16)
    for k, n in ((1, 'L'), (-1, 'R')):
        up, low = bare_fists(k, True)
        model(f'fistupT{n}', up, .5, .1)
        model(f'fistlowN{n}', low, .5, .1)
        model(f'fistupN{n}', bare_fists(k, False)[0], .45, .1)
    model('heroshinS', ankle(), .5, .2)
    model('herofootB', foot(), .5, .08)
    model('herofootC', flipflop(), .5, .08)
    for n, tris in (('herotee', 4600), ('herobare', 6800), ('herotarms', 5200), ('herobarms', 5200), ('herothighS', 900), ('heroshinS', 1100), ('herofootB', 1100), ('herofootC', 1700)):
        simpler(n, n + '2', tris)
    for n, tris in (('herohead', 700), ('herotee', 1600), ('herobare', 1600), ('herotarms', 800), ('herobarms', 800), ('herothighS', 260), ('heroshinS', 260), ('herofootB', 160), ('herofootC', 200)):
        simpler(n, n + 'far', tris)
