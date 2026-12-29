from lib import *

BELLY, MOUTH = '#f4eee2', '#7c1f33'


def eyeball(c, d, r):
    """One fine ball, its rings run round the pupil: dark white, a fibrous amber iris with a dark rim, and a slit."""
    t = np.concatenate([np.linspace(.001, .8, 30), np.linspace(.9, math.pi - .01, 12)])
    g = lathe('#1a1c1f', [(max(1e-4, math.sin(a)), math.cos(a)) for a in t], 64)
    x, y, z = g.V.T
    a, b = np.arccos(np.clip(y, -1, 1)), np.arctan2(x, z)
    g.mix('#6b6250', smooth(1.25, .8, a) * .8)
    f = .5 + .5 * np.sin(b * 23 + 2 * np.sin(b * 7))
    g.mix('#b9822b', smooth(.72, .66, a)).mix('#5e3a12', smooth(.4, 1, f) * smooth(.12, .3, a) * smooth(.7, .6, a) * .6).mix('#e0b456', smooth(.36, .2, a) * .5)
    g.mix('#0d0b0a', smooth(.55, .68, a) * smooth(.8, .7, a) * .85)
    g.mix('#050607', smooth(1.12, .9, np.hypot(x / .13, z / .5)) * (y > 0))
    g.V *= r
    f3 = np.asarray(d) / np.linalg.norm(d)
    u = np.array([0, 1., 0]) - f3 * f3[1]
    u /= np.linalg.norm(u)
    g.V = g.V @ np.array([np.cross(f3, u), f3, u]) + np.asarray(c)
    a0, b0, c0 = (g.V[g.F[:, i]] - c for i in range(3))
    if np.einsum('ij,ij->i', a0, np.cross(b0, c0)).sum() < 0:
        g.F = g.F[:, ::-1]
    return g


def shoe(main, dark, swoosh=True, sole='#ffffff'):
    """Sneaker for a leg whose ankle is at y = -.93; the sole touches y = -1.38."""
    def ring(z, w, y0, y1, p=2.6, k=14):
        out = []
        for a in np.linspace(0, math.tau, k, endpoint=False):
            c, s = math.cos(a), math.sin(a)
            out.append((w * abs(c) ** (2 / p) * np.sign(c), (y0 + y1) / 2 + (y1 - y0) / 2 * abs(s) ** (2 / p) * np.sign(s), z))
        return out
    spec = [(-.37, .05, -1.2, -1.0), (-.345, .13, -1.29, -.88), (-.26, .175, -1.3, -.8), (-.12, .185, -1.3, -.78), (0, .18, -1.3, -.84), (.12, .182, -1.3, -.93), (.26, .195, -1.3, -1.02), (.4, .2, -1.3, -1.08), (.5, .18, -1.3, -1.12), (.57, .12, -1.28, -1.17), (.6, .04, -1.25, -1.2)]
    upper = grid([ring(*q) for q in spec], main)
    def paint(g):
        g.paint(main)
        x, y, z = g.V.T
        g.mix(dark, smooth(-.24, -.3, z) * .9)                        # heel counter
        g.mix(dark, smooth(.36, .42, z) * smooth(-1.17, -1.21, y))     # toe guard
    upper.paint(paint)
    out = []
    for y, h, k, c in ((-1.3, .11, 1.1, sole), (-1.365, .05, 1.12, dark)):
        pts = [(z * 1.04 + .0, w * k) for z, w, *_ in spec]
        ringp = [(w, z) for z, w in pts] + [(-w, z) for z, w in pts[::-1]]
        rs = []
        for dy, q in ((-h / 2, .94), (-h / 2 + .015, 1), (h / 2 - .015, 1), (h / 2, .95)):
            rs.append([(a * q, y + dy, b * q) for a, b in ringp])
        out.append(grid(rs, c))
    tongue = tube(sole, [(0, -.98, .17), (0, -.86, .1), (0, -.74, .06)], [.085, .09, .07], 8, 6, squash=(1, .35))
    collar = torus(dark, (0, -.79, -.13), .135, .035, (.12, 0, 0), 14, 5)
    laces = [tube(sole, [(-.11, y - .012, z), (0, y + .028, z + .01), (.11, y - .012, z)], [.017] * 3, 4, 4, round_ends=False) for y, z in ((-.9, .1), (-.95, .17), (-.995, .24), (-1.03, .31))]
    out += [upper, tongue, collar, laces]
    if swoosh:
        s = [(-.3, .02), (-.33, -.05), (-.3, -.12), (-.2, -.135), (-.05, -.09), (.36, .12), (0, .0), (-.14, -.035), (-.21, -.03), (-.23, .005)]
        for k in (-1, 1):
            out.append(plate('#ffffff', [(z * .78 + .03, y * .8 - 1.08) for z, y in s], .03, .008, (k * .186, 0, 0), res=1))
    return out


