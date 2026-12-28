"""Six Seven: a giant made of the two numbers. Its one eye lives in the hole of the 6, and it weighs both hands up and down."""
from lib import *

SKIN, DARK, PALE, DEEP, NAIL = '#7f4a9c', '#3a1d52', '#c08fd0', '#12060f', '#1c1216'
SEVEN = '#c4552e'
HOLE = (-.5, 1.38, .1)


def hide_(g, seven=False):
    """Thick wrinkled hide: veins, pale bumps and dark folds. The 6 is purple, the 7 is orange, and they bleed into each other."""
    x, y, z = g.V.T
    if seven:
        t = smooth(-.06, .16, x + .05 * np.sin(y * 13) + .03 * np.sin(y * 31 + z * 9))
        g.mix(SEVEN, t)
    w = np.sin(y * 24 + 3 * np.sin(x * 9) + 2 * np.sin(z * 11)) * .5 + .5
    u = np.sin(x * 13 + 4 * np.sin(y * 5 + 1) + 3 * np.sin(z * 7)) * .5 + .5
    g.mix(DARK, w ** 5 * .5 + u ** 4 * .3)
    g.mix('#e9b9a0' if seven else PALE, (1 - w) ** 6 * .4)
    v = np.abs(np.sin(x * 8 + 3 * np.sin(y * 4.4) + z * 3))
    g.mix('#5a1030', (v < .05) * .5)
    return g


def body():
    # the 6: a tail that curls down into a ring
    a = [(-.5 + .43 * math.sin(t), 1.38 + .45 * math.cos(t), 0) for t in np.linspace(-1.35, -1.35 + math.tau, 26)]
    six = [tube(SKIN, [(-.16, 2.62, -.02), (-.36, 2.66, 0), (-.62, 2.5, 0), (-.83, 2.15, 0), (-.93, 1.78, 0), (-.94, 1.45, 0)], [.13, .19, .21, .22, .22, .21], 18, 34), tube(SKIN, a, [.2] * 26, 18, 70)]
    # the 7: a bar with a mouth, and a leg that leans
    seven = [tube(SKIN, [(.1, 2.5, 0), (.5, 2.52, .02), (.98, 2.5, 0)], [.2, .24, .2], 18, 24), tube(SKIN, [(.98, 2.48, 0), (.84, 2.05, 0), (.62, 1.55, 0), (.46, 1.02, 0)], [.21, .2, .2, .23], 18, 30), ell(SKIN, (.5, 2.5, .12), (.38, .22, .17))]
    base = [ell(SKIN, (0, .95, -.02), (.78, .2, .24)), ell(SKIN, (.02, 1.5, -.05), (.2, .5, .15)), ell(SKIN, (-1.02, 1.72, -.02), (.18, .2, .18)), ell(SKIN, (.86, 1.8, -.02), (.2, .2, .18)), ell(SKIN, (-.02, 2.42, -.04), (.2, .14, .13))]
    mouth = ell(DEEP, (.52, 2.49, .32), (.29, .125, .17))
    g = blend(six + seven + base, .02, 15000, SKIN, 2, cut=[mouth])
    # bumps and wrinkles pushed into the surface itself
    n = g.normals()
    x, y, z = g.V.T
    g.V += n * (.011 * np.sin(y * 24 + 3 * np.sin(x * 9) + 2 * np.sin(z * 11)) + .008 * np.sin(x * 31 + y * 17) * np.sin(z * 29 + y * 21))[:, None]
    hide_(g, True)
    q = np.linalg.norm((g.V - np.array((.52, 2.49, .32))) / np.array((.29, .125, .17)), axis=1)
    g.mix('#7a1522', smooth(1.35, 1.12, q) * .85).mix(DEEP, smooth(1.12, 1.0, q))
    e = np.hypot(g.V[:, 0] - HOLE[0], g.V[:, 1] - HOLE[1])
    g.mix('#5a1024', smooth(.33, .24, e) * .8)
    p = [g]
    # the socket behind the eye
    p.append(ell('#2a0a16', (HOLE[0], HOLE[1], -.06), (.29, .29, .12), seg=28, rows=16))
    # crooked teeth, gums and tongue
    rng = random.Random(67)
    for row, k, m in ((2.585, -1, 9), (2.395, 1, 8)):
        for i in range(m):
            t = (i + .5) / m * 2 - 1
            c = np.array((.52 + t * .235, row - .035 * abs(t) ** 2 * -k * -1, .235 + .035 * (1 - t * t)))
            h = rng.uniform(.05, .085)
            p.append(tube('#d8c89a', [c, c + (rng.uniform(-.008, .008), k * h * .6, .012), c + (rng.uniform(-.012, .012), k * h, .004)], [.021, .017, .004], 7, 8))
    p.append(tube('#a03040', [(.5, 2.42, .16), (.55, 2.415, .27), (.6, 2.36, .36), (.63, 2.25, .385)], [.07, .075, .065, .03], 12, 18, squash=(1, .45)))
    p.append(tube('#c9d6c0', [(.4, 2.4, .3), (.4, 2.28, .315), (.4, 2.2, .312)], [.007, .005, .009], 6, 8))
    # brow over the eye, a few hairs on top, horns of bone along the back of the 6
    p.append(hide_(tube(SKIN, [(-.86, 1.62, .15), (-.62, 1.76, .24), (-.36, 1.72, .24), (-.16, 1.56, .15)], [.05, .085, .085, .05], 12, 22)))
    for i, (cx, cy) in enumerate(((-.62, 2.68), (-.9, 2.36), (-1.1, 2.02))):
        d = np.array((cx + .3, cy - 1.7, 0)) / np.hypot(cx + .3, cy - 1.7)
        c = np.array((cx, cy, 0)) - d * .05
        p.append(tube('#cbb98e', [c, c + d * .11, c + d * .2 + (0, .05, 0)], [.06, .04, .004], 10, 10))
    for i in range(16):
        c = np.array((.15 + i * .053, 2.7, rng.uniform(-.06, .06)))
        p.append(tube(NAIL, [c, c + (rng.uniform(-.03, .03), .1, -.02), c + (rng.uniform(-.09, .09), .19, -.05)], [.007, .005, .001], 5, 6))
    return p


