from lib import *

b_ = lambda c, p, s: box(c, p, s, bev=.15, seg=1)
CONC, STEEL, DARK, GLASS = '#b9b3a6', '#8a9698', '#2b3234', '#20343d'


def noise(g, col, size, t0, t1, amount=.6):
    x, y, z = (g.V / size).T
    n = np.sin(x * 2.1 + 1.7 * np.sin(z * 1.3 + y)) + np.sin(y * 2.7 + 1.3 * np.sin(x * 1.9)) + np.sin(z * 2.3 + 1.9 * np.sin(y * 1.1 - x))
    return g.mix(col, smooth(t0, t1, n) * amount)


def gbox(col, c, s, step):
    """Box whose faces are fine grids, so stains and baked shadow have vertices to live on."""
    out = []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        nu, nv = (max(1, round(s[q] / step)) for q in (u, v))
        for sg in (-1, 1):
            rows = []
            for i in range(nu + 1):
                row = []
                for j in range(nv + 1):
                    q = [0, 0, 0]
                    q[ax], q[u], q[v] = sg * s[ax] / 2, (i / nu - .5) * s[u], (j / nv - .5) * s[v]
                    row.append(q)
                rows.append(row)
            g = grid(rows, col, cap=False, closed=False)
            if g.normals()[0][ax] * sg < 0:
                g.F = g.F[:, ::-1]
            out.append(g)
    return join(out).tf(c)


def car():
    """Abandoned hatchback, 4.4 long. T1 = paint."""
    def arch(c, r=.52, y=.42):
        return [(c + r * math.cos(a), max(.3, y + r * math.sin(a))) for a in np.linspace(math.pi, 0, 9)]
    low = [(-2.18, .42), *arch(-1.4), *arch(1.4), (2.16, .42), (2.2, .62), (2.12, .86), (1.6, .97), (.85, 1.03), (-1.75, 1.05), (-2.12, .98), (-2.2, .7)]
    b = blend([plate('T1', low, 1.96, .09, res=3)], .05, 2300, 'T1', 1)
    x, y, z = b.V.T
    b.V[:, 0] *= 1 - .1 * smooth(1.5, 2.25, np.abs(z)) - .05 * smooth(.75, 1.05, y)
    noise(b, '#7a4630', .42, 1.25, 1.9, .9)
    b.mix('#6b5a48', smooth(.62, .3, y) * .7)
    cab = [(-1.95, 1.0), (-1.72, 1.4), (-1.35, 1.66), (-.2, 1.7), (.35, 1.62), (1.05, 1.0)]
    c = blend([plate('T1', cab, 1.7, .08, res=3)], .05, 800, 'T1', 1)
    c.V[:, 0] *= 1 - .22 * smooth(1.0, 1.7, c.V[:, 1])
    noise(c, '#7a4630', .5, 1.4, 2.0, .9)
    p = [b, c]
    def wx(y):
        return .85 * (1 - .22 * smooth(1.0, 1.7, y)) + .004
    for k in (-1, 1):
        for w in ([(-1.62, 1.1), (-1.38, 1.42), (-1.2, 1.54), (-.62, 1.56), (-.62, 1.1)], [(-.52, 1.1), (-.52, 1.56), (-.2, 1.57), (.28, 1.5), (.78, 1.1)]):
            g = plate(GLASS, w, .02, .006)
            g.V[:, 0] += [k * wx(q) for q in g.V[:, 1]]
            p.append(g)
        p += [box(DARK, (k * .985, .9, -.35), (.02, .035, .2), bev=.3, seg=1), box('T1', (k * 1.02, 1.12, .72), (.17, .12, .1), bev=.35), box(('T1', .55), (k * .985, .72, .02), (.008, .5, .015), bev=0), box(('T1', .55), (k * .985, .72, -.95 if False else .92), (.008, .4, .015), bev=0)]
        p += [ell('#fff0c4', (k * .66, .77, 2.1), (.2, .11, .08), (0, k * .25, 0), 14, 8), torus(STEEL, (k * .66, .77, 2.12), .2, .02, (math.pi / 2, 0, 0), 16, 4, squash=1), box('#b5342f', (k * .74, .84, -2.17), (.26, .15, .06), bev=.3), box('#f0a53c', (k * .74, .74, -2.175), (.2, .05, .06), bev=.3)]
    def slab(z0, y0, z1, y1, w0, w1):
        d = np.array([0, z1 - z0, -(y1 - y0)])
        d = d / np.linalg.norm(d) * .012
        q = [(-w0, y0, z0), (w0, y0, z0), (w1, y1, z1), (-w1, y1, z1)]
        g = Geo([np.array(v) + d * (1 if z0 > z1 else -1) * -1 for v in q], [(0, 1, 2, 3)], GLASS)
        if g.normals()[0][2] * (1 if z0 > 0 else -1) < 0:
            g.F = g.F[:, ::-1]
        return g
    p += [slab(.99, 1.08, .42, 1.58, .7, .62), slab(-1.93, 1.08, -1.46, 1.6, .7, .62)]
    crack = [(-.25, 1.36, .69), (.05, 1.3, .755), (.2, 1.42, .62), (.1, 1.2, .87)]
    p += [rod('#c9dadb', np.array(a) + (0, .018, .018), np.array(b2) + (0, .018, .018), .007, seg=4) for a, b2 in ((crack[1], crack[0]), (crack[1], crack[2]), (crack[1], crack[3]))]
    p += [box(DARK, (0, .5, 2.17), (1.8, .24, .16), bev=.35), box('#5c6668', (0, .5, -2.17), (1.8, .24, .16), bev=.35), box(DARK, (0, .74, 2.155), (.78, .15, .05), bev=.2)] + [box(STEEL, (0, .7 + i * .04, 2.18), (.74, .012, .02), bev=0) for i in range(3)] + [box('#f1ead2', (0, .5, s * 2.26), (.44, .13, .015), bev=.2, seg=1) for s in (1, -1)]
    for z, s in ((1.4, 1), (-1.4, 1)):
        for k in (-1, 1):
            flat_t = .9 if (z > 0) == (k > 0) else 1
            p += [torus('#242122', (k * .86, .42 * flat_t, z), .3, .135, (0, 0, math.pi / 2), 16, 6), cyl(STEEL, (k * .9, .42 * flat_t, z), (.2, .16, .2), (0, 0, math.pi / 2), 16), cyl(DARK, (k * .985, .42 * flat_t, z), (.06, .02, .06), (0, 0, math.pi / 2), 8)]
            p += [cyl(DARK, (k * .982, .42 * flat_t + .13 * math.sin(a), z + .13 * math.cos(a)), (.032, .012, .032), (0, 0, math.pi / 2), 6) for a in np.arange(5) * math.tau / 5]
    p += [rod(DARK, (-.72, 1.62, -.3), (-.78, 2.1, -.75), .01, seg=4), box('#5f7d48', (.4, 1.02, 1.35), (.4, .04, .3), (0, .6, 0), .4)]
    return p


