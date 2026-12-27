from lib import *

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
    P = '#3d4a4c'
    pole = tube(P, [(0, 0, 0), (0, 2, 0), (0, 4.6, 0), (.12, 5.5, 0), (.65, 5.95, 0), (1.35, 5.98, 0)], [.1, .085, .07, .06, .055, .05], 10, 26)
    noise(pole, '#7a4a34', .4, 1.0, 1.8, .7)
    return [pole, lathe(P, [(.0001, 0), (.27, 0), (.27, .1), (.2, .16), (.16, .42), (.12, .5), (.0001, .5)], 12), torus(P, (0, 1.1, 0), .1, .03, seg=12, k=5), box(P, (1.55, 5.95, 0), (.75, .13, .3), (0, 0, -.06), .4), box('#ffe9b8', (1.58, 5.88, 0), (.52, .04, .2), (0, 0, -.06), .3), box('#5b666a', (0, .75, .1), (.13, .26, .03), bev=.2, seg=1)]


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
    p += [box('#f0c23c', (0, 1.75, -43.5), (4.3, 3.7, .2), bev=.15), box('#39484c', (0, 1.65, -43.36), (3.6, 3.3, .22), bev=.12)] + [box('#22282a', (-1.7 + i * .68, 3.45, -43.37), (.3, .3, .03), (0, 0, .7), 0) for i in range(6)]
    p += [box('#4d5f64', (k * .9, y, -43.23), (1.5, .75, .08), bev=.25) for k in (-1, 1) for y in (.7, 1.65, 2.6)] + [torus('#c94a44', (0, 1.65, -43.14), .36, .05, (math.pi / 2, 0, 0), 20, 6), box('#c94a44', (0, 1.65, -43.14), (.66, .06, .05), bev=.2, seg=1), box('#c94a44', (0, 1.65, -43.14), (.06, .66, .05), bev=.2, seg=1)]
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
    p = [box('#b5b8b2', (0, .55, 0), (1.5, 1.0, 1.1), bev=.1), torus(DARK, (0, 1.07, 0), .38, .04, seg=18, k=5), cyl('#3a4446', (0, 1.05, 0), (.36, .03, .36), seg=16)]
    p += [box('#8a9698', (0, 1.08, 0), (.68, .02, .09), (0, a, 0), .1, 1) for a in (0, 1.05, 2.1)] + [box('#8b908b', (0, .25 + i * .13, .56), (1.2, .05, .02), bev=0) for i in range(6)]
    return p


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


def tree():
    """Dead street tree."""
    B = '#5c473a'
    rng = random.Random(4)
    p = [tube(B, [(0, 0, 0), (.06, 1, .02), (-.05, 2.1, .06), (.1, 3.2, 0)], [.26, .19, .16, .12], 9, 16)]
    for i in range(8):
        a, y = i * 2.4, 1.7 + i * .2
        L = 1.7 - i * .1
        d = np.array([math.cos(a), .75, math.sin(a)])
        s = np.array([0, y, 0])
        e = s + d * L
        mid = s + d * L * .5 + (0, -.12, 0)
        p.append(tube(B, [s, mid, e], [.09, .055, .015], 6, 9))
        for j in range(2):
            q = mid + (e - mid) * (.3 + .4 * j)
            v = np.array([rng.uniform(-1, 1), rng.uniform(.3, 1), rng.uniform(-1, 1)]) * .6
            p.append(tube(B, [q, q + v * .5 + (0, .04, 0), q + v], [.03, .02, .006], 5, 6))
    # roots spread over a bed of earth with a stone kerb, so it clearly grows out of the ground
    for i in range(7):
        a = i * math.tau / 7 + .3
        d = np.array([math.cos(a), 0, math.sin(a)])
        p.append(tube(B, [d * .08 + (0, .62, 0), d * .26 + (0, .2, 0), d * .62 + (0, .05, 0), d * .8 + (0, -.08, 0)], [.13, .12, .08, .03], 7, 9))
    p.append(cyl('#5a4636', (0, .035, 0), (.86, .09, .86), seg=16))
    p += [box('#b3a797', (sx * .9, .07, 0), (.14, .16, 1.94), bev=.2, seg=1) for sx in (-1, 1)]
    p += [box('#b3a797', (0, .07, sz * .9), (1.66, .16, .14), bev=.2, seg=1) for sz in (-1, 1)]
    p += [ell('#7f8a4e', (math.cos(a) * .6, .1, math.sin(a) * .6), (.22, .09, .16), (0, a, 0), 8, 5) for a in (.4, 2.0, 3.9)]
    return p


