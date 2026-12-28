"""Things with an engine. Bodies face +z and stand on y=0; wheels are separate so they can turn.
T1 = paint. Glass is its own model, drawn see-through by the game."""
import math
import numpy as np
from lib import *
from props import noise, STEEL, DARK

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


def armored():
    """Black armoured truck: slanted plates, slit windows, ram bar, rivets, skirts over the wheels."""
    K, K2, P = '#1d2225', '#2a3134', '#0d0f10'
    side = [(-2.3, .55), (-2.36, 1.15), (-2.1, 2.05), (.35, 2.1), (.98, 1.42), (2.1, 1.3), (2.36, .95), (2.3, .5)]
    g = blend([plate(K, side, 2.0, .06, res=3)], .06, 1500, K, 1)
    g.V[:, 0] *= 1 - .16 * smooth(1.2, 2.1, g.V[:, 1])
    p = [g]
    for k in (-1, 1):
        p += [b(K2, (k * 1.03, .98, 0), (.06, .52, 4.3), (0, 0, k * .06), .2), b(K2, (k * .95, 1.66, -1.2), (.05, .5, 1.6), (0, 0, k * .27), .2), b(K2, (k * .95, 1.66, .0), (.05, .5, .7), (0, 0, k * .27), .2)]
        p += [b('#3f5d68', (k * .985, 1.74, z), (.05, .11, l), (0, 0, k * .27), .2) for z, l in ((-1.25, 1.0), (.02, .42))]
        p += [ell('#5b656a', (k * (1.065 - .001 * i), 1.18, -2.0 + i * .5), (.022, .022, .022), seg=7, rows=5) for i in range(9)] + [ell('#5b656a', (k * 1.07, .78, -2.0 + i * .5), (.022, .022, .022), seg=7, rows=5) for i in range(9)]
        p += [shiny(b('#dfe6e6', (k * .7, 1.04, 2.33), (.32, .15, .08), bev=.3), CHROME), shiny(ell('#fff6dc', (k * .7, 1.04, 2.37), (.09, .06, .03), seg=16, rows=8)), b(P, (k * .7, 1.04, 2.38), (.34, .025, .03)), b(RED, (k * .78, 1.08, -2.38), (.22, .12, .06), bev=.3)]
        p += [rod(P, (k * .5, .5, 2.5), (k * .5, 1.35, 2.46), .05, seg=9)]
    p += [b('#3f5d68', (0, 1.76, .68), (1.36, .16, .05), (-.83, 0, 0), .2), b(P, (0, 1.76, .7), (.05, .24, .06), (-.83, 0, 0)), b('#3f5d68', (0, 1.72, -2.22), (.8, .12, .05), (.28, 0, 0), .2)]
    for k in (-1, 1):
        # doors with hinges and handles, mirrors, steps, tow hooks, scratches down to the metal
        for z in (-.62, .42):
            p += [b(P, (k * 1.062, .98, z), (.012, .5, .014), (0, 0, k * .06), 0), b(P, (k * .985, 1.66, z), (.014, .5, .014), (0, 0, k * .27), 0)]
        p += [b(STEEL, (k * 1.075, 1.12, -.46), (.02, .035, .16), bev=.3), *[b(P, (k * 1.07, y, .44), (.03, .09, .05), bev=.3) for y in (.84, 1.14)]]
        p += [rod(P, (k * .96, 1.45, .74), (k * 1.17, 1.56, .78), .018, seg=6), b(K2, (k * 1.2, 1.58, .78), (.13, .22, .07), bev=.35, seg=2), shiny(b('#a9bcc2', (k * 1.2, 1.58, .742), (.1, .18, .006), bev=.1), CHROME)]
        p += [b(P, (k * 1.06, .6, -.1), (.16, .04, 1.3), bev=.3), torus(STEEL, (k * .72, .6, 2.46), .06, .018, (0, 0, math.pi / 2), 14, 6)]
        p += [b('#6d777b', (k * (1.063 + .0005 * i), 1.02 + .05 * math.sin(i * 2.3), -1.7 + i * .43), (.006, .008, .1 + .05 * math.sin(i * 5)), (.3 * math.sin(i * 3.1), 0, 0), 0) for i in range(9)]
    p += [rod(P, (-.95, y, 2.52), (.95, y, 2.52), .05, seg=9) for y in (.62, .95, 1.28)] + [b(K2, (0, .62, 2.36), (1.9, .34, .14), bev=.25), b(K2, (0, .62, -2.36), (1.9, .34, .14), bev=.25)]
    p += [b(K2, (0, 2.13, -.9), (1.1, .06, 1.5), bev=.3), cyl(P, (0, 2.2, -.7), (.34, .1, .34), seg=16), rod(P, (.4, 2.1, -1.8), (.42, 2.9, -1.95), .012, seg=4), b(K2, (0, 1.37, 1.55), (1.3, .05, .9), (.1, 0, 0), .3)]
    return p