def barrel():
    prof = [(.0001, 0), (.42, 0), (.45, .02), (.45, .08), (.43, .1), (.43, .4), (.455, .43), (.43, .46), (.43, .84), (.455, .87), (.43, .9), (.43, 1.2), (.45, 1.22), (.45, 1.28), (.43, 1.3), (.41, 1.3), (.41, 1.24), (.0001, 1.24)]
    b = lathe('#d8b02f', prof, 26)
    b.mix('#2b3234', smooth(.5, .52, b.V[:, 1]) * smooth(.8, .78, b.V[:, 1]) * 0)
    noise(b, '#7a4630', .2, 1.2, 1.9, .8)
    b.mix('#5fd445', smooth(.0, .5, np.sin(np.arctan2(b.V[:, 0], b.V[:, 2]) * 5) * .5 + (b.V[:, 1] - 1.05)) * (np.hypot(b.V[:, 0], b.V[:, 2]) > .4) * .9)
    p = [b, cyl(DARK, (.2, 1.26, .1), (.06, .04, .06), seg=10)]
    lab = [ell('#1d2426', (0, .65, .425), (.17, .17, .02), seg=20, rows=8)]
    for i in range(3):
        a = i * math.tau / 3 + math.pi / 2
        lab.append(plate('#f0c23c', [(0, 0), (.125 * math.cos(a - .5), .125 * math.sin(a - .5)), (.135 * math.cos(a), .135 * math.sin(a)), (.125 * math.cos(a + .5), .125 * math.sin(a + .5))], .012, .003, r=(0, math.pi / 2, 0)).tf((0, .65, .447)))
    lab.append(ell('#1d2426', (0, .65, .452), (.03, .03, .01), seg=10, rows=6))
    return p + lab


def lamp():
    """Old street light: fluted foot, bracket arm, glass under a hood, posters and rust."""
    P = '#3d4a4c'
    pole = tube(P, [(0, .4, 0), (0, 2, 0), (0, 4.6, 0), (.12, 5.5, 0), (.65, 5.95, 0), (1.35, 5.98, 0)], [.085, .078, .066, .058, .052, .046], 10, 24)
    noise(pole, '#7a4a34', .4, 1.0, 1.8, .7)
    foot = lathe(P, [(.0001, 0), (.27, 0), (.27, .07), (.215, .11), (.19, .16), (.17, .5), (.15, .86), (.175, .9), (.175, .95), (.1, 1.0), (.0001, 1.0)], 16)
    noise(foot, '#7a4a34', .3, .7, 1.7, .8)
    p = [pole, foot, b_('#22292b', (0, .5, .165), (.13, .3, .02)), ell('#9aa3a4', (.045, .5, .178), (.01,) * 3, seg=6, rows=4)]
    p += [cyl('#59656b', (.22 * math.cos(a), .085, .22 * math.sin(a)), (.022, .035, .022), seg=6) for a in np.arange(4) * math.tau / 4 + .78]
    p += [torus(P, (0, y, 0), .083, .016, seg=12, k=5) for y in (1.5, 4.4)] + [rod(P, (.03, 5.05, 0), (.62, 5.86, 0), .02, seg=6)]
    # torn paper stuck round the pole
    p += [grid([[(.086 * math.sin(a), y + .02 * math.sin(a * 5), .086 * math.cos(a)) for a in np.linspace(c - 1, c + 1, 7)] for y in (y0, y0 + h)], k, cap=False, closed=False).tf() for c, y0, h, k in ((.2, 1.62, .34, '#d8cfb8'), (2.2, 1.7, .26, '#b9a58a'))]
    hood = plate('#4a5659', [(-.42, -.02), (-.38, .07), (.1, .1), (.42, .05), (.46, -.02)], .3, .03, r=(0, math.pi / 2, 0)).tf((1.62, 5.96, 0))
    return p + [hood, box('#ffe9b8', (1.6, 5.925, 0), (.6, .05, .2), (0, 0, 0), .45, 2), torus('#2b3234', (1.6, 5.94, 0), .1, .01, seg=8, k=4)]


