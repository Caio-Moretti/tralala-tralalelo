"""Things with an engine. Bodies face +z and stand on y=0; wheels are separate so they can turn.
T1 = paint. Glass is its own model, drawn see-through by the game."""
import math
import numpy as np
from lib import *
from props import noise, STEEL, DARK

RED, AMBER, SEAT = '#b5342f', '#f0a53c', '#3d3532'


def b(c, p, s, r=(0, 0, 0), bev=.15, seg=1):
    return box(c, p, s, r, bev, seg)


def lowbody(rust=.9):
    def arch(c, r=.52, y=.42):
        return [(c + r * math.cos(a), max(.3, y + r * math.sin(a))) for a in np.linspace(math.pi, 0, 9)]
    low = [(-2.1, .42), *arch(-1.4), *arch(1.4), (2.08, .42), (2.12, .62), (2.04, .84), (1.6, .93), (.95, .97), (-1.75, .99), (-2.05, .95), (-2.12, .7)]
    g = blend([plate('T1', low, 1.96, .09, res=3)], .05, 2100, 'T1', 1)
    x, y, z = g.V.T
    g.V[:, 0] *= 1 - .1 * smooth(1.5, 2.2, np.abs(z)) - .05 * smooth(.75, 1.05, y)
    if rust:
        noise(g, '#7a4630', .42, 1.25, 1.9, rust)
    g.mix('#6b5a48', smooth(.62, .3, y) * .7)
    return g


def wx(y):
    return .84 * (1 - .22 * smooth(1.0, 1.7, y))


def carbody():
    """Hatchback with an open cabin: pillars, roof, seats, dashboard and steering wheel."""
    p = [lowbody()]
    roof = blend([plate('T1', [(-1.36, 1.6), (-1.3, 1.67), (-.2, 1.71), (.36, 1.65), (.44, 1.6)], 1.32, .04, res=2)], .04, 420, 'T1', 1)
    noise(roof, '#7a4630', .5, 1.4, 2.0, .7)
    p.append(roof)
    for k in (-1, 1):
        for a, c, r in (((wx(1.0), 1.0, 1.0), (wx(1.62), 1.63, .4), .035), ((wx(1.0), 1.0, -.57), (wx(1.64), 1.65, -.57), .04), ((wx(1.0), .98, -1.92), (wx(1.6), 1.62, -1.36), .05)):
            p.append(rod('T1', (k * a[0], a[1], a[2]), (k * c[0], c[1], c[2]), r, seg=7))
        p.append(rod('T1', (k * wx(1.62), 1.63, .4), (k * wx(1.6), 1.63, -1.36), .04, seg=7))
        p += [b(DARK, (k * .985, .88, -.35), (.02, .035, .2), bev=.3), b(('T1', .55), (k * .985, .7, .02), (.008, .5, .015), bev=0), b(('T1', .55), (k * .985, .7, .92), (.008, .4, .015), bev=0)]
        p += [ell('#fff0c4', (k * .66, .75, 2.02), (.2, .11, .08), (0, k * .25, 0), 14, 8), torus(STEEL, (k * .66, .75, 2.04), .2, .02, (math.pi / 2, 0, 0), 16, 4), b(RED, (k * .74, .82, -2.09), (.26, .15, .06), bev=.3), b(AMBER, (k * .74, .72, -2.095), (.2, .05, .06), bev=.3)]
        # front seats
        p += [b(SEAT, (k * .38, 1.0, -.1), (.5, .16, .5), bev=.4), b(SEAT, (k * .38, 1.24, -.36), (.48, .56, .15), (-.18, 0, 0), .4), b('#5a4e49', (k * .38, 1.5, -.43), (.24, .13, .1), (-.18, 0, 0), .4)]
    p += [b(SEAT, (0, 1.0, -.95), (1.34, .16, .46), bev=.4), b(SEAT, (0, 1.2, -1.2), (1.34, .46, .15), (-.2, 0, 0), .4)]
    p += [b('#2a2d2f', (0, 1.02, .72), (1.5, .16, .34), bev=.35), b('#e9e2d2', (.38, 1.08, .56), (.3, .08, .02), (-.5, 0, 0), .2), torus('#1b1d1e', (.38, 1.13, .38), .17, .022, (-1.05, 0, 0), 18, 6), rod('#1b1d1e', (.38, 1.13, .38), (.38, 1.04, .56), .022, seg=6), b('#1b1d1e', (.38, 1.13, .38), (.3, .03, .03), (-1.05, 0, 0))]
    p += [b(DARK, (0, .72, 2.07), (.78, .15, .05), bev=.2)] + [b(STEEL, (0, .68 + i * .04, 2.1), (.74, .012, .02), bev=0) for i in range(3)]
    return p + [rod(DARK, (-.62, 1.64, -.3), (-.68, 2.1, -.75), .01, seg=4), b(DARK, (.0, 1.53, .4), (.2, .06, .02), (.2, 0, 0), .3)]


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
    """Lies along x, centred on the axle, outer side at +x."""
    p = [torus('#242122', (0, 0, 0), .29, .13, (0, 0, math.pi / 2), 22, 8), cyl(STEEL, (.03, 0, 0), (.2, .16, .2), (0, 0, math.pi / 2), 16), cyl(DARK, (.12, 0, 0), (.06, .02, .06), (0, 0, math.pi / 2), 8)]
    p += [cyl(DARK, (.115, .13 * math.sin(a), .13 * math.cos(a)), (.032, .012, .032), (0, 0, math.pi / 2), 6) for a in np.arange(5) * math.tau / 5]
    return p + [b('#171516', (0, .41 * math.sin(a), .41 * math.cos(a)), (.2, .035, .07), (-a + math.pi / 2, 0, 0), 0) for a in np.arange(16) * math.tau / 16]


