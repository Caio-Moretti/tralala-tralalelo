from lib import *

SKIN, DARK, RUST, STEEL = '#8a6a52', '#4d382c', '#8c4a2a', '#7d776d'


def flesh(g):
    x, y, z = g.V.T
    t = np.sin(y * 34 + 3 * np.sin(x * 15) + 2 * np.sin(z * 19)) * .5 + .5
    return g.mix(DARK, t ** 4 * .55).mix('#b08c6c', (1 - t) ** 5 * .4)


def horn(k):
    """One loudspeaker, seen from inside too: a ring of teeth around a red throat."""
    out = [(.05, -.16), (.075, -.15), (.08, -.02), (.09, .04), (.13, .16), (.2, .27), (.245, .32), (.25, .335)]
    ins = [(.232, .33), (.185, .26), (.115, .15), (.07, .05), (.05, .0)]
    h = lathe(RUST, out + ins, 24)
    x, y, z = h.V.T
    q = np.hypot(x, z)
    a = np.arctan2(x, z)
    h.mix(STEEL, (np.sin(a * 7 + y * 22) * np.sin(y * 31 + a * 3) * .5 + .5) ** 2 * .6)
    inside = np.zeros(len(y))
    inside[len(out) * 24:] = 1
    h.mix('#7a1f1c', inside * smooth(.3, .12, y))
    p = [h, torus('#5f3522', (0, .335, 0), .243, .014, seg=24, k=5)]
    for n, r, y0, l in ((14, .2, .285, .085), (10, .125, .175, .06)):
        for i in range(n):
            b = i * math.tau / n
            d = np.array([math.sin(b), 0, math.cos(b)])
            p.append(rod('#efe3c2', d * r + (0, y0, 0), d * (r - l) + (0, y0 + .035, 0), .017, .003, 5, .05))
    return [q.tf((k * .1, 2.83 + (.03 if k > 0 else -.02), .02), (math.pi / 2, 0, 0)) if False else q.tf((0, 0, 0), (math.pi / 2, 0, 0)).tf((k * .13, 2.84 + k * .03, .03), (0, k * .95, k * .05)) for q in p]


def body():
    trunk = [ell(SKIN, (0, 1.36, 0), (.15, .11, .11)), tube(SKIN, [(0, 1.36, 0), (0, 1.6, .02), (0, 1.8, 0)], [.1, .078, .11], 12, 10),
             ell(SKIN, (0, 1.98, .0), (.19, .24, .13)), ell(SKIN, (0, 2.16, -.01), (.28, .07, .085)),
             tube(SKIN, [(0, 2.14, -.01), (0, 2.3, .02), (0, 2.5, .02)], [.09, .055, .045], 10, 10)]
    for k in (-1, 1):
        for i in range(5):
            y = 2.1 - i * .072
            trunk.append(tube(SKIN, [(k * .03, y, .125), (k * .13, y - .015, .1), (k * .185, y + .01, .0)], [.016, .02, .014], 6, 7))
        trunk.append(ell(SKIN, (k * .28, 2.15, -.01), (.07, .075, .07)))
    skin = flesh(blend(trunk, .016, 3000, SKIN, 3))
    skin.mix('#5e1f1c', smooth(.05, .0, np.abs(skin.V[:, 0] + .04 * np.sin(skin.V[:, 1] * 30))) * smooth(1.5, 1.58, skin.V[:, 1]) * smooth(1.8, 1.7, skin.V[:, 1]) * (skin.V[:, 2] > 0))
    p = [skin, *[ell(SKIN, (0, 1.42 + i * .085, -.095 - .02 * math.sin(i / 8 * 3)), (.022, .025, .022), seg=7, rows=5) for i in range(9)]]
    p += [cyl(STEEL, (0, 2.66, .02), (.038, .44, .038), seg=12), torus(RUST, (0, 2.52, .02), .05, .014, seg=14, k=5), torus(RUST, (0, 2.68, .02), .045, .012, seg=14, k=5), box(RUST, (0, 2.86, .0), (.17, .15, .14), bev=.2)]
    for k in (-1, 1):
        p += horn(k)
        p.append(tube('#241c1a', [(k * .07, 2.8, -.06), (k * .15, 2.6, -.1), (k * .06, 2.4, -.05), (k * .03, 2.25, -.07)], [.014] * 4, 6, 14))
    return p


def arms():
    p = []
    for k in (-1, 1):
        c = np.array([k * .37, -1.08, .1])
        limb = [tube(SKIN, [(k * .28, .02, 0), (k * .34, -.25, -.02), (k * .36, -.52, -.03), (k * .37, -.8, .03), c], [.055, .045, .05, .036, .032], 10, 20), ell(SKIN, c + (0, -.03, .01), (.04, .07, .055))]
        for i in range(4):
            z = (i - 1.5) * .032
            limb.append(tube(SKIN, [c + (0, -.06, z), c + (k * .02, -.19, z * 1.7 + .01), c + (-k * .01, -.33, z * 1.9 + .03)], [.018, .016, .007], 6, 8))
        limb.append(tube(SKIN, [c + (-k * .02, -.02, .03), c + (-k * .07, -.12, .07), c + (-k * .06, -.2, .09)], [.018, .015, .007], 6, 6))
        p.append(flesh(blend(limb, .012, 1300, SKIN, 2)))
        p += [ell('#1d1512', c + (-k * .01, -.34, (i - 1.5) * .061 + .031), (.007, .03, .008), seg=6, rows=4) for i in range(4)]
    return p


def leg():
    t = [tube(SKIN, [(0, .06, 0), (0, -.3, .02), (0, -.62, .035), (0, -.95, -.01), (0, -1.22, -.01)], [.085, .066, .06, .045, .038], 11, 20), ell(SKIN, (0, -.62, .05), (.06, .065, .055)), ell(SKIN, (0, -1.25, .05), (.06, .042, .12))]
    t += [tube(SKIN, [(x * .5, -1.25, .1), (x, -1.26, .19), (x * 1.3, -1.285, .27)], [.024, .02, .009], 6, 6) for x in (-.045, 0, .045)]
    return [flesh(blend(t, .014, 1100, SKIN, 2))]


def build():
    model('siren', body(), .6, .3)
    model('sirenarms', arms(), .5, .15)
    model('sirenleg', leg(), .5, .15)
    simpler('siren', 'sirenfar', 2600)
    simpler('sirenarms', 'sirenarmsfar', 900)
    simpler('sirenleg', 'sirenlegfar', 350)