def fountain():
    p = []
    basin = lathe(CONC, [(2.75, .12), (2.75, .55), (2.85, .68), (3.0, .74), (3.32, .74), (3.42, .66), (3.38, .54), (3.2, .46), (3.16, .2), (3.36, .12), (3.42, 0), (2.7, 0)], 44)
    noise(basin, '#6f8a5a', .9, .9, 1.9, .7)
    noise(basin, '#857a6c', .5, 1.0, 2.0, .5)
    p += [basin, cyl('#4d7774', (0, .4, 0), (2.8, .1, 2.8), seg=32, bev=.02)]
    col = lathe(CONC, [(.0001, .3), (.85, .3), (.85, .45), (.6, .58), (.42, .75), (.34, 1.1), (.36, 1.5), (.5, 1.75), (.6, 1.85), (.0001, 1.85)], 24)
    bowl = lathe(CONC, [(.0001, 0), (.35, .0), (.9, .1), (1.4, .3), (1.62, .5), (1.6, .58), (1.5, .56), (1.25, .38), (.7, .22), (.0001, .2)], 32).tf((.1, 1.8, 0), (.1, 0, .16))
    noise(bowl, '#6f8a5a', .6, .8, 1.8, .7)
    # broken shark statue on top
    top = [blend([ell(CONC, (0, 2.6, 0), (.26, .62, .28), (0, 0, .1)), ell(CONC, (.05, 3.05, .12), (.2, .28, .24), (.4, 0, 0)), fin(CONC, [((0, 2.8, -.2), (0, 2.45, -.24), .12, (1, 0, 0)), ((0, 2.75, -.62), (0, 2.6, -.6), .06, (1, 0, 0))]), ell(CONC, (0, 2.1, 0), (.34, .16, .34))], .05, 900, CONC, 3)]
    noise(top[0], '#6f8a5a', .4, .8, 1.8, .6)
    chunks = [box(CONC, (math.cos(a) * r, .13, math.sin(a) * r), (s, s * .7, s * .8), (a, a * 2, .3), .2) for a, r, s in ((.4, 3.9, .5), (.75, 4.25, .3), (3.6, 3.85, .42), (5.1, 4.0, .35))]
    moss = [ell('#5f7d48', (math.cos(a) * 3.2, .74, math.sin(a) * 3.2), (.35, .07, .22), (0, -a, 0), 10, 6) for a in (.9, 2.4, 4.1, 5.6)]
    return p + [col, bowl, top, chunks, moss]


def tower():
    """Cooling tower, 24 high."""
    prof = [(6.3, 2.2), (6.6, 2.0), (6.55, 2.5), (5.6, 6), (4.9, 10), (4.45, 14), (4.3, 17), (4.45, 20), (4.85, 23), (5.05, 24), (4.7, 24), (4.5, 22.5), (4.1, 18), (4.2, 14)]
    pts = spline([(a, b, 0) for a, b in prof[1:10]], 34)
    t = lathe('#c6c1b5', [(6.2, 2.05)] + [(q[0], q[1]) for q in pts] + [(4.75, 24.0), (4.55, 22.5), (4.15, 18)], 48)
    x, y, z = t.V.T
    a = np.arctan2(x, z)
    r = np.hypot(x, z)
    out = 1 + .012 * (np.cos(a * 32) > 0)
    t.V[:, [0, 2]] *= out[:, None]
    t.mix('#a19b8e', (np.cos(a * 32) < 0) * .22)
    streak = (np.sin(a * 23) + np.sin(a * 37 + 1) + np.sin(a * 11 + 2)) / 3
    t.mix('#6d675c', smooth(.15, .8, streak) * smooth(6, 24, y) * .75)
    t.mix('#6f8a5a', smooth(.0, .7, -streak) * smooth(9, 2, y) * .55)
    band = (smooth(22.4, 22.5, y) * smooth(24.1, 24, y) + smooth(18.2, 18.3, y) * smooth(19.9, 19.8, y)) * (r > 4.3)
    t.mix('#c94a44', band * .92)
    t.mix('#3a3d3c', ((y < 23.5) & (y > 17.5) & (r < 4.29)) * .0)
    legs = [rod('#a8a294', (6.7 * math.cos(q), 0, 6.7 * math.sin(q)), (6.4 * math.cos(q + s * .1), 2.3, 6.4 * math.sin(q + s * .1)), .13, seg=6) for q in np.arange(26) * math.tau / 26 for s in (-1, 1)]
    base = torus('#a8a294', (0, .1, 0), 6.75, .28, seg=48, k=6)
    ladder = [rod(STEEL, (s * .22, 2.4, 6.75), (s * .22, 6, 5.85), .035, seg=5) for s in (-1, 1)] + [rod(STEEL, (s * .22, 6, 5.85), (s * .22, 14, 4.65), .035, seg=5) for s in (-1, 1)] + [box(STEEL, (0, q, np.interp(q, [2.4, 6, 14], [6.75, 5.85, 4.65])), (.44, .035, .035), bev=0) for q in np.arange(2.7, 14, .45)]
    lamps = [ell('#ff4a3c', (5.0 * math.cos(q), 24.15, 5.0 * math.sin(q)), (.16, .2, .16), seg=8, rows=6) for q in np.arange(6) * math.tau / 6]
    return [t, legs, base, ladder, lamps]


