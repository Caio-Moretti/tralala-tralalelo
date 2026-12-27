from lib import *
from shark import shoe

SKIN, HAIR = '#ecb890', '#5a3a24'
# tints: T1 shirt, T2 dark shirt, T3 cap, T4 dark cap


def hand(c, fwd=(0, 0, 1), k=1, col=SKIN):
    c = np.array(c, float)
    p = [ell(col, c, (.085, .075, .1), seg=12, rows=8)]
    for i in range(3):
        z = -.05 + i * .05
        p.append(tube(col, [c + (.05 * k, .04, z), c + (.09 * k, .0, z + .01), c + (.06 * k, -.07, z + .01)], [.032] * 3, 6, 5))
    p.append(tube(col, [c + (-.05 * k, .02, -.02), c + (-.07 * k, .06, .06)], [.034, .028], 6, 5))
    return blend(p, .017, 420, col, 2)


def body():
    torso = blend([ell('T1', (0, 1.18, 0), (.34, .3, .235), seg=24), ell('T1', (0, .98, 0), (.315, .24, .235), seg=24), ell('T1', (.24, 1.32, -.01), (.14, .12, .14)), ell('T1', (-.24, 1.32, -.01), (.14, .12, .14)), cyl('T1', (0, .85, 0), (.32, .14, .245), seg=24)], .024, 3200, 'T1', 4)
    y = torso.V[:, 1]
    torso.mix('#fff4e2', smooth(1.055, 1.07, y) * smooth(1.185, 1.17, y))
    torso.mix('T2', smooth(.83, .815, y))
    collar = torus('T2', (0, 1.445, .01), .135, .034, (.12, 0, 0), 18, 7)
    neck = cyl(SKIN, (0, 1.47, .0), (.11, .16, .11), seg=14)
    pack = [box('#2b5a68', (0, 1.15, -.33), (.48, .56, .25), bev=.32, seg=3), box('#3c7686', (0, 1.0, -.47), (.36, .26, .12), bev=.35, seg=3), box('#234b57', (0, 1.32, -.34), (.5, .12, .28), bev=.4), tube('#f0c23c', [(-.15, 1.1, -.535), (0, 1.12, -.545), (.15, 1.1, -.535)], [.009] * 3, 5, 6), box('#f0c23c', (.15, 1.075, -.545), (.025, .05, .02), bev=.3, seg=1), tube('#234b57', [(-.07, 1.42, -.33), (0, 1.5, -.33), (.07, 1.42, -.33)], [.02] * 3, 6, 8), box('#f4eee2', (0, .99, -.535), (.12, .09, .02), bev=.3, seg=1)]
    straps = [tube('#234b57', [(k * .19, 1.42, -.22), (k * .2, 1.475, -.02), (k * .21, 1.36, .19), (k * .225, 1.14, .25), (k * .25, .94, .17), (k * .24, .9, -.16)], [.048] * 6, 8, 18, squash=(1.0, .38)) for k in (-1, 1)]
    return [torso, collar, neck, pack, straps]


