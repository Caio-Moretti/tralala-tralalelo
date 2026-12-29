"""Things with an engine. Bodies face +z and stand on y=0; wheels are separate so they can turn.
T1 = paint. Glass is its own model, drawn see-through by the game."""
import math
import numpy as np
from lib import *
from props import noise, gbox, STEEL, DARK

INK2 = '#15181a'
RED, AMBER, SEAT = '#b5342f', '#f0a53c', '#3d3532'


def b(c, p, s, r=(0, 0, 0), bev=.15, seg=1):
    return box(c, p, s, r, bev, seg)


CHROME, GLOSS, SATIN = 8, 9, 7  # slots without a tint: the game reads them as how strongly the surface mirrors the street


def shiny(g, k=GLOSS):
    g.K[:] = k
    return g


def finish(parts):
    """Bare steel, lamps and dark glass mirror the street too."""
    out = list(flat_list(parts))
    for g in out:
        for cols, k in (((STEEL, '#8d979b', '#d2a03c'), CHROME), (('#2b4650', '#eaf6ff', '#3f5d68', RED, AMBER), GLOSS), (('#1d2225', '#2a3134'), SATIN)):
            for c in cols:
                g.K[(np.abs(g.C - rgb(c)).max(1) < 1e-6) & (g.W == 0)] = k
    return out


# ---- car body: one analytic skin, so seams, trims and lamps can lie exactly on it
AXLE, ARCH = (1.4, -1.4), .47


def half(y, z):
    y, z = np.asarray(y, float), np.asarray(z, float)
    w = np.interp(y, [.28, .34, .46, .6, .7, .745, .8, .9, .99], [.84, .9, .935, .955, .968, .972, .95, .93, .9])
    for c in AXLE:
        w = w + .024 * smooth(.66, .5, np.hypot(z - c, y - .42))
    return w * (1 - .13 * smooth(1.35, 2.15, z) - .09 * smooth(1.4, 2.15, -z))


def top(z):
    return np.interp(z, [-2.12, -2.02, -1.9, -1, .95, 1.3, 1.7, 1.95, 2.12], [.9, .955, .975, .985, .985, .965, .915, .87, .8])


def bow(x, z):
    """Nose and tail are curved seen from above."""
    q = (np.asarray(x, float) / .9) ** 2
    return z - .1 * q * smooth(1.5, 2.12, z) + .07 * q * smooth(1.5, 2.12, -z)


def crease(g, kind, deg=38):
    """Split vertices where faces meet sharply or change kind, so edges stay crisp."""
    a, b, c = (g.V[g.F[:, i]] for i in range(3))
    n = np.cross(b - a, c - a)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    lim, at = math.cos(math.radians(deg)), {}
    for f, t in enumerate(g.F):
        for q in t:
            at.setdefault(int(q), []).append(f)
    F, src = g.F.copy(), []
    for v, fs in at.items():
        groups = []
        for f in fs:
            hit = [q for q in groups if any(kind[f] == kind[e] and n[f] @ n[e] > lim for e in q)]
            groups = [q for q in groups if q not in hit] + [sum(hit, []) + [f]]
        for q in groups:
            for f in q:
                F[f][g.F[f] == v] = len(src)
            src.append((v, kind[q[0]]))
    i = np.array([q[0] for q in src])
    r = Geo(g.V[i], F, "T1")
    return r, np.array([q[1] for q in src])


def carve(g, tools):
    o = g.obj()
    made = []
    for t in tools:
        q = t.obj()
        m = o.modifiers.new('b', 'BOOLEAN')
        m.operation, m.object, m.solver = 'DIFFERENCE', q, 'EXACT'
        made.append(q)
    r = weld(take(o))
    for q in made:
        me = q.data
        bpy.data.objects.remove(q)
        bpy.data.meshes.remove(me)
    return r


def shell():
    zs = np.unique(np.round(np.concatenate([np.linspace(-2.12, 2.12, 45), [-2.1, -2.07, 2.07, 2.1]]), 3))
    rings = []
    for z in zs:
        t = float(top(z))
        e = .035 * (1 - smooth(0, .05, 2.12 - abs(z)))
        ys = .28 + (t - .045 - .28) * np.array([0, .06, .16, .28, .4, .52, .62, .69, .76, .86, 1])
        side = [(float(half(y, z)) - e, y) for y in ys]
        w = side[-1][0]
        side += [(w - .012, t - .02), (w - .035, t - .006), (w - .08, t), (w * .5, t + .006), (0, t + .008)]
        side = [(x, y - e * (y > t - .05) + e * (y < .3)) for x, y in side]
        full = side + [(-x, y) for x, y in side[-2::-1]] + [(0, .28 + e)]
        rings.append([(x, y, float(bow(x, z))) for x, y in full])
    g = grid(rings, 'T1')
    drum = lambda k, c: lathe(DARK, [(1e-4, -.2), (ARCH, -.2), (ARCH, .2), (1e-4, .2)], 36).tf((k * .84, .42, c), (0, 0, math.pi / 2))
    g = carve(g, [drum(k, c) for k in (-1, 1) for c in AXLE] + [box(DARK, (0, 1.25, -.5), (1.6, 1.5, 2.7), bev=0), box(DARK, (0, .7, .1), (1.58, .68, 1.48), bev=0), box(DARK, (0, 1.2, 1.45), (1.42, 1.36, .92), bev=0)])
    m = g.V[g.F].mean(1)
    x, y, z = np.abs(m[:, 0]), m[:, 1], m[:, 2]
    kind = np.zeros(len(m), int)
    for c in AXLE:
        kind[(np.hypot(z - c, y - .42) < ARCH + .004) & (x < half(y, z) - .004)] = 1
    kind[(x < .803) & (z > -1.853) & (z < .853) & (y < .97)] = 2
    kind[(x < .713) & (z > .985) & (z < 1.913) & (y < top(z) - .012)] = 1
    kind[y < .3] = 1
    g, k = crease(g, kind)
    x, y, z = g.V.T
    noise(g, '#7a4630', .3, 1.7, 2.3, .22)
    g.mix('#5f3826', smooth(.5, .33, y) * (.35 + .35 * np.sin(z * 9 + 3 * np.sin(z * 4))))
    g.mix(DARK, (y < .375) * .92)
    g.mix('#141617', (k == 1) * 1.)
    g.mix('#35302d', (k == 2) * 1.)
    return g


def ribbon(col, pts, w=.012, lift=.004, n=5):
    """Flat strip on the side of the car along (z, y) points."""
    P = []
    for a, c in zip(pts, pts[1:]):
        P += [np.array(a) + (np.array(c) - a) * t for t in np.linspace(0, 1, n, endpoint=False)]
    P = np.array(P + [np.array(pts[-1])], float)
    d = np.gradient(P, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
    s = np.stack([-d[:, 1], d[:, 0]], 1) * w / 2
    V = []
    for q in (P + s, P - s):
        x = half(q[:, 1], q[:, 0]) + lift
        V.append(np.stack([x, q[:, 1], bow(x, q[:, 0])], 1))
    n = len(P)
    g = Geo(np.concatenate(V), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], col)
    if g.normals()[:, 0].mean() < 0:
        g.F = g.F[:, ::-1]
    return g


def wx(y):
    return .84 * (1 - .22 * smooth(1.0, 1.7, y))


def roof():
    zs = np.linspace(-1.43, .47, 17)
    rings = []
    for z in zs:
        c = float(np.interp(z, [-1.43, -1.3, -.9, -.3, .1, .36, .47], [1.605, 1.655, 1.695, 1.71, 1.695, 1.655, 1.61]))
        w = .672 - .03 * float(smooth(.2, .47, z)) - .03 * float(smooth(-1.1, -1.43, z))
        xs = np.linspace(-1, 1, 13)
        rings.append([(w * x, c - .05 * abs(x) ** 5, z) for x in xs] + [(w * x * .97, c - .055 - .02 * abs(x) ** 5, z) for x in xs[::-1]])
    g = grid(rings, 'T1')
    n = g.normals()
    g, k = crease(g, (n[g.F][:, :, 1].mean(1) < -.3).astype(int), 50)
    noise(g, '#7a4630', .4, 1.8, 2.3, .2)
    g.mix('#8d877c', (k == 1) * 1.)
    return g