def grass():
    p = []
    rng = random.Random(9)
    for i in range(11):
        a, r = i * 2.4, .05 + .22 * math.sqrt(i / 11)
        h = rng.uniform(.45, .95)
        b = np.array([math.cos(a) * r, 0, math.sin(a) * r])
        d = np.array([math.cos(a), 0, math.sin(a)]) * rng.uniform(.12, .32)
        s = np.array([-d[2], 0, d[0]]) / np.linalg.norm(d) * .035
        m = b + d * .35 + (0, h * .6, 0)
        t = b + d + (0, h, 0)
        g = Geo([b - s, b + s, m + s * .8, m - s * .8, t], [(0, 1, 2, 3), (3, 2, 4), (1, 0, 3, 2), (2, 3, 4)], ('#6d8a4a', '#88a05c', '#5d7a42')[i % 3])
        g.shade(np.array([.55, .55, .9, .9, 1.15]))
        g = facet(g)
        p.append(g)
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
    R = '#c8402f'
    b = lathe(R, [(.0001, 0), (.25, 0), (.25, .08), (.17, .1), (.16, .55), (.21, .58), (.21, .64), (.17, .67), (.13, .78), (.05, .84), (.05, .9), (.0001, .9)], 18)
    return [b, cyl(R, (0, .42, 0), (.08, .54, .08), (0, 0, math.pi / 2), 10), cyl('#d8d2c2', (0, .42, .18), (.09, .1, .09), (math.pi / 2, 0, 0), 10), *[cyl('#d8d2c2', (k * .28, .42, 0), (.06, .05, .06), (0, 0, math.pi / 2), 8) for k in (-1, 1)]]


def bin_():
    b = gbox('#4d6b5c', (0, .7, 0), (1.9, 1.2, 1.1), .16)
    noise(b, '#7a4630', .5, 1.0, 1.8, .8)
    return [b, box('#33463d', (0, 1.36, -.04), (2.0, .1, 1.2), (.09, 0, 0), .3), *[box('#3f574b', (x, .7, .565), (.09, 1.1, .05), bev=.1, seg=1) for x in (-.6, 0, .6)], *[cyl(DARK, (x, .1, z), (.1, .08, .1), (0, 0, math.pi / 2), 8) for x in (-.75, .75) for z in (-.4, .4)], ell('#23282a', (.4, 1.45, .1), (.42, .3, .36), seg=10, rows=7), ell('#23282a', (1.35, .28, .2), (.36, .3, .34), seg=10, rows=7)]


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
    for n, f, ao, d in (('car', car, .65, .7), ('barrel', barrel, .5, .4), ('lamp', lamp, .4, .4), ('fountain', fountain, .65, 1.2), ('tower', tower, .5, 3), ('reactor', reactor, .6, 2), ('fence', fence, 0, 1), ('gatepost', gatepost, .5, .5), ('jersey', jersey, .5, .5), ('tank', tank, .6, 1), ('aircon', aircon, .5, .4), ('balcony', balcony, .4, .6), ('awning', awning, .55, .8), ('tree', tree, .4, .5), ('grass', grass, 0, 1), ('rubble', rubble, .6, .6), ('hydrant', hydrant, .5, .25), ('dumpster', bin_, .6, .6), ('crown', crown, .55, 1.2), ('banner', banner, .4, .8)):
        model(n, f(), ao, d)
    # lighter versions for phones
    for n, t in (('car', 2600), ('barrel', 500), ('fountain', 1500), ('tower', 2400), ('reactor', 5200), ('tree', 1300), ('dumpster', 900), ('lamp', 420), ('tank', 700), ('hydrant', 360), ('jersey', 150), ('awning', 420), ('balcony', 300), ('crown', 2600), ('banner', 420)):
        simpler(n, n + '2', t)