def head():
    hd = blend([ell(SKIN, (0, 1.83, -.02), (.385, .36, .355), seg=26, rows=18), ell(SKIN, (0, 1.65, .05), (.31, .2, .28), seg=22), ell(SKIN, (.2, 1.68, .15), (.13, .11, .12)), ell(SKIN, (-.2, 1.68, .15), (.13, .11, .12)), ell(SKIN, (0, 1.545, .15), (.13, .07, .11))], .026, 1500, SKIN, 5)
    x, y, z = hd.V.T
    for k in (-1, 1):
        d = np.hypot((x - k * .23) / .1, (y - 1.69) / .075)
        hd.mix('#f09a80', smooth(1.2, .2, d) * (z > .1) * .7)
    parts = [hd, ell('#e8a883', (0, 1.775, .36), (.055, .05, .06), seg=12, rows=8)]
    for k in (-1, 1):
        parts += [blend([ell(SKIN, (k * .385, 1.8, -.03), (.05, .1, .07)), ell(SKIN, (k * .4, 1.74, -.02), (.04, .05, .045))], .016, 260, SKIN, 2), ell('#d98f6c', (k * .425, 1.8, -.015), (.012, .055, .035), seg=8, rows=6)]
        e = np.array([k * .15, 1.85, .28])
        parts += [ell('#ffffff', e, (.095, .108, .068), (0, k * .3, 0), 16, 10), ell('#3f7f4e' if False else '#5b3a1e', e + (k * .012, -.006, .058), (.056, .068, .026), (0, k * .3, 0), 14, 8), ell('#15110f', e + (k * .014, -.006, .073), (.034, .044, .018), (0, k * .3, 0), 10, 7), ell('#ffffff', e + (k * .035, .032, .083), (.015, .018, .01), seg=7, rows=5)]
        parts.append(tube(HAIR, [(k * .07, 1.955, .355), (k * .16, 1.985, .335), (k * .25, 1.955, .275)], [.016, .027, .012], 7, 8))
    # open smile
    ang = np.linspace(-1, 1, 11)
    def lip(t, y):
        return (t * .125, y + .03 * t * t, .352 - .045 * t * t)
    parts.append(grid([[(t * .12, 1.635 + .03 * t * t + .042 * math.sqrt(max(.02, 1 - t * t)) * math.sin(b), .345 - .045 * t * t + .012 * math.cos(b)) for b in np.linspace(0, math.tau, 8, endpoint=False)] for t in np.linspace(-1, 1, 13)], '#7c1f33'))
    parts.append(tube('#ffffff', [(t * .085, 1.66 + .02 * t * t, .362 - .035 * t * t) for t in ang[1:-1]], [.013] * 9, 6, 10))
    for i, (fx, fy) in enumerate(((.17, 1.755), (.215, 1.74), (.19, 1.72))):
        parts += [ell('#c98560', (k * fx, fy, .318 - (fx - .17) * .7), (.009, .009, .006), seg=6, rows=4) for k in (-1, 1)]
    # hair peeking out under the cap
    hair = blend([ell(HAIR, (0, 1.87, -.09), (.4, .33, .34), seg=24), *[ell(HAIR, (math.sin(a) * .345, 1.755 + .03 * math.cos(a * 2), -.05 - math.cos(a) * .27), (.085, .11, .085)) for a in np.linspace(-1.25, 1.25, 9)]], .028, 800, HAIR, 3, [ell(HAIR, (0, 1.72, .4), (.5, .42, .5), seg=24)])
    t = np.arctan2(hair.V[:, 0], -hair.V[:, 2])
    hair.mix('#7a5233', (np.sin(t * 22) * .5 + .5) ** 3 * .5)
    parts.append(hair)
    return parts


def cap():
    n = 28
    rows = []
    for t in np.linspace(0, 1, 10):
        y = 1.955 + .33 * math.sin(t * math.pi / 2)
        r = math.cos(t * math.pi / 2)
        rows.append([(max(r, .01) * .43 * math.sin(a), y, -.03 + max(r, .01) * .405 * math.cos(a)) for a in np.linspace(0, math.tau, n, endpoint=False)])
    crown = grid(rows, 'T3')
    a = np.arctan2(crown.V[:, 0], crown.V[:, 2] + .03)
    seam = np.abs(((a / (math.pi / 3)) % 1) - .5) > .42
    crown.mix('T4', seam * .55)
    band = grid([[(.437 * math.sin(a), y, -.03 + .412 * math.cos(a)) for a in np.linspace(0, math.tau, n, endpoint=False)] for y in (1.94, 1.95, 1.995, 2.0)], 'T4', cap=False)
    # brim worn backwards
    rim = []
    for t in np.linspace(0, 1, 7):
        rim.append([(math.sin(a) * (.36 + .03 * t), 1.965 - .07 * t * t + .05 * math.cos(a) * 0 - .03 * abs(math.sin(a)) * t, -.03 - math.cos(a * .92) * (.37 + .3 * t)) for a in np.linspace(-1.15, 1.15, 15)])
    top = grid(rim, 'T4', cap=False, closed=False)
    under = top.copy()
    under.V = under.V - (0, .03, 0)
    under.F = under.F[:, ::-1]
    edge = tube('T4', [np.array(p) - (0, .015, 0) for p in rim[-1]], [.02] * 15, 6, 22)
    if np.mean(top.normals()[:, 1]) < 0:
        top.F, under.F = top.F[:, ::-1], under.F[:, ::-1]
    return [crown, band, top, under, edge, ell('T4', (0, 2.29, -.03), (.045, .03, .045), seg=10, rows=6)]


def arms():
    out = []
    for pts, h, k in (([(-.33, .05, -.06), (-.47, -.14, .06), (-.45, -.25, .26), (-.31, -.21, .5)], (-.275, -.195, .55), 1), ([(.33, .05, -.06), (.43, -.17, .14), (.3, -.27, .42), (-.1, -.2, .7)], (-.2, -.185, .78), -1)):
        up = tube('T1', pts, [.125, .115, .1, .08], 12, 34, round_ends=True)
        d = np.linalg.norm(up.V - np.array(h), axis=1)
        total = np.linalg.norm(np.array(pts[0]) - np.array(h))
        up.mix(SKIN, smooth(.345, .335, d))
        up.mix('T2', smooth(.33, .345, d) * smooth(.42, .405, d))
        out += [up, hand(h, k=k)]
    out.append(torus('#22282a', (-.375, -.235, .4), .083, .018, (1.3, 0, .5), 14, 5))
    return out