def reactor():
    p = []
    hall = gbox('#a9a89c', (0, 2.6, -48), (13, 5.2, 9), .65)
    noise(hall, '#77756a', 1.8, .8, 2.0, .6)
    hall.mix('#6f6a5e', smooth(1.2, 0, hall.V[:, 1]) * .6)
    p.append(hall)
    p += [box('#8f8e83', (x, 2.6, -43.42), (.45, 5.2, .35), bev=.15) for x in (-6.2, -3.3, 3.3, 6.2)] + [box('#8f8e83', (0, 5.25, -48), (13.5, .4, 9.5), bev=.25)]
    dome = lathe('#d5d0c2', [(4.25, 5.3), (4.25, 7.7), (4.4, 7.8), (4.4, 8.05), (4.2, 8.15)] + [(4.2 * math.cos(a), 8.15 + 3.7 * math.sin(a)) for a in np.linspace(.05, math.pi / 2 - .01, 14)], 48).tf((0, 0, -48))
    a = np.arctan2(dome.V[:, 0], dome.V[:, 2] + 48)
    dome.mix('#a8a294', (np.abs(np.sin(a * 6)) < .12) * .6)
    noise(dome, '#8a857a', 1.2, .8, 1.9, .6)
    p += [dome, torus('#c94a44', (0, 7.92, -48), 4.42, .1, seg=48, k=6), cyl(STEEL, (0, 12.1, -48), (.1, 1.6, .1), seg=8), ell('#ff4a3c', (0, 13, -48), (.18, .2, .18), seg=8, rows=6)]
    # blast door
    p += [box('#d9ab30', (0, 1.75, -43.5), (4.3, 3.7, .2), bev=.15), box('#15191b', (0, 1.65, -43.42), (3.6, 3.3, .1), bev=0)]  # the moving leaves are added by the game
    for x in (-4.75, 4.75):
        p += [box(GLASS, (x, 3.4, -43.45), (1.9, 1.1, .12), bev=.12), box('#7dff9a', (x + .3, 3.35, -43.38), (.7, .6, .02), bev=0)] + [box('#8f8e83', (x - .62 + i * .62, 3.4, -43.37), (.07, 1.15, .06), bev=0) for i in range(3)]
        p += [box(STEEL, (x, .8, -43.1), (1.5, 1.2, .7), bev=.1)] + [box(DARK, (x, .5 + i * .16, -42.74), (1.2, .06, .02), bev=0) for i in range(5)]
    # chimney and pipes
    ch = lathe('#9b9c94', [(.62, 0), (.62, .4), (.5, .5), (.42, 13.6), (.5, 13.7), (.5, 14.2), (.38, 14.2), (.36, 13)], 20).tf((-10, 0, -49))
    ch.mix('#c94a44', ((ch.V[:, 1] > 11) & (ch.V[:, 1] < 14.3)) * .9)
    p += [ch] + [torus(STEEL, (-10, y, -49), .5, .05, seg=16, k=5) for y in (3, 6, 9)]
    for k in (-1, 1):
        for y, r in ((1.4, .42), (2.6, .26)):
            pipe = tube('#8f9a96', [(k * 6.3, y, -45), (k * 9, y, -45), (k * 13, y, -45), (k * 16.6, y, -45)], [r] * 4, 14, 18)
            noise(pipe, '#7a4a34', .7, .9, 1.8, .7)
            p.append(pipe)
            p += [torus('#6f7a78', (k * x, y, -45), r + .03, .07, (0, 0, math.pi / 2), 16, 6) for x in (7.6, 10.4, 13.2)]
        p += [box('#77756a', (k * x, .5, -45), (.3, 1.0, .8), bev=.1) for x in (8.4, 11.8, 15)]
        p += [torus('#c94a44', (k * 10.4, 2.15, -44.5), .3, .045, (math.pi / 2, 0, 0), 16, 5), rod('#6f7a78', (k * 10.4, 1.8, -45), (k * 10.4, 2.15, -44.5), .05, seg=6)]
    return p


def fence():
    """Chain-link panel, 4.3 wide, centred."""
    P = '#5d6b6c'
    p = [rod(P, (x, 0, 0), (x, 2.5, 0), .06, seg=7) for x in (-2.15, 0, 2.15)] + [rod(P, (-2.15, y, 0), (2.15, y, 0), .04, seg=6) for y in (.15, 2.35)]
    for s in (-1, 1):
        for i in range(-5, 11):
            a, b = np.array([-2.15 + i * .43, .15]), np.array([-2.15 + i * .43 + 2.2, 2.35])
            t0, t1 = max(0, (-2.15 - a[0]) / 2.2), min(1, (2.15 - a[0]) / 2.2)
            if t1 > t0:
                q0, q1 = a + (b - a) * t0, a + (b - a) * t1
                p.append(rod('#8a9698', (s * q0[0], q0[1], 0), (s * q1[0], q1[1], 0), .012, seg=3))
    wire = [(-2.15 + i * .1, 2.66 + .09 * math.sin(i * 1.3), .09 * math.cos(i * 1.3)) for i in range(44)]
    return p + [tube('#a9b3b4', wire, [.014] * 44, 3, 88, round_ends=False)] + [rod(P, (x, 2.45, 0), (x, 2.78, .0), .03, seg=5) for x in (-2.15, 0, 2.15)]


def gatepost():
    p = [box('#8f8e83', (0, .3, 0), (1.0, .6, 1.0), bev=.12)]
    b = gbox('#f0c23c', (0, 2.9, 0), (.62, 5.2, .62), .2)
    x, y, z = b.V.T
    b.mix('#22282a', (np.sin((y + x * .8 + z * .8) * 4.2) > .0) * smooth(1.9, 1.85, y))
    noise(b, '#7a4630', .5, 1.2, 1.9, .7)
    return p + [b, box(DARK, (0, 5.55, 0), (.8, .15, .8), bev=.2), ell('#ff8a3c', (0, 5.8, 0), (.2, .24, .2), seg=12, rows=8), box(DARK, (0, 3.6, .36), (.3, .42, .14), bev=.2), ell('#ff4a3c', (0, 3.7, .43), (.07, .07, .03), seg=8, rows=5)]


def jersey():
    """Concrete road barrier, 3 long along x. T1 = stripe."""
    pr = [(-.42, 0), (-.42, .1), (-.2, .42), (-.12, 1.15), (.12, 1.15), (.2, .42), (.42, .1), (.42, 0)]
    pr2 = []
    for q0, q1 in zip(pr, pr[1:] + pr[:1]):
        n = max(1, round(math.dist(q0, q1) / .22))
        pr2 += [(q0[0] + (q1[0] - q0[0]) * i / n, q0[1] + (q1[1] - q0[1]) * i / n) for i in range(n)]
    b = grid([[(x, y, z) for z, y in pr2] for x in np.linspace(-1.47, 1.47, 15)], CONC)
    b = facet(b)
    x, y, z = b.V.T
    b.mix('T1', (np.sin((x + y) * 5) > 0) * smooth(.62, .66, y) * smooth(1.08, 1.04, y) * .95)
    noise(b, '#7d766a', .5, .9, 1.9, .6)
    return [b] + [torus(STEEL, (x, 1.17, 0), .09, .02, (math.pi / 2, 0, 0), 10, 4) for x in (-.9, .9)]