def carbody():
    """Hatchback: pressed steel body with seams and trims, open cabin, engine bay, lamps."""
    p, INK = [shell(), roof()], '#15181a'
    pillar = lambda col, a, c, r, sq: tube(col, [a, tuple((np.array(a) + c) / 2 + np.array([0, .012, 0])), c], [r, r * .92, r * .85], 8, 5, sq, False)
    for k in (-1, 1):
        q = lambda y, z: (k * wx(y), y, z)
        p += [pillar('T1', q(.96, 1.02), q(1.63, .4), .045, (.8, 1)), pillar('T1', (k * .815, .95, -1.9), q(1.61, -1.37), .056, (.8, 1.25)), shiny(pillar(INK, q(.97, -.57), q(1.65, -.57), .042, (.55, 1)))]
        # rubber round the windows, belt line
        p += [rod(INK, q(1.0, .97), q(1.0, -1.88), .016, seg=6), rod(INK, (k * (wx(1.0) + .008), .995, .96), (k * (wx(1.62) + .008), 1.615, .39), .012, seg=5), rod(INK, (k * .668, 1.635, .4), (k * .665, 1.635, -1.36), .014, seg=5)]
        side = [ribbon(INK, [(.9, .965), (.93, .62), (.87, .4), (-.5, .39), (-.6, .55), (-.6, .965)]), ribbon(INK, [(.88, .6), (-.86, .6)], .05, .012, 14), ribbon(INK, [(.88, .375), (-.88, .375)], .012, .006, 14)]
        for c in AXLE:
            side.append(ribbon(INK, [(c + (ARCH + .014) * math.cos(a), .42 + (ARCH + .014) * math.sin(a)) for a in np.linspace(-.2, math.pi + .2, 25)], .034, .008, 1))
        side.append(ribbon(INK, [(1.93, .57), (1.99, .73)], .01))
        side += [box('T1', (float(half(.86, -.42)) + .016, .86, -.42), (.022, .034, .2), bev=.4), b(INK, (float(half(.86, -.42)) + .001, .853, -.42), (.012, .06, .15), bev=.4)]
        side += [box('T1', (.985, 1.06, .74), (.17, .12, .1), (0, -.15, 0), .4, 3), rod(INK, (.87, .985, .76), (.95, 1.03, .75), .02, seg=6), shiny(b('#a9bcc2', (.985, 1.06, .688), (.135, .085, .006), (0, -.15, 0), .1), CHROME)]
        side.append(shiny(b(AMBER, (float(half(.74, 1.02)) + .006, .77, .98), (.014, .03, .07), bev=.3)))
        # head lamp: housing, reflector, bulb, turn light; tail lamp in three bands
        fz = lambda x: float(bow(x, 2.12))
        rz = lambda x: float(bow(x, -2.12))
        side += [b(INK, (.6, .73, fz(.6) - .02), (.42, .165, .07), (0, .16, 0), .3), shiny(b('#dfe6e6', (.57, .73, fz(.57) + .008), (.31, .125, .03), (0, .14, 0), .35), CHROME), shiny(torus('#dfe6e6', (.545, .73, fz(.545) + .022), .052, .009, (math.pi / 2 - .0, 0, -.14), 20, 6), CHROME), shiny(ell('#fff6dc', (.545, .73, fz(.545) + .016), (.045, .045, .02), (0, .14, 0), 16, 8)), *[b('#c9d3d4', (.435 + i * .03, .73, fz(.435 + i * .03) + .026), (.003, .115, .004), (0, .14, 0), 0) for i in range(10)],
                 shiny(ell('#fff6dc', (.68, .73, fz(.68) + .012), (.03, .03, .018), (0, .2, 0), 12, 6)), shiny(b(AMBER, (.775, .73, fz(.775) + .005), (.075, .125, .035), (0, .32, 0), .35))]
        side += [b(INK, (.68, .76, rz(.68) + .02), (.32, .2, .07), (0, -.12, 0), .25), shiny(b('#8f1f1c', (.68, .81, rz(.68) - .012), (.29, .075, .03), (0, -.12, 0), .35)), shiny(b('#c9372f', (.74, .73, rz(.74) - .01), (.17, .07, .03), (0, -.13, 0), .35)), shiny(b('#e8e2d6', (.595, .73, rz(.595) - .014), (.1, .07, .03), (0, -.1, 0), .35))]
        side.append(b(INK, (.33, .985, .985), (.42, .012, .02), (0, .05, 0), .2))
        p += side if k > 0 else [g.mirror() for g in side]
        # front seats: rails on the floor, a cushion and a back that hold the driver between raised sides, head rest on two posts
        x = k * .38
        p += [b('#1f1d1c', (x, .43, -.1), (.4, .14, .44)), b(SEAT, (x, .53, -.08), (.5, .16, .54), (-.06, 0, 0), .4, 2), b('#6b5b52', (x, .597, -.05), (.27, .03, .42), (-.06, 0, 0), .4), b(SEAT, (x, .9, -.37), (.48, .7, .14), (-.16, 0, 0), .42, 2), b('#6b5b52', (x, .9, -.305), (.27, .54, .03), (-.16, 0, 0), .4), b(SEAT, (x, 1.36, -.46), (.26, .17, .1), (-.16, 0, 0), .42, 2)]
        p += [g for e in (-.215, .215) for g in (b(SEAT, (x + e, .585, -.08), (.085, .13, .5), (-.06, 0, 0), .45, 2), b(SEAT, (x + e, .88, -.32), (.085, .56, .13), (-.16, 0, 0), .45, 2))] + [rod(STEEL, (x + e, 1.2, -.43), (x + e, 1.31, -.45), .009, seg=5) for e in (-.06, .06)]
        # door trim with an arm rest, floor mat
        p += [b('#4a4440', (k * .785, .68, .1), (.03, .54, 1.1), bev=.2), b(INK, (k * .755, .8, .08), (.06, .05, .42), bev=.4), b('#17191a', (x, .372, .42), (.46, .02, .6), bev=.2)]
        p += [cyl(INK, (k * .26 + .3, .99, 1.03), (.018, .03, .018), (0, 0, 0), 10)]
    # rear bench, dashboard, dials, wheel, lever, inner mirror
    p += [b(SEAT, (0, .55, -.95), (1.24, .14, .5), bev=.4, seg=2), b(SEAT, (0, .92, -1.24), (1.3, .72, .15), (-.18, 0, 0), .4, 2), b('#2b2826', (0, .93, -1.58), (1.5, .05, .55), bev=.2)]
    p += [b('#24282a', (0, 1.0, .74), (1.56, .17, .34), bev=.4, seg=2), b(INK, (.38, 1.08, .6), (.4, .1, .12), (-.3, 0, 0), .4), b('#0c0e0f', (.38, 1.142, .56), (.33, .115, .01), (.3, 0, 0), .1), b(INK, (.38, 1.21, .57), (.38, .018, .12), (-.08, 0, 0), .4), *[b(INK, (.38 + e, 1.14, .575), (.02, .14, .1), (0, 0, 0), .3) for e in (-.18, .18)], b(INK, (.38, 1.1, .61), (.36, .14, .06), bev=.3), b(INK, (0, .86, .62), (.32, .26, .14), (-.25, 0, 0), .2), b(INK, (0, .6, .66), (.24, .46, .16), bev=.2), b('#24282a', (0, .43, .05), (.2, .16, 1.1), bev=.3), *[b(STEEL, (.38 + e, .5, .7), (.07, .09, .02), (.5, 0, 0), .2) for e in (-.13, 0, .13)], shiny(b('#5fa9a0', (0, .92, .56), (.2, .05, .01), (-.25, 0, 0), .1)), *[ell(STEEL, (x, .83, .55), (.018, .018, .012), seg=8, rows=5) for x in (-.07, 0, .07)]]
    p += [rod(INK, (.38, 1.0, .36), (.38, .94, .6), .03, seg=8), rod(STEEL, (0, .5, .2), (0, .74, .16), .012, seg=6), ell(INK, (0, .76, .155), (.03, .035, .03), seg=10, rows=6), b(INK, (0, 1.54, .39), (.24, .07, .024), (.2, 0, 0), .4), shiny(b('#a9bcc2', (0, 1.538, .376), (.215, .052, .004), (.2, 0, 0), .2), CHROME), rod(INK, (0, 1.56, .4), (0, 1.62, .42), .008, seg=6)]
    p += extras(INK)
    # engine bay
    p += [b('#4a5052', (0, .68, 1.42), (.5, .34, .5), bev=.12), b('#8b2f2a', (0, .85, 1.42), (.3, .05, .46), bev=.3), *[rod(STEEL, (-.16, .8, 1.24 + i * .12), (-.34, .66, 1.24 + i * .12), .028, seg=8) for i in range(4)], b('#23282b', (.48, .74, 1.2), (.28, .22, .2), bev=.15), b('#d8c84a', (.42, .86, 1.2), (.05, .02, .05), bev=.2), b('#b9372f', (.54, .86, 1.2), (.05, .02, .05), bev=.2), b('#a9b1b2', (0, .69, 1.86), (1.0, .34, .06), bev=.1), cyl('#1d2022', (.34, .84, 1.55), (.13, .07, .13), seg=16), tube(INK, [(.1, .8, 1.66), (.05, .84, 1.76), (-.05, .78, 1.84)], [.035, .035, .035], 8, 7), ell('#dfe5dc', (-.52, .76, 1.7), (.11, .1, .1), seg=10, rows=6)]
    # grille, badge, tail trim, exhaust, aerial
    p += [b('#0e1011', (0, .73, 2.105), (.74, .15, .05), bev=.2)] + [b(STEEL, (0, .675 + i * .028, 2.134), (.72, .008, .012), bev=0) for i in range(5)] + [cyl(STEEL, (0, .735, 2.145), (.045, .02, .045), (math.pi / 2, 0, 0), 18), cyl(INK, (0, .735, 2.157), (.032, .008, .032), (math.pi / 2, 0, 0), 14)]
    p += [b(INK, (0, .8, -2.125), (.5, .05, .02), bev=.3), b(STEEL, (0, .86, -2.12), (.3, .018, .02), bev=.3), cyl(STEEL, (0, .915, -2.09), (.03, .02, .03), (math.pi / 2, 0, 0), 14), rod(STEEL, (-.52, .3, -1.7), (-.52, .3, -2.2), .035, seg=12), cyl('#0a0b0b', (-.52, .3, -2.202), (.026, .004, .026), (math.pi / 2, 0, 0), 12)]
    return p + [rod(INK, (-.5, 1.67, -1.1), (-.52, 2.05, -1.42), .008, seg=4), rod(INK, (.05, .985, -1.99), (.4, 1.03, -1.93), .01, seg=5)]


