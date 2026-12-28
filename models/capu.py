from lib import *

CUP, INK, COFFEE, FOAM, STEEL, RED = '#ece4d6', '#1b1c20', '#5a3018', '#e2c39a', '#aab4ba', '#8e1f22'


def rad(y):
    return float(np.interp(y, [.72, .8, .95, 1.2, 1.5, 1.8, 1.98], [.3, .37, .45, .54, .6, .635, .65]))


def on(a, y, out=0.):
    r = rad(y) + out
    return (math.sin(a) * r, y, math.cos(a) * r)


def body():
    ys = [.72, .735, .76, .8, .87, .95, 1.07, 1.2, 1.35, 1.5, 1.65, 1.8, 1.92, 1.975]
    prof = [(.0001, .72), *[(rad(y), y) for y in ys], (.655, 1.99), (.645, 2.005), (.625, 2.0), (.612, 1.97), (.6, 1.9), (.59, 1.86), (.0001, 1.86)]
    cup = lathe(CUP, prof, 56)
    x, y, z = cup.V.T
    a = np.arctan2(x, z)
    drip = 1.93 - .2 * (np.sin(a * 5 + 1) * .5 + .5) ** 3 - .13 * (np.sin(a * 11 + 2) * .5 + .5) ** 4
    out = np.hypot(x, z) > .6
    cup.mix(COFFEE, smooth(-.01, .015, y - drip) * out * .85)
    parts = [cup, torus(CUP, (0, .735, 0), .29, .035, seg=40, k=8)]
    # foam with a skull drawn in it, and steam-soft bubbles at the edge
    top = grid([[(q * .6 * math.sin(b), 1.93 + .035 * (1 - q * q) + .007 * math.sin(b * 6 + q * 9), q * .6 * math.cos(b)) for b in np.linspace(0, math.tau, 40, endpoint=False)] for q in np.linspace(1, .02, 15)], FOAM)
    if top.normals()[:, 1].mean() < 0:
        top.F = top.F[:, ::-1]
    X, _, Z = top.V.T
    q = np.hypot(X, Z) / .6
    top.mix(COFFEE, smooth(.8, .97, q) * .9).mix('#a86c3c', (np.sin(np.arctan2(X, Z) * 3 + q * 13) * .5 + .5) ** 3 * .75)
    parts.append(top)
    rng = random.Random(4)
    for i in range(26):
        b, k = rng.uniform(0, math.tau), rng.uniform(.015, .036)
        parts.append(ell(FOAM, (math.sin(b) * .565, 1.94, math.cos(b) * .565), (k, k * .6, k), seg=8, rows=6))
    # handle
    parts.append(blend([tube(CUP, [(-.56, 1.72, -.18), (-.86, 1.72, -.3), (-.93, 1.42, -.33), (-.78, 1.15, -.27), (-.48, 1.1, -.17)], [.06, .062, .06, .058, .06], 12, 26)], .016, 900, CUP, 2))
    # ninja mask: a band of cloth with a slit, and the knot flying behind
    for lo, hi in ((1.13, 1.42), (1.66, 1.87)):
        n = 56
        rows = [[on(b, y, .012 + .014 * math.sin((y - lo) / (hi - lo) * math.pi) + .005 * math.sin(b * 9 + y * 40)) for b in np.linspace(0, math.tau, n, endpoint=False)] for y in np.linspace(lo, hi, 9)]
        band = grid(rows, INK, cap=False)
        band.mix('#34363d', (np.sin(band.V[:, 1] * 95 + 3 * np.sin(np.arctan2(band.V[:, 0], band.V[:, 2]) * 5)) * .5 + .5) ** 3 * .7)
        parts.append(band)
        parts += [tube(INK, [on(b, y, .016) for b in np.linspace(0, math.tau, 49)], [.016] * 49, 6, 96, round_ends=False) for y in (lo, hi)]
    # frown of cloth over the eyes
    for k in (-1, 1):
        parts.append(tube(INK, [on(k * .05, 1.575, .02), on(k * .3, 1.64, .03), on(k * .72, 1.72, .012)], [.04, .062, .03], 10, 16))
        e = np.array(on(k * .31, 1.535, -.03))
        r = (0, k * .31, -k * .16)
        parts += [ell('#e9e2d0', e, (.135, .07, .06), r, 22, 14), ell('#b3541e', e + np.array(on(k * .27, 0, 0)) * 0 + (-k * .015, -.004, .047), (.05, .052, .022), r, 16, 10), ell('#0c0a09', e + (-k * .015, -.004, .062), (.02, .045, .014), r, 12, 8), ell('#ffffff', e + (k * .008, .02, .072), (.01, .011, .005), seg=6, rows=5)]
        parts.append(tube('#6e4a34', [on(k * .12, 1.475, .012), on(k * .32, 1.452, .02), on(k * .5, 1.49, .008)], [.008, .016, .006], 6, 10))
    parts += [ell(INK, on(math.pi, 1.77, .05), (.09, .07, .06), seg=12, rows=8)]
    for k, l in ((-1, .62), (1, .5)):
        parts.append(tube(INK, [on(math.pi, 1.77, .05), (k * .12, 1.7, -.8), (k * .2, 1.55 + k * .05, -.8 - l * .5), (k * .24, 1.42 - k * .05, -.8 - l)], [.04, .06, .065, .045], 8, 18, squash=(1, .28)))
    # red belt, a chip in the rim, cracks and blood
    parts.append(tube(RED, [on(b, .985 + .01 * math.sin(b * 3), .02) for b in np.linspace(0, math.tau, 49)], [.05] * 49, 8, 96, squash=(.5, 1), round_ends=False))
    parts += [ell(RED, on(.35, .985, .05), (.07, .06, .045), seg=12, rows=8), *[tube(RED, [on(.35, .98, .05), on(.35 + k * .1, .86, .09), on(.35 + k * .22, .7, .13)], [.03, .042, .03], 8, 10, squash=(1, .3)) for k in (-1, 1)]]
    for b0, y0 in ((-1.15, 1.98), (1.9, 1.6), (2.7, 1.12)):
        b, y, pts = b0, y0, []
        for i in range(6):
            pts.append(on(b, y, .001))
            b += rng.uniform(-.07, .09)
            y -= rng.uniform(.03, .07)
        parts.append(tube('#4a3a2e', pts, [.006, .007, .006, .005, .004, .002], 5, 12))
    # scabbards crossed on the back
    for k in (-1, 1):
        parts += [rod('#15161a', (k * .62, .9, -.62), (-k * .5, 2.05, -.74), .045, .045, 12), torus('#b08a3c', (k * .42, 1.1, -.64), .05, .012, (1.57, 0, k * .77), 14, 5)]
    return parts