def machine_gun(detail=True):
    """Gun carried by the sharks. Origin at the receiver, barrel along +z."""
    K, S, L = '#2b3237', '#4b565c', '#1b2023'
    p = [plate(K, [(-.55, -.12), (-.55, .1), (-.42, .16), (.42, .16), (.55, .1), (.55, -.1), (.3, -.15), (-.3, -.15)], .24, .03),
         box(S, (0, .18, .02), (.14, .07, .8), bev=.25), rod(S, (0, .03, .5), (0, .03, 1.02), .085), rod(L, (0, .03, 1), (0, .03, 1.42), .045),
         rod(L, (0, .03, 1.36), (0, .03, 1.56), .085, .075), box('#8a6d3a', (0, -.36, .1), (.17, .46, .28), (.18, 0, 0), .12), box('#6d5530', (0, -.58, .06), (.185, .07, .3), (.18, 0, 0), .2)]
    if detail:
        p += [torus(L, (0, .03, z), .088, .018, (math.pi / 2, 0, 0), 10, 4) for z in (.62, .76, .9)]
        p += [box(L, (0, .27, -.2), (.08, .1, .2), bev=.2), box(L, (0, .25, .36), (.03, .1, .05), bev=.2), box(K, (0, -.02, -.72), (.12, .2, .36), bev=.2), box(L, (0, -.24, -.24), (.09, .24, .12), (.35, 0, 0), .25)]
        p += [box('#d9a441', (.13, .06 - i * .035, .1 - i * .01), (.05, .025, .15), (0, 0, -.3 * i / 5), .3, 1) for i in range(6)]
        p += [cyl(S, (.125, y, z), (.022, .02, .022), (0, 0, math.pi / 2), 6) for y, z in ((.05, -.4), (-.06, -.4), (.05, .38))]
    return p


def tooth(p, tip, side, w):
    """Flat triangular shark tooth."""
    d = tip - p
    out = np.cross(side, d)
    out /= np.linalg.norm(out)
    rings = [[p + d * t + side * w * k * math.cos(a) + out * w * .3 * k * math.sin(a) for a in np.linspace(0, math.tau, 6, endpoint=False)] for t, k in ((-.15, 1), (.35, .72), (1, .06))]
    g = grid(rings, '#f6f1df')
    q = [g.V[g.F[:, i]] - g.V.mean(0) for i in range(3)]
    if np.einsum('ij,ij->i', q[0], np.cross(q[1], q[2])).sum() < 0:
        g.F = g.F[:, ::-1]
    return g.mix('#b9a27a', smooth(.3, 0, (g.V - p) @ d / (d @ d)) * .6)