def extras(INK):
    """The small things a real cabin and body have."""
    p = []
    # air vents with slats, radio, glove box, switches
    for x in (-.68, -.09, .09, .68):
        p += [b('#0a0b0c', (x, 1.0, .568), (.14, .07, .012), bev=.2)] + [b('#3a4043', (x, .978 + i * .015, .562), (.125, .004, .012), (.4, 0, 0), 0) for i in range(4)]
    p += [b('#0a0b0c', (-.38, .93, .572), (.42, .012, .012), bev=0), b(STEEL, (-.38, .955, .568), (.07, .016, .012), bev=.3)] + [b('#3a4043', (-.075 + i * .03, .865, .548), (.02, .016, .01), (-.25, 0, 0), .2) for i in range(6)]
    for k in (-1, 1):
        x = k * .38
        # piping and seams on the seats, belts from the door posts, buckles
        for e in (-.14, -.047, .047, .14):
            p += [b('#2b2422', (x + e, .905, -.286), (.006, .5, .006), (-.16, 0, 0), 0), b('#2b2422', (x + e, .614, -.05), (.006, .006, .38), (-.06, 0, 0), 0)]
        belt = tube('#2a2c2e', [(k * .775, 1.42, -.6), (k * .66, 1.2, -.52), (k * .6, .86, -.46), (k * .635, .5, -.36)], [.024] * 4, 6, 14, (.18, 1))
        p += [belt, b('#8d979b', (k * .775, 1.43, -.595), (.02, .05, .04), bev=.3), b('#b5342f', (k * .13, .6, -.2), (.03, .06, .02), bev=.3)]
        # door: pull handle, window crank, speaker
        p += [b(STEEL, (k * .762, .9, .3), (.014, .03, .1), bev=.3), rod(STEEL, (k * .765, .74, -.2), (k * .735, .79, -.2), .008, seg=6), cyl(INK, (k * .77, .74, -.2), (.03, .02, .03), (0, 0, math.pi / 2), 12), cyl('#0a0b0c', (k * .768, .52, .42), (.075, .012, .075), (0, 0, math.pi / 2), 18)]
        # sun visor, wiper with its blade, washer jet, sill, mud flap
        p += [b('#a29b8f', (x, 1.6, .3), (.4, .02, .13), (.35, 0, 0), .3), rod(INK, (k * .26 + .3, .995, 1.03), (k * .26 + .06, 1.085, .945), .008, seg=6), rod('#0a0b0c', (k * .26 - .17, 1.06, .967), (k * .26 + .29, 1.11, .92), .009, seg=5)]
        p += [ell(INK, (k * .3, .985, 1.03), (.015, .01, .015), seg=8, rows=5), b(INK, (k * .9, .3, 0), (.05, .06, 1.75), bev=.35), b('#121314', (k * .8, .27, -1.9), (.22, .24, .014), bev=.1)]
        # door lock, fuel lid outline and keyhole
        p.append(cyl(STEEL, (k * (float(half(.8, -.42)) + .004), .8, -.42), (.011, .01, .011), (0, 0, math.pi / 2), 10))
    y0, z0, r = .8, -1.42, .075
    ring = [(z0 + r * math.cos(a), y0 + .035 + r * math.sin(a)) for a in np.linspace(0, math.tau, 21)]
    return p + [ribbon(INK, ring, .007, .005, 1).mirror(), tube(INK, [(-.3, .27, -.9), (-.3, .25, -1.3), (-.5, .29, -1.7)], [.03] * 3, 8, 8)]


def carsteer():
    """Steering wheel, lying flat round the origin so the game can turn it about y."""
    INK = '#15181a'
    p = [torus(INK, (0, 0, 0), .17, .019, (0, 0, 0), 28, 8), ell('#2b3033', (0, .004, 0), (.056, .028, .05), seg=14, rows=8)]
    return p + [rod('#2b3033', (.03 * math.cos(a), 0, .03 * math.sin(a)), (.165 * math.cos(a), 0, .165 * math.sin(a)), .014, seg=6) for a in (0, math.pi, -math.pi / 2)]


def carglass():
    p, C = [], '#bfe0e6'
    for k in (-1, 1):
        for w in ([(-1.84, 1.02), (-1.36, 1.6), (-.6, 1.62), (-.6, 1.02)], [(-.54, 1.02), (-.54, 1.62), (.36, 1.6), (.95, 1.02)]):
            g = plate(C, w, .012, .003)
            g.V[:, 0] += [k * wx(q) for q in g.V[:, 1]]
            p.append(g)
    for z0, z1, w0, w1 in ((1.0, .42, .78, .64), (-1.9, -1.38, .78, .64)):
        p += [plate(C, [(-w0, 0), (w0, 0), (w1, 1), (-w1, 1)], .012, .003)]
        g = p[-1]
        # plate lies in the zy plane: turn it into a slanted window
        t, u = g.V[:, 1].copy(), g.V[:, 2].copy()
        n = g.V[:, 0].copy()
        g.V = np.stack([u, 1.0 + t * .62, z0 + (z1 - z0) * t + n], 1)
        if z0 < 0:
            g.F = g.F[:, ::-1]
    return p