def tank():
    """Rooftop water tank."""
    w = '#8a5a3c'
    t = lathe(w, [(.0001, 1.6), (1.5, 1.6), (1.55, 1.7), (1.55, 4.0), (1.62, 4.05), (1.6, 4.15), (.12, 5.0), (.0001, 5.05)], 30)
    a = np.arctan2(t.V[:, 0], t.V[:, 2])
    t.mix('#5d3b27', (np.sin(a * 15) > .4) * (t.V[:, 1] < 4) * .5).mix('#4a4440', smooth(4.0, 4.1, t.V[:, 1]) * .8)
    return [t] + [torus('#3a3432', (0, y, 0), 1.56, .035, seg=28, k=4) for y in (2.0, 2.8, 3.6)] + [rod('#4a4440', (x, 0, z), (x * .9, 1.6, z * .9), .09, seg=6) for x in (-1.1, 1.1) for z in (-1.1, 1.1)] + [rod('#4a4440', (x, .2, 1.05), (-x, 1.5, 1.05), .04, seg=5) for x in (-1.05, 1.05)]


def aircon():
    """Roof unit: louvred box, fan under a wire guard, pipes and stains."""
    c = gbox('#b5b8b2', (0, .55, 0), (1.5, .92, 1.1), .25)
    noise(c, '#7a5a44', .35, 1.0, 1.9, .7)
    c.mix('#6f6a5e', smooth(.6, .1, c.V[:, 1]) * .5)
    p = [c, *[box('#59605e', (x, .05, z), (.12, .1, .3), bev=.1, seg=1) for x in (-.6, .6) for z in (-.35, .35)], cyl('#1d2325', (0, 1.015, 0), (.4, .02, .4), seg=20), torus('#8a908c', (0, 1.03, 0), .41, .03, seg=22, k=5)]
    p += [box('#59656b', (.19 * math.cos(a), 1.03, .19 * math.sin(a)), (.34, .012, .13), (.35, -a, 0), .1, 1) for a in np.arange(4) * math.tau / 4]
    p += [torus('#9aa3a4', (0, 1.065, 0), r, .007, seg=16, k=3) for r in (.14, .24, .34)] + [rod('#9aa3a4', (-.4 * math.cos(a), 1.065, -.4 * math.sin(a)), (.4 * math.cos(a), 1.065, .4 * math.sin(a)), .007, seg=3) for a in (0, 1.05, 2.1)]
    p += [box('#7f8680', (0, .2 + i * .085, .56), (1.25, .055, .02), (.5, 0, 0), 0, 1) for i in range(9)]
    return p + [tube(k, [(.76, y, -.2), (.95, y, -.2), (1.0, .06, -.25), (1.05, .04, -.8)], [.03] * 4, 6, 10) for k, y in (('#a9632f', .4), ('#2b3032', .52))]


def balcony():
    """Rusty fire-escape landing for a 3.2 m storey; wall at z = 0."""
    R = '#5a4038'
    p = [box(R, (0, 0, .62), (3.0, .08, 1.2), bev=.1, seg=1)] + [rod(R, (x, 0, 1.18), (x, .95, 1.18), .022, seg=4) for x in np.linspace(-1.46, 1.46, 11)] + [rod(R, (-1.46, y, 1.18), (1.46, y, 1.18), .03, seg=5) for y in (.5, .95)]
    p += [rod(R, (k * 1.46, .95, 0), (k * 1.46, .95, 1.18), .03, seg=5) for k in (-1, 1)] + [rod(R, (k * 1.3, -.75, .02), (k * 1.3, -.04, 1.05), .035, seg=5) for k in (-1, 1)]
    p += [rod(R, (-1.1 + s, -3.2, .55), (.9 + s * .0, 0, .55), .03, seg=5) for s in (0,)] + [rod(R, (-1.1, -3.2, .95), (.9, 0, .95), .03, seg=5)] + [box(R, (-1.1 + 2 * t, -3.2 + 3.2 * t, .75), (.22, .03, .42), bev=0) for t in np.linspace(.06, .94, 11)]
    return p


def awning():
    """Shop front: awning, door and window; wall at z = 0. T1 = cloth."""
    rows = []
    for y, z in ((3.3, .02), (3.1, .55), (2.75, 1.15), (2.5, 1.2)):
        rows.append([(x, y - (.09 * abs(math.sin(x * math.pi * 1.25)) if y == 2.5 else 0), z) for x in np.linspace(-2.4, 2.4, 49)])
    c = grid(rows, 'T1', cap=False, closed=False)
    c.mix('#efe4cc', (np.sin(c.V[:, 0] * math.pi * 2.5 / 1) > 0) * 1.)
    d = c.copy()
    d.F = d.F[:, ::-1]
    d.V = d.V - (0, .02, .01)
    if np.mean(c.normals()[:, 1]) < 0:
        c.F, d.F = c.F[:, ::-1], d.F[:, ::-1]
    d.shade(.55)
    p = [c, d, box('#4a3a34', (-1.55, 1.15, .04), (1.15, 2.3, .12), bev=.1), box(GLASS, (-1.55, 1.5, .11), (.8, 1.1, .03), bev=0), ell('#d8b02f', (-1.15, 1.0, .14), (.05, .05, .05), seg=8, rows=6), box('#5a463c', (.65, 1.35, .04), (2.9, 1.8, .12), bev=.06), box(GLASS, (.65, 1.38, .11), (2.65, 1.5, .03), bev=0), box('#6b564a', (.65, .3, .08), (2.9, .5, .16), bev=.1)]
    p += [box('#8a6242', (.65, 1.0 + i * .42, .16), (2.7, .2, .05), (0, 0, (-.08, .06, -.03)[i]), .15, 1) for i in range(3)]
    return p