def armorwheel():
    p = [torus('#141314', (0, 0, 0), .33, .16, (0, 0, math.pi / 2), 22, 8), cyl('#23282b', (.08, 0, 0), (.3, .16, .3), (0, 0, math.pi / 2), 16), cyl('#3a4247', (.17, 0, 0), (.12, .04, .12), (0, 0, math.pi / 2), 10)]
    p += [ell('#5b656a', (.165, .22 * math.sin(a), .22 * math.cos(a)), (.025,) * 3, seg=6, rows=4) for a in np.arange(8) * math.tau / 8]
    return p + [b('#0f0e0f', (0, .475 * math.sin(a), .475 * math.cos(a)), (.28, .05, .09), (-a + math.pi / 2, 0, 0), 0) for a in np.arange(14) * math.tau / 14]


def moto():
    """Sport bike without its wheels; axles at z=.84 and -.8, y=.42."""
    ink, gold, lamp = '#1d2124', '#d2a03c', '#eaf6ff'
    p = [blend([ell('T1', (0, 1.02, .16), (.2, .16, .34)), ell('T1', (0, 1.0, -.1), (.13, .12, .22))], .025, 900, 'T1', 2)]
    # nose and side fairings: one skin that narrows towards the front, with a white slash
    p += [blend([ell('T1', (0, .98, .68), (.19, .2, .27), (.35, 0, 0)), ell('T1', (0, .92, .9), (.09, .09, .13), (.35, 0, 0))], .025, 800, 'T1', 2)]
    for k in (-1, 1):
        p += [plate('T1', [(.8, .98), (.42, 1.06), (.1, .9), (-.12, .62), (-.02, .42), (.3, .3), (.5, .42), (.62, .74)], .05, .02, (k * .2, 0, 0), (0, k * -.1, 0)),
              plate('#f4efe2', [(.56, .93), (.3, .95), (-.02, .6), (.1, .56), (.34, .84)], .02, .006, (k * .232, 0, 0), (0, k * -.1, 0)),
              plate(ink, [(.4, .58), (.16, .62), (.12, .5), (.34, .44)], .02, .005, (k * .236, 0, 0), (0, k * -.1, 0))]
    p += [plate(ink, [(.46, .34), (-.3, .3), (-.42, .42), (-.1, .5), (.4, .46)], .3, .03)]
    # engine and frame
    p += [b('#3a4247', (0, .6, .06), (.3, .34, .46), bev=.2), b('#59656b', (0, .72, -.2), (.24, .2, .22), bev=.25)] + [cyl(STEEL, (k * .19, .52, -.06), (.1, .05, .1), (0, 0, math.pi / 2), 16) for k in (-1, 1)]
    p += [rod(DARK, (k * .15, .98, .42), (k * .15, .6, -.3), .035, seg=8) for k in (-1, 1)] + [rod('#8d979b', (k * .13, .54, -.24), (k * .13, .42, -.8), .036, .028, seg=8) for k in (-1, 1)] + [rod(RED, (0, .92, -.32), (0, .56, -.42), .045, seg=10)]
    p += [rod(DARK, (k * .1, .74, -.24), (k * .08, 1.02, -.78), .022, seg=8) for k in (-1, 1)]
    # golden forks, brake calipers, low bars, mirrors
    p += [rod(gold, (k * .125, 1.08, .52), (k * .125, .66, .72), .036, seg=10) for k in (-1, 1)] + [rod(STEEL, (k * .125, .7, .7), (k * .125, .42, .84), .027, seg=10) for k in (-1, 1)] + [b(RED, (k * .1, .56, .72), (.05, .13, .08), (.4, 0, 0)) for k in (-1, 1)]
    p += [rod(STEEL, (-.18, 1.14, .5), (.18, 1.14, .5), .024, seg=8)] + [rod(ink, (k * .16, 1.15, .5), (k * .4, 1.13, .34), .027, seg=10) for k in (-1, 1)] + [rod(STEEL, (k * .34, 1.17, .42), (k * .42, 1.14, .5), .008, seg=5) for k in (-1, 1)]
    p += [rod(ink, (k * .15, 1.14, .72), (k * .33, 1.27, .66), .012, seg=6) for k in (-1, 1)] + [b(ink, (k * .36, 1.29, .65), (.14, .08, .04), (0, k * .2, 0), .4, 2) for k in (-1, 1)] + [b('#9fc3c9', (k * .358, 1.29, .626), (.11, .055, .006), (0, k * .2, 0), 0) for k in (-1, 1)]
    # smoked screen, slanted lamps, dials
    p += [ell('#2b4650', (0, 1.17, .62), (.155, .17, .2), (-.5, 0, 0)), b(ink, (0, 1.15, .46), (.2, .09, .05), (-.5, 0, 0), .3), b('#7be0ff', (0, 1.16, .432), (.13, .05, .006), (-.5, 0, 0), 0)]
    p += [ell(lamp, (k * .09, .96, .915), (.065, .028, .05), (.3, k * .5, k * .35), 14, 8) for k in (-1, 1)]
    # seat, raised tail with its light, twin exhausts, mudguards
    p += [b(SEAT, (0, 1.0, -.36), (.29, .1, .44), (.05, 0, 0), .45, 2), b(SEAT, (0, 1.1, -.68), (.2, .08, .24), (.22, 0, 0), .45, 2)]
    p += [blend([ell('T1', (0, 1.03, -.66), (.15, .09, .3), (.24, 0, 0)), ell('T1', (0, 1.11, -.9), (.09, .05, .16), (.24, 0, 0))], .02, 500, 'T1', 2), b('#ff3a30', (0, 1.12, -1.05), (.13, .035, .03), bev=.3)]
    for k in (-1, 1):
        p += [tube(STEEL, [(k * .12, .42, .22), (k * .17, .34, -.1), (k * .2, .5, -.42), (k * .2, .74, -.62)], [.03, .034, .036, .04], 9, 16), rod(ink, (k * .2, .7, -.58), (k * .21, .92, -.96), .066, .058, seg=14), rod('#8d979b', (k * .21, .91, -.94), (k * .211, .935, -.985), .045, seg=12)]
    arc = lambda z, y, r, a0, a1, t: [(z + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(a0, a1, 9)] + [(z + (r - t) * math.cos(a), y + (r - t) * math.sin(a)) for a in np.linspace(a1, a0, 9)]
    p += [plate('T1', arc(.84, .42, .47, .35, 2.5, .025), .19, .008), plate(ink, arc(-.8, .42, .485, .9, 2.4, .025), .2, .008)]
    return p


def motowheel():
    ax = (0, 0, math.pi / 2)
    p = [torus('#1b1a1b', (0, 0, 0), .33, .09, ax, 30, 10, squash=1.15), torus('#d2a03c', (0, 0, 0), .262, .022, ax, 28, 6), cyl('#2a2e31', (0, 0, 0), (.06, .2, .06), ax, 12)]
    p += [box('#2a2e31', (0, .15 * math.sin(a), .15 * math.cos(a)), (.045, .045, .24), (-a, 0, 0), .2, 1) for a in np.arange(5) * math.tau / 5]
    return p + [torus(STEEL, (k * .085, 0, 0), .15, .022, ax, 24, 4, squash=.2) for k in (-1, 1)]


def build():
    for f, ao in ((carbody, .55), (carglass, 0), (carsteer, .2), (wheel, .4), (bumper, .4), (hood, .3), (cardoor, .3), (spoiler, 0), (armored, .6), (armorwheel, .4), (moto, .5), (motowheel, .3)):
        model(f.__name__, finish(f()), ao, .6)
    for n, t in (('carbody', 4200), ('wheel', 520)):
        simpler(n, n + '2', t)
