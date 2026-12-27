from lib import *

W, D, PALE = '#bd7d4c', '#85502f', '#dba66c'


def grain(g, light=PALE, dark=D):
    x, y, z = g.V.T
    a = np.arctan2(x, z)
    t = np.sin(a * 17 + 1.6 * np.sin(y * 3.1) + 2 * np.sin(a * 3)) * .5 + .5
    g.mix(dark, t ** 5 * .55)
    g.mix(light, (1 - t) ** 6 * .45)
    return g


def body():
    n, m = 56, 44
    rings = []
    for y in np.concatenate([[.6, .605, .62, .65], np.linspace(.7, 2.36, m - 10), [2.42, 2.47, 2.5, 2.515, 2.52]]):
        t = (y - .6) / 1.92
        r = .5 + .035 * math.sin(t * 6) - .02 * t
        edge = min(1, (y - .6) / .05 + .9) if y < .65 else (1 - .22 * ((y - 2.36) / .16) ** 2 if y > 2.36 else 1)
        rings.append([(r * edge * (1 + .012 * math.sin(a * 17 + 1.6 * math.sin(y * 3.1) + 2 * math.sin(a * 3))) * math.sin(a), y, r * edge * (1 + .012 * math.sin(a * 17 + 1.6 * math.sin(y * 3.1) + 2 * math.sin(a * 3))) * math.cos(a)) for a in np.linspace(0, math.tau, n, endpoint=False)])
    log = grain(grid(rings, W))
    r = np.hypot(log.V[:, 0], log.V[:, 2])
    log.mix(PALE, (log.V[:, 1] > 2.47) * 1.)
    parts = [log]
    parts += [torus(D, (0, 2.522 - i * .001, 0), q, .012, (0, 0, 0), 28, 4, squash=.5) for i, q in enumerate((.1, .19, .28))]
    for y in (.92, 1.2):
        parts.append(torus(('#85502f', .8), (0, y, 0), .505 + .035 * math.sin((y - .6) / 1.92 * 6), .016, (.03, 0, .03), 32, 5))
    for k in (-1, 1):
        e = np.array([k * .2, 2.0, .4])
        parts += [ell('#ffffff', e, (.185, .215, .14), (0, k * .25, 0), 22, 14), ell('#6a3d1e', e + (k * .0, -.01, .1), (.1, .125, .065), (0, k * .15, 0), 16, 10), ell('#120c08', e + (-k * .005, -.01, .14), (.062, .085, .04), (0, k * .1, 0), 14, 8), ell('#ffffff', e + (k * .035, .05, .175), (.024, .03, .014), seg=8, rows=6)]
        parts.append(torus(W, e + (0, 0, .035), .185, .035, (math.pi / 2, 0, 0), 22, 6).tf())
        parts.append(tube('#4a2a17', [(k * .06, 2.2, .53), (k * .2, 2.3, .52), (k * .4, 2.37, .38)], [.03, .055, .025], 8, 10, squash=(1, .8)))
    parts.append(blend([ell(W, (0, 1.8, .52), (.085, .13, .1)), ell(W, (-.07, 1.73, .5), (.055, .05, .06)), ell(W, (.07, 1.73, .5), (.055, .05, .06)), ell(W, (0, 1.95, .47), (.05, .12, .06))], .016, 420, W, 4))
    # wide grin with square teeth
    ang = np.linspace(-.62, .62, 13)
    def face(a, y, out=0):
        return (math.sin(a) * (.5 + out), y + .11 * (a / .62) ** 2, math.cos(a) * (.5 + out))
    parts.append(tube('#3a120f', [face(a, 1.49, -.02) for a in ang], [.02] + [.1] * 11 + [.02], 10, 26, squash=(1, .45)) if False else grid([[face(a, 1.49 + .095 * math.sin(b) * math.cos(a / .62 * 1.45) ** .5, .01 + .012 * math.cos(b)) for b in np.linspace(0, math.tau, 12, endpoint=False)] for a in np.linspace(-.61, .61, 22)], '#3a120f'))
    for i in range(8):
        a = (i - 3.5) * .135
        h = .062 * math.cos(a / .62 * 1.2)
        for s in (1, -1):
            x, y, z = face(a, 1.49 + s * h * .62, .022)
            parts.append(box('#fff8e6', (x, y, z), (.062, h * 1.15, .035), (0, a, 0), .25, 1))
    lip = [face(a, 1.49 + .1 * math.cos(a / .62 * 1.45), .012) for a in ang]
    low = [face(a, 1.49 - .1 * math.cos(a / .62 * 1.45), .012) for a in ang]
    parts += [tube(D, lip, [.016] + [.024] * 11 + [.016], 6, 22), tube(D, low, [.016] + [.024] * 11 + [.016], 6, 22)]
    # broken twig, knots
    parts += [rod(D, (.3, 2.2, -.36), (.52, 2.5, -.55), .05, .035, 9), ell('#6f9a4a', (.57, 2.55, -.58), (.11, .02, .06), (.3, .5, .4), 10, 6)]
    for a, y in ((2.2, 1.7), (3.6, 1.1), (4.5, 2.0), (1.5, .95)):
        p = (math.sin(a) * .5, y, math.cos(a) * .5)
        parts += [torus(D, p, .06, .02, (math.pi / 2, a, 0), 14, 5), ell('#5f3720', p, (.045, .045, .03), (0, a, 0), 10, 6)]
    return parts


