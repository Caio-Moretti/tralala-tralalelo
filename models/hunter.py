"""The Seeker: a hooded giant with one huge eye. Its arms are the ones of Siren Head, reused by the game."""
from lib import *

ROBE, WORN, DEEP, ROPE, BONE = '#2b2723', '#4a4138', '#070606', '#7d6644', '#c9bda0'
EYE = np.array((0, 2.6, .12))


def robe():
    n, rows = 96, []
    for y in np.linspace(.03, 2.36, 60):
        r = float(np.interp(y, [0, .25, .7, 1.25, 1.7, 2.0, 2.18, 2.36], [.7, .6, .49, .385, .4, .41, .33, .19]))
        wide = float(np.interp(y, [1.3, 2.0, 2.2, 2.36], [1, 1.32, 1.28, 1]))
        fold = float(smooth(2.1, .2, y))
        row = []
        for a in np.linspace(0, math.tau, n, endpoint=False):
            f = math.sin(a * 11 + 1.6 * math.sin(y * 2.3) + math.sin(a * 2)) * .5 + .5
            q = r * (1 + (.17 * f ** 2 - .06) * fold + .02 * math.sin(a * 5 + y * 9))
            # the hem is torn in long strips
            hem = .2 * max(0, math.sin(a * 7 + 1) * math.sin(a * 16 + 2)) + .06 * max(0, math.sin(a * 41))
            row.append((math.sin(a) * q * wide, y + hem * float(smooth(.5, .03, y)), math.cos(a) * q * .92 - .05 * float(smooth(1.2, 2.3, y))))
        rows.append(row)
    g = grid(rows, ROBE, cap=False)
    x, y, z = g.V.T
    a = np.arctan2(x, z)
    fold = np.sin(a * 11 + 1.6 * np.sin(y * 2.3) + np.sin(a * 2)) * .5 + .5
    g.mix(WORN, fold ** 3 * .55).mix(DEEP, (1 - fold) ** 4 * .7 * smooth(2.1, .6, y)).mix('#5b4c3a', smooth(.55, .05, y) * .6)
    # inside of the hem, so the robe is not hollow from below
    under = lathe(DEEP, [(.0001, .5), (.3, .42), (.52, .2)], 40)
    under.F = under.F[:, ::-1]
    return [g, under]


def hood():
    outer = [ell(ROBE, (0, 2.62, -.04), (.37, .42, .37)), tube(ROBE, [(0, 2.9, -.05), (0, 3.02, -.2), (.03, 2.98, -.42)], [.25, .16, .04], 14, 14),
             tube(ROBE, [(-.3, 2.28, .12), (-.33, 2.62, .2), (-.19, 2.93, .22), (0, 3.02, .22), (.19, 2.93, .22), (.33, 2.62, .2), (.3, 2.28, .12)], [.05, .06, .065, .07, .065, .06, .05], 10, 40),
             ell(ROBE, (0, 2.25, -.03), (.4, .16, .3))]
    g = blend(outer, .014, 5200, ROBE, 2, cut=[ell(DEEP, (0, 2.6, .24), (.25, .31, .4))])
    x, y, z = g.V.T
    q = np.linalg.norm((g.V - np.array((0, 2.6, .24))) / np.array((.25, .31, .4)), axis=1)
    f = np.sin(x * 26 + 5 * np.sin(y * 6)) * .5 + .5
    g.mix(WORN, f ** 3 * .5).mix(DEEP, smooth(1.09, 1.03, q))
    return g


def trinkets():
    p = [tube(ROPE, [(math.sin(a) * .415, 1.3 + .02 * math.sin(a * 3), math.cos(a) * .385) for a in np.linspace(0, math.tau, 41)], [.028] * 41, 8, 90, round_ends=False)]
    p[0].mix('#3c2e1c', (np.sin(np.arctan2(p[0].V[:, 0], p[0].V[:, 2]) * 60 + p[0].V[:, 1] * 90) * .5 + .5) ** 2 * .7)
    p += [tube(ROPE, [(.1, 1.29, .39), (.14, 1.05, .43), (.12, .78 , .47)], [.022, .02, .026], 7, 14)]
    # little bones of whoever was found before
    for i, a in enumerate(np.linspace(-.95, .95, 7)):
        c = np.array((math.sin(a) * .43, 2.02 - .2 * math.cos(a), .3 + .1 * math.cos(a)))
        s = .05 + .012 * (i % 2)
        p += [ell(BONE, c, (s, s * 1.15, s), seg=12, rows=9), ell(BONE, c + (0, -s * .95, .012), (s * .6, s * .45, s * .6), seg=9, rows=6)]
        p += [ell(DEEP, c + (k * s * .4, .004, s * .84), (s * .25, s * .3, s * .2), seg=7, rows=5) for k in (-1, 1)]
    p.append(tube(ROPE, [(math.sin(a) * .42, 2.07 - .2 * math.cos(a), .27 + .1 * math.cos(a)) for a in np.linspace(-1.25, 1.25, 17)], [.01] * 17, 6, 34))
    return p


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


def sleeve(k):
    t = tube(ROBE, [(0, .05, 0), (k * .05, -.12, -.01), (k * .08, -.34, -.02), (k * .1, -.56, -.02)], [.13, .15, .16, .2], 28, 26, round_ends=False)
    a = np.arctan2(t.V[:, 0] - k * .07, t.V[:, 2])
    t.V[:, 1] += np.where(t.V[:, 1] < -.5, .08 * np.sin(a * 5), 0)
    t.mix(WORN, (np.sin(a * 8 + t.V[:, 1] * 6) * .5 + .5) ** 3 * .6)
    return [t]


def build():
    model('hunter', [*robe(), hood(), *trinkets()], .7, .2)
    model('huntereye', eye(), 0)
    model('hunterlid', lid(1), .3, .1)
    model('hunterlid2', lid(-1), .3, .1)
    model('huntersleeveL', sleeve(-1), .5, .12)
    model('huntersleeveR', sleeve(1), .5, .12)