def tree(leaves=380, seg=1):
    """Street tree that survived: forked bark trunk, limbs that split twice, thin yellowing foliage, roots lifting the kerb."""
    B, D = '#6a5646', '#3f3128'
    rng = random.Random(4)
    V = lambda *q: np.array(q, float)
    trunk = tube(B, [(0, 0, 0), (.05, .7, .02), (-.04, 1.5, .05), (.05, 2.3, .02), (.02, 2.8, 0)], [.24, .175, .155, .14, .1], 10 if seg else 7, 13 if seg else 7)
    a = np.arctan2(trunk.V[:, 0], trunk.V[:, 2])
    y = trunk.V[:, 1]
    rib = np.sin(a * 6 + 1.6 * np.sin(y * 2.4)) * .6 + np.sin(a * 11 - y * 3) * .4
    trunk.V += trunk.normals() * (.014 * rib)[:, None]
    trunk.mix(D, smooth(.1, -.7, rib) * .75).mix('#7d8a5a', smooth(.3, 1, np.sin(a + 1)) * smooth(1.6, .2, y) * .4)
    p, tips = [trunk], []
    for i in range(7):
        an, h = i * 2.4, 1.75 + i * .16
        L = 1.75 - i * .09
        d = V(math.cos(an), .8 + .07 * i, math.sin(an))
        s = V(0, h, 0)
        mid, e = s + d * L * .5 + (0, -.1, 0), s + d * L
        p.append(tube(B, [s, mid, e], [.085, .052, .018], 5 if seg else 4, 6 if seg else 4))
        tips.append((e, .62))
        for j in range(2):
            q = mid + (e - mid) * (.15 + .5 * j)
            v = V(rng.uniform(-1, 1), rng.uniform(.3, 1), rng.uniform(-1, 1)) * .75
            if seg:
                p.append(tube(B, [q, q + v * .5 + (0, .05, 0), q + v], [.028, .018, .006], 4, 4))
            tips.append((q + v, .5))
    # leaves: small folded blades in loose clumps round the branch ends, lit from outside in
    c0, green = V(0, 3.1, 0), ('#5f7238', '#73823f', '#8a8a44', '#4d6233', '#9a8a42', '#6b7a3a')
    LV, LF, LC = [], [], []
    for i in range(leaves):
        c, r = tips[i % len(tips)]
        q = V(rng.gauss(0, 1), rng.gauss(0, .75), rng.gauss(0, 1)) * r * .55 + c
        out = (q - c0) / max(.3, np.linalg.norm(q - c0))
        u = V(rng.uniform(-1, 1), rng.uniform(-.8, .5), rng.uniform(-1, 1))
        u /= np.linalg.norm(u)
        w = np.cross(u, out + V(rng.uniform(-.6, .6), rng.uniform(-.2, .8), rng.uniform(-.6, .6)))
        w /= max(.2, np.linalg.norm(w))
        k = rng.uniform(.13, .22) * (1 if seg else 1.7)
        base = len(LV)
        LV += [q - u * k, q + w * k * .5, q + u * k, q - w * k * .5]
        LF += [(base, base + 1, base + 2, base + 3), (base + 3, base + 2, base + 1, base)]
        light = .62 + .5 * smooth(.2, 1.5, np.linalg.norm(q - c0)) * (.75 + .25 * out[1])
        LC += [np.array(rgb(green[rng.randrange(6)])) * light * m for m in (.8, 1, 1.1, 1)]
    g = Geo(LV, LF, '#ffffff')
    g.C[:] = np.clip(np.array(LC), 0, 1)
    for i in range(7 if seg else 4):
        an = i * math.tau / (7 if seg else 4) + .3
        d = V(math.cos(an), 0, math.sin(an))
        p.append(tube(B, [d * .08 + (0, .55, 0), d * .24 + (0, .18, 0), d * .58 + (0, .07, 0), d * .84 + (0, -.06, 0)], [.12, .11, .07, .03], 6 if seg else 4, 6 if seg else 4))
    # square bed: earth, stone kerb in four worn pieces, fallen leaves, weeds
    p.append(cyl('#4d3d30', (0, .03, 0), (.86, .09, .86), seg=14))
    for i in range(4):
        k = box('#a89d8e', (0, .06, .92), (1.86 - .06 * (i % 2), .17, .15), (.03 * (i - 1.5), .02 * (1.5 - i), .015 * (i - 1.5)), .18, 1 if not seg else 2)
        k.mix('#77705f', smooth(.08, -.02, k.V[:, 1]) * .7)
        p.append(k.tf((0, 0, 0), (0, i * math.pi / 2, 0)))
    if seg:
        for i in range(26):
            an, r, k = i * 2.4, .25 + .62 * math.sqrt(i / 26), .05 + .02 * (i % 3)
            q = V(math.cos(an) * r, .085, math.sin(an) * r)
            u, w = V(math.cos(i), .15, math.sin(i)) * k * 1.4, V(-math.sin(i), .1, math.cos(i)) * k * .8
            f = Geo([q - u, q + w, q + u, q - w], [(0, 1, 2, 3)], ('#8a6a35', '#a07a3a', '#6d5a30')[i % 3])
            if f.normals()[0][1] < 0:
                f.F = f.F[:, ::-1]
            p.append(f)
    return p, g


def treemodel(name, **k):
    """Shade the wood on its own, so the crown does not turn black."""
    wood, crown_ = tree(**k)
    g = join(wood)
    occlude(g, .5, .4)
    model(name, [g, crown_], 0)


def grass():
    """Tuft of weeds: bent blades of three lengths, two dry stalks with seed heads."""
    p = []
    rng = random.Random(9)
    for i in range(17):
        a, r = i * 2.4 + rng.uniform(-.3, .3), .03 + .2 * math.sqrt(i / 17)
        h = rng.uniform(.3, .8) * (1.15 - r)
        b = np.array([math.cos(a) * r, 0, math.sin(a) * r])
        d = np.array([math.cos(a), 0, math.sin(a)]) * rng.uniform(.12, .42)
        s = np.array([-d[2], 0, d[0]]) / np.linalg.norm(d) * .017
        m, t = b + d * .3 + (0, h * .65, 0), b + d + (0, h * rng.uniform(.8, 1.02), 0)
        g = Geo([b - s, b + s, m + s * .85, m - s * .85, t], [(0, 1, 2, 3), (3, 2, 4), (1, 0, 3, 2), (2, 3, 4)], ('#5f7440', '#7d8a4c', '#4f6638', '#a3965a')[i % 4])
        g.shade(np.array([.45, .45, .85, .85, 1.12]))
        p.append(facet(g))
    for x, z, h in ((.05, .03, .95), (-.06, .05, .8)):
        p += [rod('#9a8c58', (x, 0, z), (x * 2.6, h, z * 2.4), .006, .004, 3), rod('#b09a62', (x * 2.6, h - .02, z * 2.4), (x * 3, h + .13, z * 2.7), .018, .004, 4)]
    return p