def arm(k):
    """Shoulder at the origin. Elbow bent, the forearm forward and the palm open to the sky."""
    col = SKIN
    el, wr = np.array((k * .2, -.55, .02)), np.array((k * .22, -.47, .66))
    up = [ell(col, (0, 0, 0), (.17, .18, .16)), tube(col, [(0, 0, 0), (k * .11, -.24, -.02), el], [.14, .155, .12], 14, 16), ell(col, (k * .13, -.26, .06), (.12, .17, .12)), ell(col, el, (.125, .125, .13)),
          tube(col, [el, (k * .22, -.55, .3), wr], [.12, .13, .08], 14, 18), ell(col, (k * .22, -.57, .24), (.12, .1, .17))]
    c = wr + (0, .01, .15)
    up += [ell(col, c, (.145, .06, .15))]
    nails = []
    for i in range(4):
        x = (i - 1.5) * .072
        a = c + (x, .0, .1)
        l = (.2, .25, .24, .19)[i]
        b, d = a + (x * .35, -.01, l * .55), a + (x * .55, .07, l)
        up += [tube(col, [a, b, d], [.042, .038, .027], 9, 14), ell(col, b, (.041, .041, .041), seg=9, rows=7)]
        nails.append(tube(NAIL, [d + (0, .0, -.01), d + (x * .05, .035, .03), d + (x * .05, .085, .035)], [.022, .016, .002], 7, 7))
    up += [tube(col, [c + (-k * .1, .0, -.05), c + (-k * .21, .03, .03), c + (-k * .24, .09, .11)], [.05, .042, .026], 9, 12)]
    nails.append(tube(NAIL, [c + (-k * .24, .09, .105), c + (-k * .245, .15, .135)], [.021, .002], 7, 5))
    g = blend(up, .0135, 5200, col, 2)
    n = g.normals()
    x, y, z = g.V.T
    g.V += n * (.007 * np.sin(z * 38 + 3 * np.sin(x * 12)) * np.sin(y * 21 + 1))[:, None]
    if k > 0:
        g.mix(SEVEN, np.ones(len(g.V)))
    hide_(g)
    g.mix('#dba48c' if k > 0 else '#cda0d2', smooth(.05, .02, np.linalg.norm((g.V - c - np.array((0, .06, .02))) / np.array((3.2, 1, 3.6)), axis=1)) * .7)
    return [g, *nails]


