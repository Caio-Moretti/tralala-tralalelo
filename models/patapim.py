from lib import *

# Brr Brr Patapim: a walking tree with a proboscis monkey's face and huge bare feet.
BARK, DARK, FACE = '#7a5236', '#4a2f1f', '#d99f72'
GREENS = ('#4f7a35', '#6b9640', '#3a5f2c', '#86ad4c')


def bark(g, k=1):
    x, y, z = g.V.T
    a = np.arctan2(x, z)
    n = np.sin(a * 14 + 2.4 * np.sin(y * 7) + 2 * np.sin(a * 3)) + .5 * np.sin(y * 31 + a * 9)
    g.V += g.normals() * (.012 * k * n)[:, None]
    g.mix(DARK, smooth(.1, -1.1, n) * .85).mix('#a57a52', smooth(.9, 1.4, n) * .5)
    return g


def leaves(n, seed, where, size=.17):
    """Overlapping pointed leaves; where(i, rng) gives a position and an outward direction."""
    rng = random.Random(seed)
    out = []
    for i in range(n):
        p, d = where(i, rng)
        d = np.array(d) / np.linalg.norm(d)
        down = np.array([0, -1, 0]) + d * .55 + np.array([rng.uniform(-.35, .35) for _ in range(3)])
        down /= np.linalg.norm(down)
        side = np.cross(down, d)
        side /= max(np.linalg.norm(side), 1e-3)
        L, w = size * rng.uniform(.8, 1.35), size * rng.uniform(.3, .42)
        up = np.cross(side, down)
        pts = [np.array(p) + down * L * t + side * w * s + up * (.05 * math.sin(t * 3.1) - abs(s) * .02) for t, s in ((0, 0), (.4, 1), (.4, 0), (.4, -1), (1, 0))]
        c = GREENS[rng.randrange(4)]
        g = Geo(pts + [q - up * .008 for q in pts], [(0, 1, 2), (0, 2, 3), (2, 1, 4), (3, 2, 4), (7, 6, 5), (8, 7, 5), (9, 6, 7), (9, 7, 8)], c)
        g.mix((c, .55), np.array([1, .2, .5, .2, 0] * 2))
        out.append(g)
    return out


def body():
    trunk = bark(blend([tube(BARK, [(0, .62, 0), (0, 1.0, .02), (0, 1.5, 0), (0, 1.95, 0)], [.36, .33, .3, .27], 22, 12), *[tube(BARK, [(math.sin(a) * .22, .95, math.cos(a) * .2), (math.sin(a) * .36, .68, math.cos(a) * .33), (math.sin(a) * .42, .5, math.cos(a) * .4)], [.09, .07, .02], 8, 8) for a in np.arange(7) * math.tau / 7]], .026, 3000, BARK, 2))
    # monkey face
    hd = blend([ell(FACE, (0, 2.08, .02), (.33, .34, .3), seg=26, rows=18), ell(FACE, (0, 1.9, .2), (.24, .19, .17)), *[ell(FACE, (k * .16, 2.0, .22), (.11, .1, .09)) for k in (-1, 1)], ell(FACE, (0, 2.22, .24), (.24, .05, .08)),
                tube(FACE, [(0, 2.12, .28), (0, 2.02, .42), (0, 1.86, .5), (0, 1.72, .47)], [.05, .085, .115, .085], 14, 14), ell(FACE, (0, 1.76, .475), (.115, .1, .09))], .021, 4200, FACE, 3, [ell(FACE, (k * .125, 2.13, .325), (.07, .05, .07)) for k in (-1, 1)] + [ell(FACE, (0, 1.69, .37), (.15, .035, .09), seg=18)])
    x, y, z = hd.V.T
    n = np.sin(x * 40 + 2 * np.sin(y * 31)) + np.sin(y * 47 + z * 35)
    hd.mix('#b87650', smooth(.4, 1.8, n) * .35).mix('#c4694a', smooth(.38, .5, z) * smooth(1.98, 1.8, y) * .55)
    hd.mix('#4a1a1a', (np.linalg.norm((hd.V - (0, 1.69, .37)) / (.158, .043, .1), axis=1) < 1.04) * 1.)
    for k in (-1, 1):
        hd.mix('#6d452f', smooth(1.3, .8, np.linalg.norm((hd.V - (k * .125, 2.13, .325)) / (.08, .06, .08), axis=1)) * .8)
    hd.mix(BARK, smooth(.05, -.08, z))
    p = [trunk, hd]
    for k in (-1, 1):
        e = np.array([k * .12, 2.128, .262])
        p += [ell('#f3e9d6', e, (.058,) * 3, seg=16, rows=12), ell('#8a4a1c', e + (0, 0, .034), (.031, .031, .027), seg=14, rows=8), ell('#0c0808', e + (0, 0, .05), (.015, .015, .012), seg=10, rows=7), ell('#ffffff', e + (.012, .014, .058), (.005,) * 3, seg=6, rows=4)]
        lid = ell('#a8693f', (0, 0, 0), (.066,) * 3, seg=16, rows=12)
        lid.F = lid.F[lid.V[lid.F].mean(1)[:, 1] > .022]
        p += [lid.tf(e, (.2, 0, -k * .28)), tube('#3a2416', [(k * .04, 2.195, .335), (k * .13, 2.235, .32), (k * .24, 2.225, .23)], [.018, .028, .012], 7, 8), ell(DARK, (k * .035, 1.735, .545), (.018, .022, .014), seg=8, rows=6), ell(FACE, (k * .33, 2.08, .02), (.045, .085, .06), seg=12, rows=8)]
    p += [box('#efe3c2', (i * .032, 1.708, .432 - abs(i) * .009), (.027, .03, .02), bev=.3, seg=1) for i in range(-3, 4)]
    # foliage: hair, beard and a cloak of leaves, with bare twigs sticking out
    def crown(i, r):
        a, q = r.uniform(0, math.tau), r.uniform(0, 1)
        d = np.array([math.sin(a) * math.cos(q), math.sin(q) + .15, math.cos(a) * math.cos(q)])
        if d[2] > .35 and d[1] < .75:
            d[2] *= -1
        return np.array([0, 2.12, -.02]) + d * (.34, .35, .32), d
    def cloak(i, r):
        a, y_ = r.uniform(.55, math.tau - .55) if i % 3 else r.uniform(0, math.tau), r.uniform(.95, 1.78)
        if i % 3 == 0:
            y_ = r.uniform(1.15, 1.6)
        q = .37 + .1 * math.sin((y_ - .9) * 3)
        return (math.sin(a) * q, y_, math.cos(a) * q * .95), (math.sin(a), .35, math.cos(a))
    p += leaves(150, 3, crown, .19) + leaves(230, 5, cloak, .2)
    rng = random.Random(8)
    for i in range(9):
        a = i * 2.4
        d = np.array([math.sin(a) * .6, 1, math.cos(a) * .5 - .1])
        o = np.array([0, 2.3, -.05]) + d * (.18, .05, .18)
        t = o + d * rng.uniform(.22, .42)
        p += [rod(DARK, o, t, .028, .009, 7), rod(DARK, (o + t) / 2, (o + t) / 2 + np.array([d[2], .8, -d[0]]) * .13, .013, .005, 5)]
    return p