def shark():
    # torso: rings along z with separate upper and lower heights
    spec = [(-2.75, .1, .12, .12, .1), (-2.35, .19, .2, .2, .08), (-1.8, .36, .38, .36, .05), (-1.1, .64, .66, .6, .02), (-.4, .86, .86, .8, 0), (.35, .97, .95, .93, 0), (1.0, .97, .97, .95, .02), (1.55, .88, .86, .86, .05), (2.05, .75, .66, .66, .1), (2.5, .58, .44, .48, .15), (2.9, .36, .25, .32, .2), (3.16, .12, .08, .13, .22)]
    sp = spline([np.array(q) for q in spec], 40)
    rings = []
    for z, w, u, d, y in sp:
        rings.append([(max(.02, w) * math.cos(a), y + (u if math.sin(a) > 0 else d) * math.sin(a), z) for a in np.linspace(0, math.tau, 32, endpoint=False)])
    body = grid(rings, BELLY)
    jaw = ell(BELLY, (0, -.8, 1.35), (.74, .34, 1.12), (.2, 0, 0), 24, 16)
    dorsal = fin('T1', [((0, .7, .75), (0, .72, -.75), .3, (1, 0, 0)), ((0, 1.1, .42), (0, 1.05, -.66), .22, (1, 0, 0)), ((0, 1.6, .02), (0, 1.5, -.66), .15, (1, 0, 0)), ((0, 2.05, -.42), (0, 1.95, -.74), .09, (1, 0, 0)), ((0, 2.2, -.66), (0, 2.16, -.78), .05, (1, 0, 0))])
    def pec(k):
        n = (0, 1, .1)
        return fin('T1', [((k * .7, -.3, .75), (k * .7, -.34, -.2), .26, n), ((k * 1.15, -.42, .55), (k * 1.1, -.45, -.3), .19, n), ((k * 1.6, -.62, .12), (k * 1.5, -.64, -.48), .13, n), ((k * 1.95, -.84, -.38), (k * 1.86, -.85, -.68), .07, n), ((k * 2.05, -.93, -.62), (k * 2.01, -.93, -.72), .04, n)])
    tail = [fin('T1', [((0, -.02, -2.2), (0, .2, -2.75), .24, (1, 0, 0)), ((0, .5, -2.62), (0, .5, -3.05), .17, (1, 0, 0)), ((0, 1.05, -3.02), (0, .98, -3.38), .11, (1, 0, 0)), ((0, 1.55, -3.45), (0, 1.48, -3.62), .05, (1, 0, 0))]),
            fin('T1', [((0, .2, -2.2), (0, 0, -2.75), .24, (1, 0, 0)), ((0, -.35, -2.6), (0, -.3, -2.95), .16, (1, 0, 0)), ((0, -.8, -2.92), (0, -.74, -3.14), .07, (1, 0, 0))]),
            fin('T1', [((0, -.35, -1.2), (0, -.3, -1.6), .14, (1, 0, 0)), ((0, -.72, -1.55), (0, -.68, -1.8), .06, (1, 0, 0))])]
    cc, cs, cr = np.array([0, -.33, 1.72]), np.array([.7, .41, 1.2]), .12
    rot = np.array(Euler((cr, 0, 0)).to_matrix())
    cutter = ell(MOUTH, cc, cs, (cr, 0, 0), 32, 20)

    def paint(g):
        x, y, z = g.V.T
        g.paint(BELLY)
        line = -.2 + .16 * np.sin(z * 1.3 + .6) + .3 * smooth(1.3, 2.9, z) + .2 * smooth(-1.5, -2.6, z)
        g.mix('T1', smooth(line - .07, line + .07, y))
        g.mix(('T1', 1), smooth(.95, 1.1, np.abs(x)))
        g.mix(('T1', 1), smooth(-2.3, -2.55, z))
        g.mix('T2', smooth(.55, 1.2, y) * .75)                              # darker back
        g.mix('T2', smooth(1.35, 1.95, np.abs(x)) * .9)
        g.mix('T2', smooth(-2.7, -3.3, z) * .9)
        # mottled hide, lateral line, scars and pores on the snout
        n = np.sin(x * 9 + 2 * np.sin(z * 6)) + np.sin(z * 11 + 3 * np.sin(y * 7)) + np.sin(y * 13 + z * 5)
        g.mix(('T2', .8), smooth(.4, 2.4, n) * .4 * (y > line))
        g.mix(('T1', .6), smooth(.8, 2.6, n) * .22 * (y < line))
        g.mix(('T2', .6), smooth(.05, .02, np.abs(y - line - .22)) * (z < 1.1) * .6)
        for sx, z0, y0, L, sl in ((1, 1.95, .28, .34, .5), (1, 1.8, .2, .3, .5), (-1, .1, .45, .5, -.35), (-1, -.15, .4, .42, -.35), (1, -1.0, .3, .4, .2)):
            u = z - z0
            g.mix('#c9a7a2', smooth(.045, .02, np.abs(y - y0 - u * sl)) * (np.abs(u) < L) * (x * sx > 0) * .5)
        q = (g.V - cc) @ rot / cs
        inside = np.linalg.norm(q, axis=1)
        m = (inside < 1.012) & (z > .6)
        g.mix(MOUTH, m * 1.)
        g.mix('#3c0c18', m * smooth(1.75, .9, z))
    brow = [ell(BELLY, (k * .55, .5, 1.72), (.26, .15, .4), (.12, k * .25, k * -.35), 14, 10) for k in (-1, 1)]
    sockets = [ell(BELLY, (k * .83, .36, 1.8), (.15, .15, .17), seg=14, rows=10) for k in (-1, 1)]
    nose = [ell(BELLY, (k * .3, .02, 2.96), (.05, .035, .09), (0, k * .7, 0), 10, 6) for k in (-1, 1)]
    gills = [ell(BELLY, (k * 1.0, .0, .98 - i * .17), (.09, .4 - i * .025, .024), (.18, 0, 0), 12, 8) for k in (-1, 1) for i in range(5)]
    skin = blend([body, jaw, *brow], .034, 8200, paint, 3, [cutter, *sockets, *nose, *gills])
    for q in (*gills, *nose):
        c0 = q.V.mean(0)
        near = np.linalg.norm((skin.V - c0) / np.maximum(np.ptp(q.V, axis=0) * .56, .03), axis=1)
        skin.mix('#2a1f28', smooth(1.12, .92, near) * .8)
    fins = join([dorsal, pec(1), pec(-1), tail])
    fx, fy, fz = np.abs(fins.V[:, 0]), fins.V[:, 1], fins.V[:, 2]
    fins.mix('T2', np.maximum.reduce([smooth(.95, 1.9, fy), smooth(1.1, 1.95, fx), smooth(-2.75, -3.3, fz)]) * .95)

    def at(a, f, up, sink=0):
        """Point on the mouth wall: a = angle around the front, f = distance from the centre line."""
        q = np.array([math.sin(a) * f, (1 if up else -1) * math.sqrt(1 - f * f), math.cos(a) * f])
        return cc + rot @ (q * cs * (1 + sink))
    parts = [skin, fins]
    for up in (True, False):
        gum = [at(a, .9 - (.16 * math.exp(-(a / .34) ** 2) if up else 0), up, -.01) for a in np.linspace(-1.75, 1.75, 21)]
        parts.append(tube('#a8454f', gum, [.03] + [.06] * 19 + [.03], 6, 24))
        for row, (n, f, size) in enumerate(((11, .9, 1), (9, .8, .72))):
            for i in range(-n, n + 1):
                a = i * 1.66 / n
                p = at(a, f, up, .02)
                h = (.25 if up else .21) * size * (1 - .4 * abs(i) / n) * (1.12 if i % 2 else .92)
                tip = p + rot @ np.array([-math.sin(a) * .06, -h if up else h, -math.cos(a) * .06])
                parts.append(tooth(p, tip, rot @ np.array([math.cos(a), 0, -math.sin(a)]), .068 * size))
    tongue = tube('#b9626c', [(0, -.6, 1.15), (0, -.6, 1.7), (0, -.62, 2.2), (0, -.68, 2.55)], [.3, .33, .3, .2], 14, 14, squash=(1, .34))
    tongue.mix('#8e3f4c', smooth(.05, 0, np.abs(tongue.V[:, 0])) * (tongue.V[:, 1] > -.56))
    parts.append(tongue)
    for k in (-1, 1):
        e = np.array([k * .75, .36, 1.8])
        d = np.array([k * .86, .06, .42])
        d /= np.linalg.norm(d)
        parts += [eyeball(e, d, .152), ell('#ffffff', e + d * .146 + np.array([0, .04, .015]), (.009, .01, .009), seg=7, rows=5)]
        lid = ell(('T2', .75), (0, 0, 0), (.172, .172, .172), seg=30, rows=22)
        lid.F = lid.F[(lid.V[lid.F].mean(1) @ np.array([0, .95, -.3])) > .06]
        parts.append(lid.tf(e, (.15, k * .5, k * .3)))
        g = join(machine_gun()).tf((k * 1.22, .06, .42), s=(k, 1, 1))
        parts += [g, box('#39434a', (k * 1.02, .04, .34), (.32, .13, .34), bev=.2), torus('#39434a', (k * .985, .04, .34), .2, .035, (0, 0, math.pi / 2), 16, 6)]
    # ammo straps over the back
    for z, w in ((.34, 1.0),):
        pts = [(math.cos(a) * w * .985, math.sin(a) * .975, z) for a in np.linspace(.08, math.pi - .08, 15)]
        parts.append(tube('#4a3a2a', pts, [.05] * 15, 6, 22, squash=(1.9, .5)))
        parts += [box('#e0ad48', (math.cos(a) * 1.035, math.sin(a) * 1.02, z), (.055, .055, .2), (0, 0, a), .3, 1) for a in np.linspace(.3, math.pi - .3, 14)]
    return parts