def wheel():
    """Road tyre with tread blocks and a low side wall on an alloy rim with a brake disc behind it. Lies along x, centred on the axle, outer side at +x."""
    ax, al, S = (0, 0, -math.pi / 2), '#aab2b5', 60
    pr = [(.27, -.085), (.29, -.108), (.33, -.116), (.375, -.113), (.4, -.102), (.413, -.088)]
    for x in (-.056, -.019, .019, .056):
        pr += [(.42, x - .013), (.408, x - .008), (.408, x + .008), (.42, x + .013)]
    pr += [(.413, .088), (.4, .102), (.392, .107), (.388, .112), (.375, .113), (.352, .117), (.348, .121), (.336, .121), (.332, .116), (.31, .114), (.29, .108), (.27, .085)]
    t = lathe('#1d1d1e', pr, S).tf((0, 0, 0), ax)
    r, x = np.hypot(t.V[:, 1], t.V[:, 2]), t.V[:, 0]
    k = np.round(np.arctan2(t.V[:, 1], t.V[:, 2]) / math.tau * S).astype(int)
    cut = (k % 3 == 0) & (r > .409) & (np.abs(x) > .04)
    t.V[:, 1:] *= np.where(cut, .986, 1)[:, None]
    t.mix('#3a3835', smooth(.395, .42, r) * .4).mix('#0f0f10', ((r > .4) & (r < .4185)) * .5)
    p = [t, lathe('#121415', [(1e-4, -.09), (.27, -.09), (.27, -.03), (1e-4, -.03)], 28).tf((0, 0, 0), ax)]
    # disc, bell and caliper
    p += [shiny(cyl('#7d868a', (.01, 0, 0), (.2, .018, .2), ax, 28), SATIN), cyl('#33393c', (.022, 0, 0), (.1, .03, .1), ax, 20), b('#8b2f2a', (.018, .15, .075), (.055, .085, .13), (.46, 0, 0), .3)]
    p += [cyl('#1a1c1d', (.0205, .15 * math.sin(a), .15 * math.cos(a)), (.008, .003, .008), ax, 6) for a in np.arange(14) * math.tau / 14]
    p += [shiny(lathe(al, [(.276, .092), (.286, .108), (.278, .114), (.262, .108), (.252, .085), (.248, .02), (.256, -.03), (.274, -.03)], 40).tf((0, 0, 0), ax), CHROME)]
    for i in range(5):
        for e in (-.17, .17):
            a = i * math.tau / 5 + e
            q = lambda r, x, a: (x, r * math.sin(a), r * math.cos(a))
            p.append(shiny(tube(al, [q(.05, .076, a), q(.15, .09, a + e * .12), q(.258, .098, a + e * .3)], [.026, .019, .024], 8, 6, (.75, 1)), CHROME))
        a = (i + .5) * math.tau / 5
        p += [cyl('#23282a', (.104, .046 * math.sin(a), .046 * math.cos(a)), (.012, .012, .012), ax, 6)]
    return p + [shiny(cyl(al, (.078, 0, 0), (.078, .05, .078), ax, 24), CHROME), cyl('#15181a', (.107, 0, 0), (.028, .012, .028), ax, 14), rod('#15181a', (.09, .2, -.16), (.125, .205, -.165), .006, seg=6)]