def rubble():
    rng = random.Random(3)
    p = []
    for i in range(13):
        a, r = i * 2.4, .16 * i ** .75
        s = rng.uniform(.18, .5) * (1.2 - i * .05)
        k = box(('#a59a8b', '#8a7a6c', '#b98a72')[i % 3], (math.cos(a) * r, s * .3 + max(0, .3 - r * .3), math.sin(a) * r), (s, s * rng.uniform(.5, .8), s * rng.uniform(.6, 1)), (rng.uniform(-.5, .5), a, rng.uniform(-.4, .4)), .16, 1)
        k.flat = True
        p.append(k)
    return p + [tube('#7a4a34', [(.1, .2, 0), (.35, .75, .1), (.8, .95, .2)], [.018] * 3, 5, 8), tube('#7a4a34', [(-.2, .2, .1), (-.3, .8, .0), (-.25, 1.1, -.2)], [.018] * 3, 5, 8)]


def hydrant():
    R, S = '#b23a2b', '#b9b4a6'
    b = lathe(R, [(.0001, 0), (.24, 0), (.24, .05), (.2, .065), (.16, .08), (.15, .5), (.165, .53), (.21, .54), (.21, .575), (.19, .58), (.21, .585), (.21, .62), (.17, .63), (.165, .68), (.14, .76), (.09, .82), (.05, .835), (.05, .87), (.0001, .87)], 22)
    noise(b, '#6b4030', .16, .8, 1.8, .8)
    b.mix('#5a3a2c', smooth(.1, .0, b.V[:, 1]) * .6)
    p = [b, cyl(R, (0, .9, 0), (.032, .06, .032), seg=5)]
    p += [cyl('#59656b', (.185 * math.cos(a), .6, .185 * math.sin(a)), (.016, .11, .016), seg=5, bev=0) for a in np.arange(8) * math.tau / 8] + [cyl('#59656b', (.215 * math.cos(a), .06, .215 * math.sin(a)), (.018, .03, .018), seg=5, bev=0) for a in np.arange(6) * math.tau / 6]
    p += [cyl(R, (0, .38, .17), (.095, .1, .095), (math.pi / 2, 0, 0), 16), cyl(S, (0, .38, .235), (.105, .05, .105), (math.pi / 2, 0, 0), 16), cyl(S, (0, .38, .275), (.03, .04, .03), (math.pi / 2, 0, 0), 5)]
    for k in (-1, 1):
        p += [cyl(R, (k * .17, .4, 0), (.062, .1, .062), (0, 0, math.pi / 2), 14), cyl(S, (k * .23, .4, 0), (.07, .045, .07), (0, 0, math.pi / 2), 14), cyl(S, (k * .265, .4, 0), (.022, .035, .022), (0, 0, math.pi / 2), 5), tube('#59656b', [(k * .22, .33, .03), (k * .17, .26, .12), (k * .06, .3, .2)], [.008] * 3, 4, 7)]
    return p


def bin_():
    """Steel skip: ribbed sides, two dented lids, one propped open by bags and boxes."""
    C, L, D = '#47654f', '#2c3b34', '#7a4630'
    b = gbox(C, (0, .7, 0), (1.9, 1.1, 1.1), .19)
    y = b.V[:, 1]
    b.V[:, 2] *= 1 - .12 * smooth(1.0, .2, y)
    b.V[:, 2] += .018 * np.sin(b.V[:, 0] * 5) * np.sin(y * 6)
    noise(b, D, .4, .9, 1.8, .85)
    b.mix(D, smooth(.35, .15, y) * .6).mix('#2f4437', smooth(.2, .9, np.sin(b.V[:, 0] * 13)) * smooth(.4, 1.2, y) * .4)
    p = [b, *[box(C, (0, 1.25, s * .565), (1.98, .09, .07), bev=.2, seg=1) for s in (-1, 1)], *[box(C, (s * .965, 1.25, 0), (.07, .09, 1.1), bev=.2, seg=1) for s in (-1, 1)]]
    p += [box('#3d5846', (x, .74, s * .545), (.08, .95, .07), (s * .06, 0, 0), .15, 1) for x in (-.72, -.24, .24, .72) for s in (-1, 1)]
    p += [g for k in (-1, 1) for g in (box(DARK, (k * .985, .98, 0), (.09, .1, .7), bev=.15, seg=1), rod('#59656b', (k * 1.04, .98, -.3), (k * 1.04, .98, .3), .025, seg=7))]
    p += [box(L, (-.48, 1.33, 0), (.95, .035, 1.16), (0, 0, .02), .3, 2), box(L, (.48, 1.52, -.14), (.95, .035, 1.12), (.42, 0, 0), .3, 2)] + [box('#24312b', (-.48 + i * .28 - .28, 1.352, 0), (.05, .02, 1.0), bev=.2, seg=1) for i in range(3)]
    p += [g for x in (-.75, .75) for z in (-.38, .38) for g in (cyl('#17191a', (x, .1, z), (.1, .07, .1), (0, 0, math.pi / 2), 10), cyl('#8a9698', (x, .1, z), (.04, .08, .04), (0, 0, math.pi / 2), 6, bev=0), box(DARK, (x, .2, z), (.12, .05, .14), bev=.1, seg=1))]
    def bag(c, s, k):
        g = ell('#1e2224', (0, 0, 0), s, (0, k, 0), 11, 8)
        v = g.V
        g.V = v * (1 + .09 * np.sin(v[:, 0] * 19 + k) * np.sin(v[:, 2] * 17) + .06 * np.sin(v[:, 1] * 23 + v[:, 0] * 9))[:, None]
        g.mix('#4a5256', smooth(.4, 1, np.sin(v[:, 0] * 21 + v[:, 1] * 17)) * .4)
        return [g.tf(c), rod('#2a2f31', np.array(c) + (0, s[1] * .85, 0), np.array(c) + (.03, s[1] * 1.3, .02), .05, .09, 7)]
    return p + bag((.45, 1.3, .12), (.36, .24, .32), 1) + bag((1.3, .24, .16), (.33, .27, .31), 2) + bag((1.22, .2, -.42), (.27, .22, .26), 4) + [box('#a5825a', (-1.28, .2, .1), (.42, .4, .5), (0, .3, 0), .04, 1), box('#8d6c48', (-1.28, .405, .1), (.05, .006, .5), (0, .3, 0), 0, 1), box('#b08c62', (-1.2, .5, .12), (.3, .2, .34), (0, -.4, 0), .04, 1)]