def arm():
    """Branch arm, shoulder at the origin, twig fingers at the end (y = -.95)."""
    a = bark(blend([tube(BARK, [(0, .05, 0), (.06, -.22, -.02), (.04, -.5, .05), (0, -.78, .14)], [.085, .07, .06, .05], 12, 14), ell(BARK, (.05, -.46, .04), (.075, .07, .075)), ell(BARK, (0, -.82, .16), (.065, .06, .065)),
                    *[tube(BARK, [(x * .5, -.84, .17), (x * 1.4, -.96, .24), (x * 1.5, -1.06, .3)], [.026, .021, .009], 7, 7) for x in (-.06, -.02, .02, .06)], tube(BARK, [(-.04, -.8, .17), (-.12, -.86, .25)], [.026, .01], 7, 5)], .017, 1300, BARK, 1), .5)
    return [a, rod(DARK, (.06, -.3, 0), (.2, -.22, -.08), .02, .007, 6), *leaves(16, 11, lambda i, r: ((.05 + r.uniform(-.05, .05), -.05 - i * .035, r.uniform(-.06, .06)), (r.uniform(-1, 1), .3, r.uniform(-1, 1))), .13)]


def leg():
    """Bark thigh, human calf and a huge bare foot; hip at the origin, sole at y = -.62."""
    t = bark(tube(BARK, [(0, .1, 0), (0, -.12, .02), (0, -.3, .02)], [.15, .13, .1], 14, 10), .6)
    f = blend([tube(FACE, [(0, -.25, .02), (0, -.42, .0), (0, -.54, -.03)], [.09, .08, .07], 12, 8), ell(FACE, (0, -.55, .1), (.11, .07, .2)), ell(FACE, (0, -.57, .27), (.13, .05, .12)), ell(FACE, (0, -.56, -.07), (.08, .06, .07)), *[ell(FACE, (x, -.575, z), (r, r, r * 1.5)) for x, z, r in ((-.095, .42, .044), (-.035, .43, .032), (.015, .42, .03), (.06, .4, .028), (.1, .375, .026))]], .017, 1500, FACE, 2)
    f.mix('#b06f4c', smooth(-.56, -.62, f.V[:, 1]) * .7).mix('#c27a5a', smooth(.33, .42, f.V[:, 2]) * .4)
    return [t, f, *[ell('#f3dfc4', (x, -.548, z + .03), (r * .6, .008, r * .7), (.4, 0, 0), 8, 5) for x, z, r in ((-.095, .43, .04), (-.035, .435, .03), (.015, .425, .028), (.06, .405, .026), (.1, .38, .024))]]


def build():
    model('pata', body(), .6, .3)
    model('pataarm', arm(), .5, .2)
    model('pataleg', leg(), .5, .2)
    simpler('pata', 'patafar', 1500)
    simpler('pataarm', 'pataarmfar', 420)
    simpler('pataleg', 'patalegfar', 320)