def leg():
    """One of the three legs: hip at the origin."""
    skin = blend([tube('T1', [(0, .14, 0), (0, -.2, .03), (0, -.45, .05), (0, -.7, -.03), (0, -.97, -.06)], [.2, .19, .125, .115, .085], 14, 12), ell('T1', (.07, -.13, .1), (.12, .24, .11)), ell('T1', (-.07, -.13, .1), (.12, .24, .11)), ell('T1', (0, -.12, -.1), (.14, .24, .1)), ell('T1', (.055, -.62, -.09), (.075, .17, .085)), ell('T1', (-.055, -.6, -.09), (.075, .18, .085)), ell('T1', (0, -.44, .14), (.08, .09, .06))], .02, 900, 'T1', 2)
    x, y, z = skin.V.T
    skin.mix('T2', smooth(-.05, .1, y) * .5).mix(('T2', .85), smooth(.6, 2, np.sin(x * 40 + y * 22) + np.sin(z * 37 - y * 15)) * .4)
    knee = tube(('T2', .8), [(-.06, -.5, .17), (0, -.52, .185), (.06, -.5, .17)], [.008, .014, .008], 5, 5)
    sock = [cyl('#ffffff', (0, -.8, -.08), (.132, .2, .132), bev=.3), torus('#2467c9', (0, -.75, -.08), .13, .014, (0, 0, 0), 12, 4), torus('#ffffff', (0, -.7, -.08), .125, .025, (0, 0, 0), 12, 5)]
    return [skin, knee, sock, *shoe('#2467c9', '#173f86')]