def crown():
    """Giant golden crown the shark king sits on: 13 m wide, 7 m to the tips."""
    G, G2, R = '#e8b23a', '#a87419', '#a3243a'
    n = 72
    def ringr(y, r):
        return [(math.sin(a) * r, y, math.cos(a) * r) for a in np.linspace(0, math.tau, n, endpoint=False)]
    band = grid([ringr(y, r) for y, r in ((0, 5.6), (.0, 6.3), (.5, 6.35), (.62, 6.1), (2.3, 6.1), (2.42, 6.35), (2.9, 6.3), (2.9, 5.6), (2.9, 5.5))], G)
    band.mix(G2, smooth(.25, .9, np.sin(np.arctan2(band.V[:, 0], band.V[:, 2]) * 24) * np.sin(band.V[:, 1] * 6)) * .5)
    cushion = ell(R, (0, 2.55, 0), (5.6, 1.15, 5.6), seg=40, rows=16)
    cushion.mix('#5f1020', smooth(.5, 1, np.sin(np.arctan2(cushion.V[:, 0], cushion.V[:, 2]) * 8)) * .6)
    p = [band, cushion]
    for i in range(10):
        a = i / 10 * math.tau
        d = np.array([math.sin(a), 0, math.cos(a)])
        t = plate(G, [(-1.7, 0), (-.95, 1.2), (-.3, 2.2), (0, 3.7), (.3, 2.2), (.95, 1.2), (1.7, 0)], .36, .1)
        p += [t.tf(d * 6.0 + (0, 2.8, 0), (0, a + math.pi / 2, 0)), ell('#ffe08a', d * 6.0 + (0, 6.75, 0), (.42, .42, .42), seg=16, rows=12), ell(('#e8384f', '#3fd0e8', '#5fd06a')[i % 3], d * 6.22 + (0, 1.45, 0), (.62, .72, .62), seg=14, rows=10), torus(G2, d * 6.16 + (0, 1.45, 0), .72, .1, (math.pi / 2, 0, 0), 20, 6).tf()]
        b = (i + .5) / 10 * math.tau
        p.append(ell('#fff4e2', (math.sin(b) * 6.2, 1.45, math.cos(b) * 6.2), (.24,) * 3, seg=12, rows=8))
    return p


def banner():
    """War banner of the shark base."""
    rows = [[(x, 6.4 - t * 3.6 - (.5 * (1 - abs(x) / 1.1) if t == 1 else 0) * -1, .12 * math.sin(t * 5 + x * 2)) for x in np.linspace(-1.1, 1.1, 9)] for t in np.linspace(0, 1, 9)]
    c = grid(rows, '#2467c9', cap=False, closed=False)
    q = np.abs(c.V[:, 0])
    c.mix('#e8b23a', smooth(.86, .96, q))
    d = c.copy()
    d.F = d.F[:, ::-1]
    fin_ = plate('#ffffff', [(-.6, 4.2), (-.1, 5.6), (.25, 5.75), (.2, 5.0), (.6, 4.2)], .2, .01, r=(0, math.pi / 2, 0))
    return [c, d, fin_, rod('#4a3a34', (0, 0, -.1), (0, 7, -.1), .1, .08, 10), rod('#4a3a34', (-1.3, 6.45, -.05), (1.3, 6.45, -.05), .06, seg=8), ell('#e8b23a', (0, 7.1, -.1), (.2, .28, .2), seg=12, rows=8), box('#5d504c', (0, .15, -.1), (.9, .3, .9), bev=.2)]


def build():
    for n, f, ao, d in (('car', car, .65, .7), ('barrel', barrel, .5, .4), ('lamp', lamp, .4, .4), ('fountain', fountain, .65, 1.2), ('tower', tower, .5, 3), ('reactor', reactor, .6, 2), ('fence', fence, 0, 1), ('gatepost', gatepost, .5, .5), ('jersey', jersey, .5, .5), ('tank', tank, .6, 1), ('aircon', aircon, .5, .4), ('balcony', balcony, .4, .6), ('awning', awning, .55, .8), ('grass', grass, 0, 1), ('rubble', rubble, .6, .6), ('hydrant', hydrant, .5, .25), ('dumpster', bin_, .6, .6), ('crown', crown, .55, 1.2), ('banner', banner, .4, .8)):
        model(n, f(), ao, d)
    treemodel('tree')
    treemodel('tree2', leaves=170, seg=0)
    # lighter versions for phones and for far away
    for n, t in (('car', 2600), ('barrel', 500), ('fountain', 1500), ('tower', 2400), ('reactor', 5200), ('dumpster', 900), ('lamp', 420), ('tank', 700), ('hydrant', 360), ('jersey', 150), ('awning', 420), ('balcony', 300), ('crown', 2600), ('banner', 420), ('aircon', 420), ('rubble', 240)):
        simpler(n, n + '2', t)