def leg():
    short = lathe('#3a5573', [(.0001, .1), (.2, .1), (.255, .03), (.265, -.12), (.27, -.34), (.262, -.42), (.235, -.425), (.2, -.36), (.0001, -.34)], 18)
    short.mix('#2a3f57', smooth(-.36, -.38, short.V[:, 1]))
    skin = tube(SKIN, [(0, -.25, .01), (0, -.48, .03), (0, -.66, -.02), (0, -.85, -.06)], [.165, .155, .14, .11], 12, 10)
    return [short, box('#2a3f57', (.245, -.16, 0), (.05, .2, .2), bev=.3), skin, ell(SKIN, (0, -.46, .14), (.1, .09, .06), seg=10, rows=7), cyl('#ffffff', (0, -.79, -.08), (.145, .18, .145), bev=.3, seg=14), torus('#d8493f', (0, -.76, -.08), .143, .013, seg=14, k=4), *shoe('#d8493f', '#94261f', False)]


def helmet():
    n, rows = 28, []
    for t in np.linspace(0, 1, 11):
        r = math.cos(t * math.pi / 2)
        rows.append([(max(.01, r) * .475 * math.sin(a), 1.9 + .43 * math.sin(t * math.pi / 2) - (.09 * (1 - math.cos(a)) / 2 + .05 * abs(math.sin(a)) ** 4) * (1 - t) ** 2, -.04 + max(.01, r) * .455 * math.cos(a)) for a in np.linspace(0, math.tau, n, endpoint=False)])
    shell = grid(rows, '#66754f')
    v = shell.V
    blot = np.sin(v[:, 0] * 11 + 2 * np.sin(v[:, 2] * 7)) + np.sin(v[:, 1] * 13 + v[:, 2] * 9)
    shell.mix('#45533a', smooth(.5, .8, blot)).mix('#8b8a5c', smooth(-.8, -1.2, blot))
    rim = tube('#333c2c', [tuple(p) for p in rows[0]] + [tuple(rows[0][0])], [.022] * (n + 1), 6, 40, round_ends=False)
    K = '#23292b'
    p = [shell, rim, box(K, (0, 2.1, .39), (.13, .15, .07), (-.35, 0, 0), .2), box(K, (0, 2.19, .37), (.07, .08, .1), (-.5, 0, 0), .2)]
    for k in (-1, 1):
        p += [box(K, (k * .465, 2.0, -.02), (.035, .06, .4), (0, 0, k * .2), .25), tube('#2b3127', [(k * .43, 1.84, .06), (k * .4, 1.65, .14), (k * .2, 1.5, .24), (0, 1.475, .27)], [.02] * 4, 6, 12, squash=(1.2, .5))]
    p += [cyl(K, (.485, 1.99, .2), (.035, .14, .035), (math.pi / 2, 0, 0), 10), ell('#fff3b8', (.485, 1.99, .275), (.027, .027, .012), seg=8, rows=5), box('#2e6e47', (-.2, 2.24, .2), (.13, .012, .09), (.5, 0, .35), .2, 1), box(K, (0, 2.12, -.45), (.16, .1, .07), (.4, 0, 0), .25)]
    return p


def vest():
    G, L, K = '#4a5a43', '#5e7054', '#2f3a2c'
    p = []
    for z, s in ((.255, 1), (-.225, -1)):
        pl = box(G, (0, 1.13, z), (.52, .52, .12), (-.04 * s, 0, 0), .35, 3)
        p.append(pl)
    p += [tube(G, [(k * .3, 1.02, .24), (k * .385, 1.02, 0), (k * .3, 1.02, -.2)], [.13] * 3, 10, 12, squash=(.35, 1) if False else (1, .4)) for k in (-1, 1)]
    p += [tube(G, [(k * .19, 1.34, .27), (k * .2, 1.475, .1), (k * .2, 1.49, -.08), (k * .19, 1.36, -.25)], [.07] * 4, 8, 14, squash=(1.0, .42)) for k in (-1, 1)]
    for i, x in enumerate((-.165, 0, .165)):
        p += [box(L, (x, .98, .345), (.145, .22, .1), bev=.22), box(K, (x, 1.07, .352), (.15, .07, .108), bev=.25), box('#c9a13b' if i == 1 else K, (x, 1.03, .41), (.03, .04, .015), bev=.2, seg=1)]
    p += [box(L, (0, 1.29, .325), (.34, .1, .03), bev=.3), box('#d8b02f', (-.06, 1.29, .345), (.16, .055, .012), bev=.2, seg=1), box(K, (.18, 1.27, .345), (.09, .17, .07), bev=.25), rod('#1c2122', (.205, 1.35, .345), (.205, 1.53, .33), .012, .008, 6), box('#a33a35', (-.23, 1.17, .335), (.07, .1, .05), bev=.3), box('#ffffff', (-.23, 1.17, .362), (.045, .014, .006), bev=0), box('#ffffff', (-.23, 1.17, .362), (.014, .045, .006), bev=0)]
    p += [box(K, (0, y, .322), (.46, .018, .02), bev=.2, seg=1) for y in (1.2, 1.14)]
    return p