def bumper():
    """Centred on the origin, looks towards +z and wraps round the corners."""
    path = spline([(-.9, -.24), (-.893, -.12), (-.8, .0), (-.45, .055), (0, .07), (.45, .055), (.8, .0), (.893, -.12), (.9, -.24)], 29)
    prof, rings = [(-.05, .115), (-.008, .125), (.016, .108), (.024, .06), (.022, .004), (.006, -.004), (.006, -.02), (.02, -.03), (.016, -.09), (-.006, -.125), (-.05, -.125)], []
    for i, q in enumerate(path):
        d = path[min(i + 1, 28)] - path[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        rings.append([(q[0] - d[1] * o, y, q[1] + d[0] * o) for o, y in prof])
    g = grid(rings, 'T1')
    g, _ = crease(g, (g.V[g.F].mean(1)[:, 1] < .003).astype(int), 45)
    noise(g, DARK, .22, 1.8, 2.3, .35)
    g.mix(DARK, (_ == 1) * 1.)
    # number plate holder (the plate itself is printed by the game), lower intake with slats, round lamps
    p = [g, b('#1b1e20', (0, .03, .094), (.5, .165, .014), bev=.1), b('#0a0b0c', (0, -.088, .066), (1.0, .05, .03), bev=.2)] + [b('#2b3033', (0, -.1 + i * .014, .083), (.98, .004, .006), bev=0) for i in range(3)]
    return p + [q for k in (-1, 1) for q in (cyl(INK2, (k * .64, -.075, .028), (.05, .03, .05), (math.pi / 2, k * .2, 0), 18), shiny(cyl('#eaf6ff', (k * .64, -.075, .043), (.038, .01, .038), (math.pi / 2, k * .2, 0), 18)))]


def hood():
    """Pressed lid that follows the body: two ribs, a scoop, a dark underside. Its middle is z=1.55, y=.95."""
    zs, rings = np.linspace(.935, 2.055, 17), []
    for z in zs:
        xs = np.linspace(-1, 1, 21)
        w = .79 * float(half(.9, z) / half(.9, .93))
        y = [float(top(z)) + .014 + .018 * math.exp(-((abs(x) - .52) / .12) ** 2) * float(smooth(2.05, 1.7, z)) - .012 * abs(x) ** 8 for x in xs]
        rings.append([(w * x, h - .95, float(bow(w * x, z)) - 1.55) for x, h in zip(xs, y)] + [(w * x * .985, h - .975, float(bow(w * x, z)) - 1.55) for x, h in zip(xs[::-1], y[::-1])])
    g = grid(rings, 'T1')
    n = g.normals()
    g, k = crease(g, (n[g.F][:, :, 1].mean(1) < -.3).astype(int), 50)
    noise(g, '#7a4630', .34, 1.7, 2.3, .22)
    g.mix('#1c1f20', (k == 1) * 1.)
    return [g] + [b('#15181a', (e * .3, .033, -.42 + i * .045), (.22, .008, .02), (.05, 0, 0), .2) for e in (-1, 1) for i in range(3)]


def cardoor():
    """Left door skin with mirror, hinge side at the origin, outer side at +x."""
    return [b('T1', (0, 0, -.47), (.05, .56, .92), bev=.25), b(DARK, (.035, .16, -.78), (.02, .035, .18), bev=.3), b('T1', (.09, .33, -.12), (.17, .12, .1), bev=.35), b('#9fc3c9', (.09, .33, -.175), (.13, .085, .01), bev=0)]


def spoiler():
    return [b('#1b1d1e', (0, .22, 0), (1.62, .04, .3), (-.12, 0, 0), .3), *[b('#1b1d1e', (k * .6, .1, 0), (.05, .22, .16)) for k in (-1, 1)], *[b('#f4eee0', (k * .2, .012, 3.0), (.16, .006, .9), bev=0) for k in (-1, 1)]]


def skin(col, zs, lo, hi, xf, k, n=9, inner='#15181a', off=0):
    """A side panel that follows x = xf(y, z), with a dark back."""
    rows = [[(k * (xf(y, q) + off), y, q) for y in np.linspace(float(lo(q)), float(hi(q)), n)] for q in zs]
    g = grid(rows, col, cap=False, closed=False)
    if g.normals()[:, 0].mean() * k < 0:
        g.F = g.F[:, ::-1]
    h = grid([[(x - k * .05, y, q) for x, y, q in r] for r in rows], inner, cap=False, closed=False)
    if h.normals()[:, 0].mean() * k > 0:
        h.F = h.F[:, ::-1]
    return [g, h]


def loft(col, spec, n=18, e=2.4):
    """Closed body through rounded sections (z, half width, bottom, top)."""
    rings = []
    for q, w, y0, y1 in spec:
        ring = []
        for a in np.linspace(0, math.tau, n, endpoint=False):
            c, s = math.cos(a), math.sin(a)
            ring.append((w * abs(c) ** (2 / e) * np.sign(c), (y0 + y1) / 2 + (y1 - y0) / 2 * abs(s) ** (2 / e) * np.sign(s), q))
        rings.append(ring)
    return grid(rings, col)


def smoothed(spec, n):
    return [tuple(q) for q in spline(spec, n)]


def ip(v, xs, ys):
    return np.interp(v, xs, ys)


def armored():
    """Armoured truck: flat steel plates with real wheel arches, thick windows in bolted frames, ram bar, winch, roof hatch and light bar."""
    K, K2, K3, P, G = '#3b444a', '#465057', '#2f373c', '#121517', '#3f5d68'
    arch = lambda c: [(c + .66 * math.cos(a), max(.52, .5 + .66 * math.sin(a))) for a in np.linspace(math.pi, 0, 13)]
    low = [(-2.36, .56), *arch(-1.5), *arch(1.5), (2.3, .56), (2.4, .74), (2.37, 1.16), (2.28, 1.27), (1.0, 1.4), (-2.34, 1.34), (-2.4, 1.2)]
    p = [plate(K, low, 2.04, .035)]
    cab = plate(K, [(-2.32, 1.3), (-2.24, 2.08), (-2.18, 2.14), (.28, 2.14), (.36, 2.1), (1.02, 1.36), (1.02, 1.28)], 1.94, .035)
    side = lambda y: .97 * (1 - .15 * (y - 1.28) / .86)
    cab.V[:, 0] *= 1 - .15 * (cab.V[:, 1] - 1.28) / .86
    p.append(cab)
    T = .172
    for k in (-1, 1):
        # bolted side plate between the wheels, doors cut into it, step, flares over the wheels
        p += [gbox(K2, (k * 1.035, .96, 0), (.05, .6, 1.62), .2), gbox(K2, (k * 1.03, 1.27, -1.5), (.05, .1, 1.5), .25), gbox(K2, (k * 1.03, .92, -2.27), (.05, .5, .2), .2), gbox(K2, (k * 1.03, .92, 2.27), (.05, .4, .16), .2)]
        for c in (-1.5, 1.5):
            p.append(tube(P, [(k * 1.05, max(.5, .5 + .67 * math.sin(a)), c + .67 * math.cos(a)) for a in np.linspace(-.02, math.pi + .02, 13)], [.045] * 13, 6, 18, (1.5, .7)))
        for z in (-.62, .5):
            p += [b(P, (k * 1.062, .97, z), (.006, .56, .014), bev=0), b(P, (k * (side(1.7) + .002), 1.7, z), (.012, .66, .014), (0, 0, k * T), 0)]
        p += [b(P, (k * 1.062, .69, -.06), (.006, .014, 1.12), bev=0), b(STEEL, (k * 1.085, 1.13, -.48), (.022, .03, .17), bev=.3), b(P, (k * 1.068, 1.13, -.48), (.02, .07, .22), bev=.3), *[g for y in (.8, 1.14) for g in (b(P, (k * 1.07, y, .5), (.03, .1, .11), bev=.25), rod(STEEL, (k * 1.09, y - .05, .5), (k * 1.09, y + .05, .5), .014, seg=7))]]
        p += [ell('#7d888c', (k * 1.062, y, z), (.012, .017, .017), seg=7, rows=5) for y in (.71, 1.22) for z in np.linspace(-.76, .76, 9)]
        # side windows, each a slab of green glass inside a bolted frame, with a round gun port below
        for z, l in ((-.06, .86), (-1.05, .52), (-1.76, .52)):
            y = 1.79
            p += [b(P, (k * (side(y) + .006), y, z), (.05, .37, l + .1), (0, 0, k * T), .2), b(K2, (k * (side(y) + .024), y, z), (.03, .32, l + .05), (0, 0, k * T), .2), shiny(b(G, (k * (side(y) + .034), y, z), (.03, .23, l - .05), (0, 0, k * T), .1))]
            p += [ell('#7d888c', (k * (side(y + e) + .042), y + e, z + f * (l / 2 - .0)), (.01, .013, .013), seg=6, rows=4) for e in (-.137, .137) for f in (-1, -.33, .33, 1)]
            if z < -.5:
                p += [cyl(P, (k * (side(1.5) + .012), 1.5, z), (.062, .03, .062), (0, 0, k * T + math.pi / 2), 14), cyl(STEEL, (k * (side(1.5) + .028), 1.5, z), (.036, .02, .036), (0, 0, k * T + math.pi / 2), 12)]
        p += [b(P, (k * 1.13, .5, -.02), (.2, .035, 1.5), bev=.3), *[rod(P, (k * .98, .62, z), (k * 1.13, .5, z), .022, seg=6) for z in (-.6, .56)], *[b('#5b656a', (k * 1.13, .521, -.6 + i * .15), (.16, .008, .03), bev=0) for i in range(9)]]
        # mirror on two arms, jerrycan, mud flap
        p += [rod(P, (k * .93, y, .78), (k * 1.2, y + .03, .84), .014, seg=6) for y in (1.5, 1.72)] + [b(P, (k * 1.24, 1.63, .84), (.15, .34, .07), bev=.35, seg=2), shiny(b('#a9bcc2', (k * 1.24, 1.63, .803), (.12, .29, .006), bev=.1), CHROME)]
        p += [b(P, (k * .92, .55, z), (.3, .34, .02), bev=.1) for z in (-2.2, .78)]
        # lamps in deep round bezels with a guard, amber indicator, tail lamps
        p += [cyl(P, (k * .7, 1.0, 2.385), (.15, .07, .15), (math.pi / 2, 0, 0), 24), shiny(torus('#8d979b', (k * .7, 1.0, 2.42), .125, .015, (math.pi / 2, 0, 0), 24, 6), CHROME), shiny(ell('#eaf6ff', (k * .7, 1.0, 2.41), (.115, .115, .035), seg=22, rows=10)), *[b(P, (k * .7, 1.0 + e, 2.455), (.27, .012, .012), bev=0) for e in (-.05, .05)]]
        p += [shiny(b(AMBER, (k * .93, 1.03, 2.385), (.1, .07, .03), bev=.3)), shiny(b(RED, (k * .85, 1.08, -2.405), (.16, .1, .03), bev=.3)), shiny(b(AMBER, (k * .85, .96, -2.405), (.16, .06, .03), bev=.3)), b(P, (k * .85, 1.03, -2.39), (.2, .26, .03), bev=.15)]
        # ram bar uprights, tow hooks
        p += [plate(P, [(2.36, .5), (2.62, .5), (2.64, .9), (2.56, 1.3), (2.5, 1.3), (2.5, .8), (2.36, .72)], .07, .012, (k * .42, 0, 0)), torus(RED, (k * .66, .6, 2.56), .055, .018, (0, 0, math.pi / 2), 16, 7)]
        # two thick windscreen panes on the slope
        p += [b(P, (k * .4, 1.745, .69), (.76, .62, .05), (-.84, 0, 0), .15), b(K2, (k * .4, 1.759, .705), (.72, .58, .03), (-.84, 0, 0), .15), shiny(b(G, (k * .4, 1.768, .713), (.62, .47, .03), (-.84, 0, 0), .1))]
        p += [ell('#7d888c', (k * .4 + e * .335, 1.777 + f * .175, .72 - f * .195), (.014, .012, .012), seg=6, rows=4) for e in (-1, 0, 1) for f in (-1, 1)]
        p += [rod(P, (k * .4, 1.52, .985), (k * .28, 1.8, .72), .009, seg=5)]
    # grille between the lamps, bumper with winch, bars
    p += [b(P, (0, 1.0, 2.385), (1.04, .3, .05), bev=.12)] + [b('#59656b', (0, .885 + i * .058, 2.418), (.98, .026, .03), (.5, 0, 0), .2) for i in range(5)]
    p += [gbox(K3, (0, .63, 2.44), (2.02, .26, .2), .25), cyl(STEEL, (0, .64, 2.56), (.06, .34, .06), (0, 0, math.pi / 2), 14), *[torus('#4a5052', (-.13 + i * .037, .64, 2.56), .062, .016, (0, 0, math.pi / 2), 12, 5) for i in range(8)], b(P, (0, .64, 2.64), (.3, .1, .02), bev=.2), *[rod(P, (-.95, y, z), (.95, y, z), .036, seg=10) for y, z in ((1.24, 2.56), (.86, 2.62))], *[tube(P, [(k * .95, 1.24, 2.56), (k * 1.03, 1.05, 2.5), (k * .95, .86, 2.62)], [.036] * 3, 8, 8) for k in (-1, 1)]]
    # bonnet: raised lid, vents, catches
    p += [gbox(K2, (0, 0, 0), (1.42, .05, 1.12), .28).tf((0, 1.35, 1.66), (.1, 0, 0))] + [b(P, (k * .36, 1.384 - i * .008, 1.5 + i * .075), (.4, .014, .03), (.4, 0, 0), .2) for k in (-1, 1) for i in range(6)] + [b(STEEL, (k * .66, 1.32, 2.12), (.05, .03, .1), (.1, 0, 0), .3) for k in (-1, 1)]
    # back: two doors, hinges, spare wheel
    p += [b(P, (0, 1.3, -2.405), (.014, 1.3, .012), (.0, 0, 0), 0), gbox(K2, (0, .92, -2.4), (1.4, .56, .04), .25), gbox(K3, (0, .55, -2.4), (2.0, .2, .16), .25), b(STEEL, (.12, 1.05, -2.44), (.18, .035, .03), bev=.3)]
    sp = lathe('#1b1c1d', [(.12, -.09), (.3, -.1), (.36, -.09), (.38, -.04), (.38, .04), (.36, .09), (.3, .1), (.12, .09)], 28).tf((-.42, 1.56, -2.46), (math.pi / 2, 0, 0))
    p += [sp, cyl('#59656b', (-.42, 1.56, -2.545), (.2, .03, .2), (math.pi / 2, 0, 0), 20), *[ell(STEEL, (-.42 + .13 * math.cos(a), 1.56 + .13 * math.sin(a), -2.565), (.018,) * 3, seg=6, rows=4) for a in np.arange(6) * math.tau / 6], b(P, (.45, 1.76, -2.31), (.6, .3, .04), (.09, 0, 0), .15), shiny(b(G, (.45, 1.76, -2.335), (.48, .2, .03), (.09, 0, 0), .1))]
    # roof: hatch ring with lid, light bar, rack with load, aerials
    p += [torus(P, (0, 2.15, -.75), .4, .045, seg=28, k=8), cyl(K2, (0, 2.17, -.75), (.36, .07, .36), seg=26), tube(STEEL, [(-.12, 2.2, -.62), (0, 2.26, -.62), (.12, 2.2, -.62)], [.014] * 3, 6, 8), b(P, (0, 2.2, -1.12), (.2, .06, .1), bev=.3)]
    p += [b(P, (0, 2.22, .22), (1.2, .1, .1), bev=.25), *[rod(P, (k * .5, 2.12, .22), (k * .5, 2.2, .22), .02, seg=6) for k in (-1, 1)], *[shiny(b('#eaf6ff', (-.48 + i * .192, 2.22, .275), (.16, .075, .012), bev=.2)) for i in range(6)]]
    p += [rod(P, (k * .68, 2.27, -1.3), (k * .68, 2.27, -2.1), .018, seg=6) for k in (-1, 1)] + [rod(P, (-.68, 2.27, z), (.68, 2.27, z), .018, seg=6) for z in (-1.3, -1.7, -2.1)] + [rod(P, (k * .68, 2.12, z), (k * .68, 2.27, z), .016, seg=6) for k in (-1, 1) for z in (-1.3, -2.1)]
    p += [b('#4d5a3c', (-.3, 2.38, -1.7), (.5, .2, .6), bev=.2, seg=2), b('#6a6048', (.3, 2.36, -1.55), (.4, .16, .3), bev=.3, seg=2), tube('#5a5340', [(.12, 2.36, -1.92), (.52, 2.36, -1.92)], [.09, .09], 10, 6)]
    p += [rod(P, (k * .74, 2.1, -2.05), (k * .78, 3.0, -2.2), .008, .004, seg=4) for k in (-1, 1)]
    g = join(p)
    # road dirt low down, scuffs and streaks on the paint
    y = g.V[:, 1]
    paint = np.zeros(len(g.V), bool)
    for c in (K, K2, K3):
        paint |= np.abs(g.C - rgb(c)).max(1) < 1e-6
    g.mix('#7a6d58', smooth(1.0, .5, y) * .55 * paint)
    s = join([g])
    noise(s, '#23292d', .3, .9, 2.1, .5)
    g.C = np.where(paint[:, None], s.C, g.C)
    return finish([g])


def armorwheel():
    """Off-road tyre with staggered lugs on a steel rim. Outer side at +x."""
    ax, S = (0, 0, -math.pi / 2), 40
    t = lathe('#1c1c1c', [(.27, -.12), (.3, -.15), (.38, -.165), (.45, -.155), (.476, -.12), (.482, 0), (.476, .12), (.45, .155), (.38, .165), (.3, .15), (.27, .12)], S).tf((0, 0, 0), ax)
    r = np.hypot(t.V[:, 1], t.V[:, 2])
    t.mix('#5b5246', smooth(.4, .48, r) * .5)
    p = [t]
    for i in range(20):
        for e in (-1, 1):
            a = (i + (.5 if e > 0 else 0)) * math.tau / 20
            p.append(b('#262523', (e * .085, .488 * math.sin(a), .488 * math.cos(a)), (.15, .04, .075), (-a + math.pi / 2, 0, 0), .12).tf())
    p += [shiny(lathe('#59656b', [(.285, .1), (.292, .135), (.278, .14), (.262, .1), (.25, .05), (.19, .035), (.15, .075), (.09, .08), (.0001, .08), (.0001, -.02), (.28, -.02)], 32).tf((0, 0, 0), ax), SATIN), cyl(STEEL, (.1, 0, 0), (.075, .08, .075), ax, 16), cyl(INK2, (.145, 0, 0), (.05, .02, .05), ax, 12)]
    p += [cyl(STEEL, (.08, .135 * math.sin(a), .135 * math.cos(a)), (.017, .025, .017), ax, 6) for a in np.arange(8) * math.tau / 8]
    p += [cyl('#0c0d0e', (.047, .22 * math.sin(a), .22 * math.cos(a)), (.028, .006, .028), ax, 12) for a in (np.arange(8) + .5) * math.tau / 8]
    return p + [lathe('#121415', [(1e-4, -.12), (.28, -.12), (.28, -.03), (1e-4, -.03)], 24).tf((0, 0, 0), ax)]


def moto():
    """Sport bike without its wheels; axles at z=.84 and -.8, y=.42."""
    ink, gold, alu, G = '#16191b', '#c9983a', '#8d979b', '#2b4650'
    p = []
    # nose cowl, tinted screen, twin lamps in a dark recess, ram-air slots
    nose = loft('T1', smoothed([(1.115, .012, .93, .96), (1.08, .07, .87, 1.0), (1.0, .125, .82, 1.055), (.88, .17, .79, 1.105), (.76, .195, .8, 1.13), (.64, .2, .84, 1.13), (.56, .19, .9, 1.11)], 15), 22)
    p.append(nose)
    rows = []
    for v in np.linspace(0, 1, 9):
        w = ip(v, [0, .5, 1], [.17, .165, .12])
        rows.append([(w * u, 1.075 + .3 * v - .06 * u * u * (1 - .3 * v), .92 - .5 * v + .05 * math.sin(v * 3.1) - .12 * u * u) for u in np.linspace(-1, 1, 13)])
    s = grid(rows, G, cap=False, closed=False)
    if s.normals()[:, 2].mean() < 0:
        s.F = s.F[:, ::-1]
    h = s.copy()
    h.F = h.F[:, ::-1]
    p += [shiny(s), shiny(h), tube(ink, [rows[-1][0], rows[-1][3], rows[-1][6], rows[-1][9], rows[-1][12]], [.006] * 5, 5, 12)]
    for k in (-1, 1):
        p += [ell(ink, (k * .092, .955, .985), (.1, .046, .085), (.3, k * .6, k * .42), 20, 10), shiny(ell('#eaf6ff', (k * .101, .962, .999), (.082, .031, .084), (.3, k * .6, k * .42), 20, 10)), b(ink, (k * .035, .87, 1.045), (.045, .022, .05), (.2, k * .3, 0), .3)]
    # front mudguard hugging the tyre
    rows = [[(.088 * u, .42 + (.452 - .035 * u ** 4) * math.sin(a), .84 + (.452 - .035 * u ** 4) * math.cos(a)) for u in np.linspace(-1, 1, 9)] for a in np.linspace(.72, 2.4, 18)]
    f = grid(rows, 'T1', cap=False, closed=False)
    if f.normals()[:, 1].mean() < 0:
        f.F = f.F[:, ::-1]
    h = f.copy()
    h.F, h.V = h.F[:, ::-1], (h.V - (0, .42, .84)) * (.97, .985, .985) + (0, .42, .84)
    h.C[:], h.W[:], h.K[:] = rgb(ink), 0, 0
    p += [f, h]
    # tank with filler cap, knee cut-outs
    tank = loft('T1', smoothed([(.47, .07, .98, 1.08), (.4, .15, .95, 1.16), (.27, .195, .9, 1.205), (.12, .2, .87, 1.195), (-.02, .165, .87, 1.15), (-.14, .115, .88, 1.08), (-.24, .085, .9, 1.02)], 17), 24)
    p += [tank, shiny(cyl(alu, (0, 1.208, .22), (.047, .014, .047), (-.02, 0, 0), 20), CHROME), *[cyl(ink, (.036 * math.sin(a), 1.217, .22 + .036 * math.cos(a)), (.005, .004, .005), seg=6) for a in np.arange(6) * math.tau / 6]]
    # side fairing: one curved panel each side, a white slash, a vent with blades, belly
    hi = lambda z: ip(z, [-.16, 0, .2, .4, .6, .86], [.66, .8, .9, .97, .99, .985])
    lo = lambda z: ip(z, [-.16, 0, .2, .4, .52, .64, .76, .86], [.34, .28, .27, .33, .47, .66, .82, .9])
    def xf(y, z):
        return ip(y, [.26, .36, .55, .8, 1.0], [.115, .165, .212, .222, .19]) * (1 - .2 * float(smooth(.55, .9, z)))
    zs = np.linspace(-.16, .86, 26)
    for k in (-1, 1):
        p += skin('T1', zs, lo, hi, xf, k, 14)
        c = lambda z: ip(z, [-.1, .1, .35, .62], [.44, .62, .8, .9])
        p += skin('#f1ece0', np.linspace(-.12, .62, 15), lambda z: c(z) - ip(z, [-.12, .2, .62], [.03, .055, .01]), lambda z: c(z) + ip(z, [-.12, .2, .62], [.03, .055, .01]), xf, k, 4, off=.004)
        p += skin(ink, np.linspace(.12, .44, 8), lambda z: ip(z, [.12, .44], [.45, .58]), lambda z: ip(z, [.12, .44], [.55, .7]), xf, k, 5, off=.0045)
        p += [b('T1', (k * (xf(.57, .28) + .007), .5 + .1 * i / 3 + .02, .19 + i * .06), (.014, .1, .012), (.6, 0, 0), .2) for i in range(4)]
        p += [cyl(alu, (k * (xf(y, z) + .004), y, z), (.011, .008, .011), (0, 0, math.pi / 2), 8) for y, z in ((.9, .5), (.38, .3), (.42, -.08), (.72, .02))]
    p += [loft('T1', [(.42, .08, .3, .38), (.34, .12, .25, .36), (.1, .13, .22, .34), (-.12, .12, .24, .34), (-.2, .09, .27, .33)], 14)]
    # engine, clutch cover, aluminium frame, foot pegs, stand
    p += [b('#3a4247', (0, .56, .04), (.27, .34, .5), bev=.15), b('#4a5358', (0, .76, .16), (.26, .16, .3), (.3, 0, 0), .15)] + [b('#59656b', (0, .68 + i * .035, .19), (.285, .012, .3), (.3, 0, 0), 0) for i in range(5)]
    for k in (-1, 1):
        p += [cyl('#59656b', (k * .15, .5, -.12), (.115, .05, .115), (0, 0, math.pi / 2), 24), cyl('#3a4247', (k * .178, .5, -.12), (.08, .02, .08), (0, 0, math.pi / 2), 20), *[cyl(alu, (k * .178, .5 + .1 * math.sin(a), -.12 + .1 * math.cos(a)), (.009, .012, .009), (0, 0, math.pi / 2), 6) for a in np.arange(8) * math.tau / 8]]
        p += [shiny(tube(alu, [(k * .07, .99, .5), (k * .16, .93, .28), (k * .165, .8, .0), (k * .15, .6, -.24)], [.042, .05, .052, .05], 8, 12, (.55, 1)), SATIN), rod(DARK, (k * .12, .8, -.16), (k * .085, 1.0, -.72), .02, seg=8)]
        p += [plate(alu, [(-.12, .5), (-.24, .52), (-.27, .43), (-.18, .39)], .02, .005, (k * .185, 0, 0)), rod(ink, (k * .19, .43, -.21), (k * .3, .43, -.21), .016, seg=9), rod(alu, (k * .195, .4, -.08), (k * .24, .4, -.08), .009, seg=6), rod(alu, (k * .195, .42, -.2), (k * .195, .4, -.08), .008, seg=6)]
        # swing arm
        p += [plate(alu, [(-.18, .56), (-.18, .46), (-.72, .37), (-.88, .38), (-.88, .46), (-.72, .48)], .034, .01, (k * .118, 0, 0)), cyl(ink, (k * .14, .42, -.8), (.028, .02, .028), (0, 0, math.pi / 2), 8), b(ink, (k * .13, .42, -.88), (.03, .045, .04), bev=.2)]
        # forks: gold tubes, steel sliders, radial calipers, brake hoses
        p += [shiny(rod(gold, (k * .115, 1.1, .5), (k * .115, .66, .72), .031, seg=14), CHROME), shiny(rod(alu, (k * .115, .7, .7), (k * .115, .42, .84), .024, seg=12), CHROME), b(ink, (k * .115, .43, .835), (.05, .09, .07), (.46, 0, 0), .3), b(gold, (k * .108, .53, .7), (.045, .12, .06), (.46, 0, 0), .25), tube(ink, [(k * .12, .58, .69), (k * .15, .8, .62), (k * .1, 1.05, .56)], [.006] * 3, 5, 10)]
        p += [b(ink, (k * .115, y, z), (.075, .035, .075), (.46, 0, 0), .2) for y, z in ((1.08, .51), (.93, .585))]
        # clip-on bars, grips with ridges, levers, mirrors
        p += [rod(ink, (k * .13, 1.14, .5), (k * .28, 1.15, .42), .016, seg=8), rod('#22272a', (k * .26, 1.15, .43), (k * .4, 1.14, .355), .022, seg=12), *[torus('#0f1112', (k * (.285 + i * .02), 1.149 - i * .0014, .417 - i * .0107), .022, .004, (0, k * .49, math.pi / 2), 10, 4) for i in range(6)], rod(alu, (k * .395, 1.14, .358), (k * .42, 1.139, .345), .018, seg=10), tube(alu, [(k * .25, 1.15, .47), (k * .33, 1.155, .47), (k * .42, 1.14, .42)], [.008, .009, .006], 6, 8, (1, .6)), b(ink, (k * .235, 1.16, .455), (.05, .045, .05), (0, k * .5, 0), .3)]
        p += [tube(ink, [(k * .15, 1.12, .74), (k * .24, 1.22, .74), (k * .31, 1.26, .7)], [.011, .009, .009], 7, 8), ell(ink, (k * .35, 1.28, .69), (.085, .042, .03), (0, k * .25, k * .12), 16, 9), shiny(ell('#9fc3c9', (k * .349, 1.28, .672), (.074, .034, .016), (0, k * .25, k * .12), 16, 8), CHROME)]
        p += [rod(ink, (k * .06, 1.01, -.98), (k * .14, 1.0, -.99), .008, seg=6), shiny(ell(AMBER, (k * .155, 1.0, -.99), (.03, .018, .022), seg=12, rows=7)), rod(ink, (k * .19, .8, .66), (k * .225, .8, .66), .008, seg=6), shiny(ell(AMBER, (k * .235, .8, .66), (.02, .018, .034), seg=12, rows=7))]
    p += [b(ink, (0, 1.125, .5), (.26, .035, .09), (.1, 0, 0), .3), cyl(alu, (0, 1.147, .49), (.024, .012, .024), seg=12), rod(RED, (0, .88, -.3), (0, .58, -.42), .028, seg=10)] + [torus(RED, (0, .85 - i * .035, -.312 - i * .014), .04, .01, (-.38, 0, 0), 14, 5) for i in range(7)]
    # instruments
    p += [b(ink, (0, 1.16, .6), (.19, .1, .04), (-.7, 0, 0), .3), b('#0c0e0f', (0, 1.176, .586), (.16, .075, .006), (-.7, 0, 0), .1), b('#7be0ff', (0, 1.182, .5805), (.1, .03, .003), (-.7, 0, 0), 0)]
    # chain, sprocket, disc guard
    p += [rod('#4a4440', (-.095, .57, -.18), (-.095, .53, -.8), .009, seg=5), rod('#4a4440', (-.095, .43, -.18), (-.095, .31, -.8), .009, seg=5), cyl('#59656b', (-.095, .42, -.8), (.115, .01, .115), (0, 0, math.pi / 2), 26), b(ink, (-.098, .585, -.48), (.03, .015, .5), (.06, 0, 0), .3)]
    # seat, tail with stripe, lamp, plate holder
    p += [loft('#26211f', smoothed([(-.16, .08, .94, 1.0), (-.24, .125, .93, 1.02), (-.38, .15, .93, 1.02), (-.52, .14, .95, 1.05), (-.6, .11, .98, 1.09)], 10), 18, 3), loft('T1', smoothed([(-.5, .1, .92, .99), (-.62, .135, .95, 1.06), (-.78, .125, 1.0, 1.1), (-.94, .09, 1.06, 1.15), (-1.08, .05, 1.11, 1.175), (-1.14, .02, 1.14, 1.17)], 13), 20), loft('#26211f', [(-.63, .05, 1.05, 1.08), (-.68, .1, 1.05, 1.115), (-.84, .085, 1.09, 1.15), (-.92, .04, 1.12, 1.155)], 14, 3)]
    p += [shiny(b('#ff3a30', (0, 1.115, -1.085), (.12, .03, .05), (.3, 0, 0), .35, 2)), tube(ink, [(0, 1.03, -.84), (0, .94, -1.0), (0, .82, -1.08)], [.03, .022, .02], 7, 8), b('#e9e6dc', (0, .84, -1.1), (.2, .13, .01), (.35, 0, 0), .1), b(ink, (0, .84, -1.092), (.215, .145, .01), (.35, 0, 0), .1)]
    # rear hugger and exhaust: four headers into one big can
    rows = [[(.1 * u, .42 + (.45 - .03 * u ** 4) * math.sin(a), -.8 + (.45 - .03 * u ** 4) * math.cos(a)) for u in np.linspace(-1, 1, 7)] for a in np.linspace(.55, 1.75, 11)]
    f = grid(rows, ink, cap=False, closed=False)
    if f.normals()[:, 1].mean() < 0:
        f.F = f.F[:, ::-1]
    h = f.copy()
    h.F = h.F[:, ::-1]
    p += [f, h, *[shiny(tube(STEEL, [(x, .72, .34), (x, .5, .42), (x * .8, .3, .3), (x * .4 + .02, .27, .08)], [.02] * 4, 8, 12), CHROME) for x in (-.09, -.03, .03, .09)]]
    p += [shiny(tube(STEEL, [(.02, .27, .08), (.1, .27, -.16), (.17, .36, -.38), (.2, .5, -.52)], [.03, .032, .034, .036], 10, 14), CHROME), shiny(loft('#59656b', [(0, .045, -.045, .045), (.03, .068, -.075, .075), (.4, .072, -.082, .082), (.44, .06, -.066, .066)], 18), SATIN).tf((0, 0, 0), (0, math.pi, 0)).tf((.21, .5, -.52), (.42, 0, 0)), torus(ink, (.21, .672, -.9), .062, .012, (math.pi / 2 + .42, 0, 0), 18, 6), cyl('#070808', (.21, .682, -.925), (.045, .012, .045), (math.pi / 2 + .42, 0, 0), 16), b(ink, (.17, .78, -.72), (.02, .24, .03), (.2, 0, 0), .2)]
    return p


def motowheel():
    """Slick road tyre with cut grooves, cast rim with ten thin spokes, a drilled disc on both sides."""
    ax, S = (0, 0, -math.pi / 2), 48
    half_ = [(.292, .05), (.315, .066), (.35, .078), (.38, .073), (.402, .055), (.415, .03)]
    t = lathe('#1b1b1c', [(r, -x) for r, x in half_] + [(.42, 0)] + [(r, x) for r, x in half_[::-1]], S).tf((0, 0, 0), ax)
    r = np.hypot(t.V[:, 1], t.V[:, 2])
    t.mix('#34322f', smooth(.39, .42, r) * .6)
    p = [t]
    for i in range(12):
        for e in (-1, 1):
            a = (i + .25 * e) * math.tau / 12
            p.append(b('#0a0a0b', (e * .032, .4125 * math.sin(a), .4125 * math.cos(a)), (.05, .008, .012), (-a + math.pi / 2, e * .6, e * .45), 0))
    p += [shiny(lathe('#23282b', [(.27, -.045), (.294, -.058), (.3, -.05), (.3, .05), (.294, .058), (.27, .045), (.262, 0)], 40).tf((0, 0, 0), ax), SATIN)] + [torus('#c9983a', (k * .058, 0, 0), .293, .004, ax, 40, 5) for k in (-1, 1)]
    for i in range(5):
        for e in (-.16, .16):
            a = i * math.tau / 5 + e
            q = lambda r, a: (0, r * math.sin(a), r * math.cos(a))
            p.append(shiny(tube('#23282b', [q(.04, a), q(.15, a), q(.272, a + e * .5)], [.026, .017, .02], 8, 6, (1.2, .8)), SATIN))
    p += [cyl('#3a4247', (0, 0, 0), (.05, .2, .05), ax, 18)]
    for k in (-1, 1):
        p += [shiny(lathe(STEEL, [(.105, -.004), (.18, -.004), (.18, .004), (.105, .004)], 36).tf((k * .082, 0, 0), ax), CHROME), *[rod('#59656b', (k * .08, .045 * math.sin(a), .045 * math.cos(a)), (k * .082, .112 * math.sin(a), .112 * math.cos(a)), .01, seg=5) for a in np.arange(5) * math.tau / 5]]
        p += [cyl('#101213', (k * .0865, q * math.sin(a + q * 9), q * math.cos(a + q * 9)), (.0055, .002, .0055), ax, 6) for a in np.arange(12) * math.tau / 12 for q in (.125, .16)]
    return p


def build():
    for f, ao in ((carbody, .55), (carglass, 0), (carsteer, .2), (wheel, .4), (bumper, .4), (hood, .3), (cardoor, .3), (spoiler, 0), (armored, .6), (armorwheel, .4), (moto, .5), (motowheel, .3)):
        model(f.__name__, finish(f()), ao, .6)
    # wrecks in the street, far away
    for n, t in (('carbody', 1300), ('bumper', 260), ('hood', 260)):
        simpler(n, n + '3', t)
    for n, t in (('carbody', 4200), ('wheel', 520), ('moto', 6500), ('motowheel', 900), ('armored', 6500), ('armorwheel', 900)):
        simpler(n, n + '2', t)