def build():
    model('shark', shark(), .72, .7)
    model('sharkleg', leg(), .6, .3)
    simpler('shark', 'shark2', 3600)
    simpler('sharkleg', 'sharkleg2', 620)
    model('minigun', join(machine_gun(False)), .5, .3)
    simpler('minigun', 'minigun2', 260)
    # giant boss: crown, gun rings, rocket pods, gold chain
    GOLD, RED = '#f4bd3f', '#e8384f'
    crown = [lathe(GOLD, [(.5, -.12), (.54, -.12), (.55, -.06), (.52, -.03), (.52, .1), (.545, .13), (.52, .16), (.46, .16), (.46, -.12), (.5, -.12)], 28)]
    for i in range(7):
        a = i / 7 * math.tau
        d = np.array([math.sin(a), 0, math.cos(a)])
        crown += [rod(GOLD, d * .49 + (0, .1, 0), d * .55 + (0, .5, 0), .135, .02, 6, .02), ell('#ffe08a', d * .56 + (0, .54, 0), (.05, .05, .05), seg=8, rows=6), ell(RED if i % 2 else '#3fd0e8', d * .54 + (0, .02, 0), (.05, .06, .05), seg=8, rows=6)]
    crown.append(ell('#9c1f34', (0, .02, 0), (.47, .3, .47), seg=16, rows=10))
    kit = [join(crown).tf((0, .96, .95), (.1, 0, 0))]
    links = np.linspace(-1.25, 1.25, 19)
    for i, a in enumerate(links):
        kit.append(torus(GOLD, (math.sin(a) * 1.03, -math.cos(a) * 1.0 + .0, .92 - .06 * math.cos(a)), .075, .026, (0 if i % 2 else math.pi / 2, 0, a), 10, 5))
    kit.append(join([lathe(GOLD, [(.0001, -.05), (.22, -.05), (.25, -.02), (.25, .02), (.22, .05), (.0001, .05)], 20), torus('#ffe08a', (0, .05, 0), .17, .018, seg=18, k=5), plate(RED, [(-.09, .06), (.09, .06), (.09, .02), (.025, .02), (.025, -.11), (-.025, -.11), (-.025, .02), (-.09, .02)], .04, .008, r=(0, math.pi / 2, math.pi / 2)).tf((0, .07, 0))]).tf((0, -1.24, .98), (math.pi / 2 + .1, 0, 0)))
    for k in (-1, 1):
        pod = [box('#3d4a3c', (0, 0, 0), (.52, .42, .8), bev=.16), box('#2b342a', (0, 0, .39), (.44, .34, .06), bev=.2), box('#d8b02f', (0, .215, -.1), (.52, .012, .08), bev=0), rod('#39434a', (0, -.2, 0), (-k * .16, -.42, 0), .07)]
        for x in (-.14, 0, .14):
            for y in (-.09, .09):
                pod += [cyl('#15191b', (x, y, .43), (.062, .03, .062), (math.pi / 2, 0, 0), 10), rod(RED, (x, y, .36), (x, y, .54), .045, .008, 8, .05)]
        kit.append(join(pod).tf((k * .66, 1.12, -.35), (0, 0, -k * .5)))
    model('bosskit', kit, .5, .3)
    ring = [torus('#a3283a', (0, 0, 0), 1.72, .055, (math.pi / 2, 0, 0), 48, 7)]
    for i in range(14):
        a = i / 14 * math.tau
        c = np.array([math.cos(a) * 1.75, math.sin(a) * 1.75, 0])
        ring += [join(machine_gun(False)).tf(c, (0, 0, a - math.pi / 2), .42), cyl(GOLD, (math.cos(a + .22) * 1.72, math.sin(a + .22) * 1.72, 0), (.075, .05, .075), (math.pi / 2, 0, 0), 8)]
    model('gunring', ring, .45, .3)
    simpler('gunring', 'gunring2', 5200)