def mask():
    K = '#23292d'
    shell = blend([ell(K, (0, 1.8, 0), (.425, .4, .4), seg=26, rows=18), ell(K, (0, 1.68, .13), (.3, .2, .27), seg=20)], .03, 1900, K, 4)
    c = shell.V[shell.F].mean(1)
    keep = (c[:, 1] < 1.87) & (c[:, 1] > 1.47)
    shell.F = shell.F[keep]
    p = [shell, box('#15191b', (0, 1.88, .33), (.62, .23, .17), bev=.42, seg=3)]
    p += [tube('#15191b', [(k * .3, 1.9, .28), (k * .425, 1.91, .02), (k * .28, 1.92, -.33), (0, 1.92, -.415)], [.045] * 4, 7, 14, squash=(1.0, .4)) for k in (-1, 1)]
    for k in (-1, 1):
        p += [ell('#2fd9b4', (k * .145, 1.885, .398), (.125, .083, .045), (0, k * .2, 0), 18, 10), ell('#c9fff0', (k * .145 - .04, 1.915, .432), (.03, .016, .012), (0, 0, .4), 8, 5)]
        p += [cyl('#3c464b', (k * .19, 1.66, .4), (.075, .08, .075), (math.pi / 2 - .15, 0, -k * .5), 14, .25), cyl('#15191b', (k * .21, 1.655, .445), (.052, .02, .052), (math.pi / 2 - .15, 0, -k * .5), 12, .2)]
    p += [box('#323b40', (0, 1.69, .42), (.16, .17, .1), bev=.35)] + [box('#15191b', (0, 1.66 + i * .03, .472), (.08, .01, .008), bev=0) for i in range(3)]
    return p


def pants():
    t = lathe('#5f6f4c', [(.0001, .13), (.235, .12), (.285, .02), (.29, -.2), (.265, -.42), (.24, -.6), (.235, -.78), (.21, -.84), (.0001, -.8)], 20)
    v = t.V
    blot = np.sin(v[:, 0] * 14 + 2 * np.sin(v[:, 1] * 8)) + np.sin(v[:, 1] * 11 + v[:, 2] * 13)
    t.mix('#414e36', smooth(.4, .7, blot)).mix('#85855a', smooth(-.7, -1.1, blot))
    return [t, box('#525f41', (.285, -.24, 0), (.08, .26, .26), bev=.28), box('#414e36', (.295, -.14, 0), (.085, .07, .27), bev=.3), box('#2c3429', (0, -.5, .235), (.27, .27, .12), (.05, 0, 0), .42, 3), box('#444f3e', (0, -.5, .295), (.17, .15, .04), (.05, 0, 0), .4), torus('#2c3429', (0, -.42, 0), .27, .018, seg=16, k=4), torus('#2c3429', (0, -.6, 0), .25, .018, seg=16, k=4)]


def boot():
    s = shoe('#6b4629', '#3b2616', False, '#2a211b')
    g = join(s)
    g.V = (g.V - (0, -1.1, .1)) * (1.2, 1.12, 1.12) + (0, -1.085, .1)
    shaft = lathe('#6b4629', [(.0001, -.6), (.2, -.6), (.235, -.63), (.225, -.75), (.205, -.95), (.21, -1.1), (.0001, -1.1)], 18).tf((0, 0, -.08))
    cuff = torus('#3b2616', (0, -.625, -.08), .222, .04, seg=18, k=6)
    laces = [tube('#d9c9a4', [(-.08, y, .13), (0, y + .02, .15), (.08, y, .13)], [.014] * 3, 4, 4, round_ends=False) for y in (-.7, -.77, -.84)]
    strap = [torus('#3b2616', (0, -.92, -.08), .215, .028, seg=18, k=5), box('#d8b02f', (.0, -.92, .14), (.09, .08, .025), bev=.25)]
    return [g, shaft, cuff, laces, strap]


def build():
    b, h = body(), head()
    model('herobody', [b, h], .6, .3)
    model('herocap', cap(), .5, .2, others=h)
    model('heroarms', arms(), .5, .2)
    model('heroleg', leg(), .55, .25)
    model('helmet', helmet(), .5, .2, others=h)
    model('vest', vest(), .6, .16, others=b)
    model('mask', mask(), .5, .16, others=h)
    model('pants', pants(), .5, .2)
    model('boot', boot(), .55, .2)