def leg(k):
    t = [ell(SKIN, (0, .02, 0), (.2, .2, .2)), tube(SKIN, [(0, .05, 0), (k * .03, -.22, .03), (k * .03, -.42, .0), (k * .03, -.66, -.02)], [.19, .17, .15, .13], 14, 18), ell(SKIN, (k * .03, -.3, .09), (.11, .1, .09)), ell(SKIN, (k * .04, -.74, .1), (.17, .09, .27))]
    nails = []
    for i in range(3):
        x = k * .04 + (i - 1) * .115
        t.append(ell(SKIN, (x, -.76, .36), (.062, .06, .09)))
        nails.append(tube(NAIL, [(x, -.755, .42), (x, -.765, .49), (x, -.8, .53)], [.034, .024, .003], 7, 7))
    g = blend(t, .015, 3600, SKIN, 2)
    n = g.normals()
    g.V += n * (.008 * np.sin(g.V[:, 1] * 34 + 2 * np.sin(g.V[:, 0] * 14)))[:, None]
    if k > 0:
        g.mix(SEVEN, np.ones(len(g.V)))
    hide_(g)
    g.mix(DARK, smooth(-.5, -.85, g.V[:, 1]) * .5)
    return [g, *nails]


def eye():
    """Pivot at its centre, looking along +z."""
    g = ell('#d9cba6', (0, 0, 0), (.19, .19, .19), seg=48, rows=36)
    x, y, z = g.V.T
    r, a = np.hypot(x, y) / .19, np.arctan2(y, x)
    vein = (np.abs(np.sin(a * 7 + 2.4 * np.sin(r * 9))) < .09 + .06 * r) * (r > .5)
    g.mix('#8c1c14', np.where(z > -.05, vein * .85, .7)).mix('#7a2a1a', smooth(.75, 1, r) * .5)
    front = z > 0
    g.mix('#e07a12', front * smooth(.56, .5, r)).mix('#ffd45a', front * smooth(.5, .2, r) * (np.sin(a * 24) * .25 + .75)).mix('#3a1206', front * smooth(.045, .0, np.abs(r - .53)))
    slit = np.hypot(x / .032, y / .085)
    g.mix('#050303', front * smooth(1.15, .9, slit))
    return g


def lid(k):
    g = grid([[(math.cos(b) * math.cos(e) * .205, k * math.sin(e) * .205, math.sin(b) * math.cos(e) * .205) for b in np.linspace(0, math.tau, 40, endpoint=False)] for e in np.linspace(0, 1.55, 12)], '#5b4438')
    if (g.normals() * g.V).sum(1).mean() < 0:
        g.F = g.F[:, ::-1]
    g.mix('#2e1d18', (np.sin(g.V[:, 1] * 130) * .5 + .5) ** 2 * .7)
    return [g, torus('#7a2a20', (0, 0, 0), .203, .008, seg=40, k=6)]


def build():
    model('six', body(), .75, .18)
    model('sixarmL', arm(-1), .6, .12)
    model('sixarmR', arm(1), .6, .12)
    model('sixlegL', leg(-1), .6, .12)
    model('sixlegR', leg(1), .6, .12)
    model('huntereye', eye(), 0)
    model('hunterlid', lid(1), .3, .1)
    model('hunterlid2', lid(-1), .3, .1)