def leg():
    t = tube(INK, [(0, .08, 0), (0, -.12, .02), (0, -.3, .03), (0, -.46, .0), (0, -.6, -.01)], [.115, .13, .12, .085, .07], 14, 22)
    f = np.sin(t.V[:, 1] * 46 + 3 * np.sin(t.V[:, 0] * 17))
    t.V += t.normals() * (.007 * f)[:, None]
    wrap = [torus('#cfc6b4', (0, y, -.004), .078 + (y + .6) * .1, .013, (.12 * (-1) ** i, 0, .1), 18, 5) for i, y in enumerate((-.4, -.44, -.48, -.52, -.56))]
    foot = blend([ell(INK, (0, -.665, .07), (.085, .05, .16)), ell(INK, (0, -.63, -.01), (.075, .07, .08)), ell(INK, (-.03, -.68, .2), (.045, .038, .06)), ell(INK, (.045, -.68, .19), (.035, .038, .055))], .014, 700, INK, 2)
    return [t, wrap, foot, box('#c9a35c', (0, -.712, .07), (.17, .025, .36), bev=.4)]


def katana():
    """Hand at the origin, blade along +z with its slow curve and a polished edge."""
    n = 26
    rings = []
    for q in np.linspace(0, 1, n):
        z = .1 + q * 1.75
        y = .11 * q * q
        w = .043 * (1 - .15 * q) * (1 if q < .93 else (1 - q) / .07 * .95 + .05)
        rings.append([(0, y - w, z), (.011, y - w * .2, z), (.012, y + w * .75, z), (0, y + w, z), (-.012, y + w * .75, z), (-.011, y - w * .2, z)])
    b = grid(rings, STEEL)
    low = np.array([i % 6 == 0 for i in range(len(rings) * 6)])
    if len(b.V) >= len(low):
        m = np.zeros(len(b.V))
        m[:len(low)] = low
        b.mix('#f2f6f8', m)
    p = [facet(b), torus('#b08a3c', (0, 0, .09), .062, .014, (math.pi / 2, 0, 0), 20, 6), cyl('#2b2620', (0, 0, .088), (.058, .016, .058), (math.pi / 2, 0, 0), 18), rod('#23201d', (0, 0, -.3), (0, 0, .08), .029, .031, 12), cyl('#b08a3c', (0, 0, -.3), (.034, .03, .034), (math.pi / 2, 0, 0), 12)]
    p += [box('#7d1f22', (0, k * .012, z), (.066, .034, .018), (.0, 0, .78), .3, 1) for k in (-1, 1) for z in np.linspace(-.25, .04, 8)]
    return p


def arm(k):
    """Shoulder at the origin, arm hanging down and a little out, sword pointing forward."""
    up = tube(INK, [(0, .04, 0), (k * .07, -.14, .01), (k * .1, -.3, .03), (k * .1, -.42, .08)], [.085, .1, .085, .07], 13, 18)
    f = np.sin(up.V[:, 1] * 50 + 3 * np.sin(up.V[:, 2] * 20))
    up.V += up.normals() * (.006 * f)[:, None]
    c = np.array([k * .1, -.62, .2])
    fore = tube('#cfc6b4', [(k * .1, -.41, .075), (k * .1, -.5, .13), c + (0, .05, -.02)], [.058, .054, .045], 12, 12)
    fore.mix('#8d8474', (np.sin(fore.V[:, 1] * 120) * .5 + .5) ** 2 * .7)
    hand = [ell('#b98866', c, (.05, .055, .06))]
    hand += [tube('#b98866', [c + (k * .045, .03, z), c + (k * .055, -.03, z), c + (0, -.058, z), c + (-k * .045, -.02, z)], [.02] * 4, 7, 9) for z in (-.045, -.015, .015, .045)]
    return [up, fore, blend(hand, .009, 700, '#b98866', 1), *[q.tf(c) for q in flat_list(katana())]]


def build():
    model('capu', body(), .6, .2)
    model('capuleg', leg(), .5, .15)
    model('capuarmL', arm(1), .45, .1)
    model('capuarmR', arm(-1), .45, .1)