def leg():
    t = grain(tube(W, [(0, .06, 0), (0, -.14, .015), (0, -.3, .03), (0, -.48, 0)], [.13, .115, .1, .095], 12, 10))
    foot = blend([ell(W, (0, -.5, .1), (.17, .1, .28)), ell(W, (0, -.45, 0), (.12, .12, .13)), *[ell(W, (x, -.53, .34), (.055, .055, .09)) for x in (-.11, 0, .11)]], .022, 700, W, 3)
    foot.mix(D, smooth(-.54, -.6, foot.V[:, 1]))
    return [t, foot, torus(D, (0, -.28, .03), .1, .016, seg=14, k=5)]


def fist(c, flip=1):
    c = np.array(c, float)
    p = [ell(W, c, (.13, .12, .13))]
    for i in range(4):
        z = -.09 + i * .06
        p.append(tube(W, [c + (.1 * flip, .02, z), c + (.13 * flip, -.09, z), c + (0, -.15, z), c + (-.09 * flip, -.09, z)], [.04] * 4, 7, 8))
    p.append(tube(W, [c + (-.08 * flip, .02, -.03), c + (-.14 * flip, -.05, .04), c + (-.06 * flip, -.12, .1)], [.045] * 3, 7, 6))
    return blend(p, .02, 900, W, 2)


def arm(col=W):
    return grain(tube(W, [(0, .05, 0), (.03, -.2, -.03), (.03, -.42, -.02), (0, -.68, 0)], [.11, .1, .085, .08], 12, 12))


def bat():
    prof = [(.0001, -.42), (.12, -.42), (.15, -.38), (.12, -.33), (.075, -.28), (.07, .1), (.085, .5), (.13, 1.0), (.21, 1.6), (.29, 2.15), (.32, 2.6), (.31, 2.85), (.25, 2.98), (.12, 3.03), (.0001, 3.04)]
    b = lathe('#e2b273', spline(prof, 46), 26)
    a = np.arctan2(b.V[:, 0], b.V[:, 2])
    b.mix('#b87c42', (np.sin(a * 9 + np.sin(b.V[:, 1] * 2.2) * 1.5) * .5 + .5) ** 4 * .5)
    b.mix('#a33a35', smooth(-.3, -.26, b.V[:, 1]) * smooth(.52, .48, b.V[:, 1]))
    parts = [b]
    parts += [torus('#7c2a27', (0, y, 0), .078 + max(0, y) * .02, .012, (.25, 0, 0), 12, 4) for y in np.linspace(-.22, .44, 9)]
    parts += [torus('#a33a35', (0, y, 0), r, .02, seg=24, k=5) for y, r in ((2.3, .305), (2.42, .315))]
    for i in range(26):  # nails
        y, q = 1.55 + (i % 9) * .16, i * 2.4
        r = np.interp(y, [1.0, 1.6, 2.15, 2.6, 2.85], [.13, .21, .29, .32, .31])
        d = np.array([math.sin(q), 0, math.cos(q)])
        parts.append(rod('#9aa5a8', d * r * .9 + (0, y, 0), d * (r + .12) + (0, y, 0), .022, .006, 6, .05))
    parts.append(tube('#5b3a22', [(.2, 1.75, .1), (.24, 2.05, .12), (.27, 2.3, .06)], [.012] * 3, 5, 8))
    return join(parts).tf((0, -.78, 0), (math.pi / 2, 0, 0))


def build():
    model('tung', body(), .6, .35)
    model('tungleg', leg(), .55, .25)
    model('tungarm', [arm(), fist((0, -.76, 0))], .55, .25)
    model('tungbat', [arm(), fist((0, -.78, 0), -1), bat()], .55, .3)