def bumper():
    """Centred on the origin, looks towards +z."""
    return [b(DARK, (0, 0, 0), (1.8, .24, .16), bev=.35, seg=2), b('#f1ead2', (0, 0, .09), (.44, .13, .015), bev=.2)]


def hood():
    g = blend([plate('T1', [(-.62, .0), (-.62, .05), (0, .035), (.5, -.03), (.52, -.08)], 1.62, .02, res=2)], .04, 360, 'T1', 1)
    noise(g, '#7a4630', .4, 1.3, 1.9, .8)
    return [g, b(('T1', .6), (0, .055, -.1), (.5, .03, .5), bev=.3)]


def cardoor():
    """Left door skin with mirror, hinge side at the origin, outer side at +x."""
    return [b('T1', (0, 0, -.47), (.05, .56, .92), bev=.25), b(DARK, (.035, .16, -.78), (.02, .035, .18), bev=.3), b('T1', (.09, .33, -.12), (.17, .12, .1), bev=.35), b('#9fc3c9', (.09, .33, -.175), (.13, .085, .01), bev=0)]


def spoiler():
    return [b('#1b1d1e', (0, .22, 0), (1.62, .04, .3), (-.12, 0, 0), .3), *[b('#1b1d1e', (k * .6, .1, 0), (.05, .22, .16)) for k in (-1, 1)], *[b('#f4eee0', (k * .2, .012, 3.0), (.16, .006, .9), bev=0) for k in (-1, 1)]]


def armored():
    """Black armoured truck: slanted plates, slit windows, ram bar, rivets, skirts over the wheels."""
    K, K2, P = '#16191b', '#23282b', '#0d0f10'
    side = [(-2.3, .55), (-2.36, 1.15), (-2.1, 2.05), (.35, 2.1), (.98, 1.42), (2.1, 1.3), (2.36, .95), (2.3, .5)]
    g = blend([plate(K, side, 2.0, .06, res=3)], .06, 1500, K, 1)
    g.V[:, 0] *= 1 - .16 * smooth(1.2, 2.1, g.V[:, 1])
    p = [g]
    for k in (-1, 1):
        p += [b(K2, (k * 1.03, .98, 0), (.06, .52, 4.3), (0, 0, k * .06), .2), b(K2, (k * .95, 1.66, -1.2), (.05, .5, 1.6), (0, 0, k * .27), .2), b(K2, (k * .95, 1.66, .0), (.05, .5, .7), (0, 0, k * .27), .2)]
        p += [b('#3f5d68', (k * .985, 1.74, z), (.05, .11, l), (0, 0, k * .27), .2) for z, l in ((-1.25, 1.0), (.02, .42))]
        p += [ell('#5b656a', (k * (1.065 - .001 * i), 1.18, -2.0 + i * .5), (.022, .022, .022), seg=7, rows=5) for i in range(9)] + [ell('#5b656a', (k * 1.07, .78, -2.0 + i * .5), (.022, .022, .022), seg=7, rows=5) for i in range(9)]
        p += [b('#fff0c4', (k * .7, 1.04, 2.33), (.3, .13, .08), bev=.3), b(P, (k * .7, 1.04, 2.38), (.34, .025, .03)), b(RED, (k * .78, 1.08, -2.38), (.22, .12, .06), bev=.3)]
        p += [rod(P, (k * .5, .5, 2.5), (k * .5, 1.35, 2.46), .05, seg=9)]
    p += [b('#3f5d68', (0, 1.76, .68), (1.36, .16, .05), (-.83, 0, 0), .2), b(P, (0, 1.76, .7), (.05, .24, .06), (-.83, 0, 0)), b('#3f5d68', (0, 1.72, -2.22), (.8, .12, .05), (.28, 0, 0), .2)]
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
    for f, ao in ((carbody, .55), (carglass, 0), (wheel, .4), (bumper, .4), (hood, .3), (cardoor, .3), (spoiler, 0), (armored, .6), (armorwheel, .4), (moto, .5), (motowheel, .3)):
        model(f.__name__, f(), ao, .6)
    for n, t in (('carbody', 2100), ('wheel', 420)):
        simpler(n, n + '2', t)
