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
    torso = blend([ell('T1', (0, 1.26, -.005), (.305, .21, .2), seg=26), ell('T1', (0, 1.02, 0), (.243, .24, .178), seg=26), *[ell('T1', (k * .3, 1.35, -.015), (.105, .095, .108)) for k in (-1, 1)], *[ell('T1', (k * .125, 1.29, .095), (.14, .09, .095), (0, 0, k * .15)) for k in (-1, 1)],
                   *[ell('T1', (k * .13, 1.3, -.1), (.13, .13, .09)) for k in (-1, 1)], *[tube('T1', [(k * .05, 1.52, -.045), (k * .15, 1.455, -.04), (k * .3, 1.405, -.025)], [.065, .075, .07], 10, 8) for k in (-1, 1)], cyl('T1', (0, .85, 0), (.268, .14, .2), seg=26)], .017, 6800, 'T1', 3)
    x, y, z = torso.V.T
    # cloth hangs from the shoulders, creases at the armpits and gathers above the hem
    drape = np.sin(x * 26 + 3 * np.sin(y * 7 + z * 4) + z * 9) * smooth(1.32, 1.15, y) * smooth(.84, .95, y)
    armpit = np.sin((np.abs(x) * .8 + y) * 62 + 2 * np.sin(z * 14)) * smooth(.12, .26, np.abs(x)) * smooth(1.4, 1.3, y) * smooth(1.08, 1.2, y)
    hem = np.sin(y * 58 + 4 * np.sin(x * 11 + z * 7)) * smooth(1.04, .92, y)
    f = drape * .7 + armpit * .9 + hem * .8
    torso.V += torso.normals() * (.0052 * f)[:, None]
    torso.mix('T2', smooth(.25, 1.1, -f) * .32)
    torso.mix('T2', smooth(.82, .805, y))
    torso.mix('T2', (np.abs(y - 1.185) < .008) * (np.abs(x) > .02) * (z > .05) * .8)
    collar = [tube('T2', [(.108 * math.sin(a), 1.497 - .03 * math.cos(a), -.018 + .108 * math.cos(a)) for a in np.linspace(.32, math.tau - .32, 22)], [.03] * 22, 9, 34, squash=(.62, 1.35)), *[plate('T2', [(-.0, 0), (.06, -.02), (.05, -.1), (.0, -.06)], .05, .01, (k * .055, 1.475, .1), (.5, k * 1.1, 0)) for k in (-1, 1)]]
    neck = blend([tube(SKIN, [(0, 1.42, -.03), (0, 1.52, -.025), (0, 1.63, -.02)], [.108, .094, .092], 18, 8), *[tube(SKIN, [(k * .03, 1.46, .06), (k * .085, 1.64, -.01)], [.016, .022], 8, 5) for k in (-1, 1)], ell(SKIN, (0, 1.535, .062), (.018, .022, .018))], .011, 1100, SKIN, 2)
    pockets = [box('T2', (k * .13, 1.0, .185), (.13, .13, .03), (0, k * .3, 0), .25, 2) for k in (-1, 1)] + [box(('T2', .8), (k * .13, 1.055, .195), (.14, .04, .03), (0, k * .3, 0), .3, 1) for k in (-1, 1)]
    collar += [tube('#2a2f33', [(0, 1.44, .15), (0, 1.32, .205), (0, 1.15, .212), (0, .98, .19), (0, .82, .197)], [.009] * 5, 5, 20)]
    collar += pockets + [cyl('#d8b02f', (0, 1.4 - i * .001, .19), (.008, .02, .006), seg=6) for i in range(1)] + [torus('#2a2420', (0, .83, 0), .262, .022, (0, 0, 0), 26, 6).tf(s=(1, 1, .76)), box('#b9a05a', (0, .83, .203), (.06, .05, .015), bev=.25)]
    pack = [box('#2b5a68', (0, 1.15, -.33), (.48, .56, .25), bev=.32, seg=3), box('#3c7686', (0, 1.0, -.47), (.36, .26, .12), bev=.35, seg=3), box('#234b57', (0, 1.32, -.34), (.5, .12, .28), bev=.4), tube('#f0c23c', [(-.15, 1.1, -.535), (0, 1.12, -.545), (.15, 1.1, -.535)], [.009] * 3, 5, 6), box('#f0c23c', (.15, 1.075, -.545), (.025, .05, .02), bev=.3, seg=1), tube('#234b57', [(-.07, 1.42, -.33), (0, 1.5, -.33), (.07, 1.42, -.33)], [.02] * 3, 6, 8), box('#f4eee2', (0, .99, -.535), (.12, .09, .02), bev=.3, seg=1)]
    straps = [tube('#234b57', [(k * .19, 1.42, -.22), (k * .2, 1.475, -.02), (k * .21, 1.36, .19), (k * .225, 1.14, .25), (k * .25, .94, .17), (k * .24, .9, -.16)], [.048] * 6, 8, 18, squash=(1.0, .38)) for k in (-1, 1)]
    for q in straps:
        q.V[:, 2] *= .9
    return [torso, collar, neck, pack, straps]


def head():
    """Young man's head at human size: chin at y = 1.55, crown at 2.02."""
    socket = [ell(SKIN, (k * .07, 1.778, .213), (.039, .021, .04), (0, k * .35, k * -.08), 14, 10) for k in (-1, 1)]
    nostril = [ell(SKIN, (k * .014, 1.69, .218), (.0075, .008, .011), seg=8, rows=6) for k in (-1, 1)]
    hd = blend([ell(SKIN, (0, 1.835, -.035), (.176, .182, .212), seg=30, rows=22), ell(SKIN, (0, 1.72, .03), (.142, .135, .15), seg=26), ell(SKIN, (0, 1.583, .122), (.05, .035, .045)), *[ell(SKIN, (k * .022, 1.58, .135), (.026, .024, .026)) for k in (-1, 1)], ell(SKIN, (0, 1.625, .065), (.108, .062, .1)),
                *[tube(SKIN, [(k * .14, 1.72, -.03), (k * .122, 1.645, .0), (k * .08, 1.6, .08), (k * .03, 1.58, .122)], [.036, .042, .036, .03], 10, 12) for k in (-1, 1)],          # jaw line
                *[tube(SKIN, [(k * .148, 1.748, .02), (k * .112, 1.738, .098), (k * .07, 1.722, .138)], [.024, .037, .034], 10, 10) for k in (-1, 1)],                                       # cheekbones
                *[tube(SKIN, [(k * .02, 1.812, .178), (k * .07, 1.826, .168), (k * .125, 1.812, .115)], [.02, .024, .02], 9, 10) for k in (-1, 1)],                                        # brow ridge
                *[ell(SKIN, (k * .085, 1.672, .095), (.052, .06, .06)) for k in (-1, 1)], ell(SKIN, (0, 1.868, .085), (.125, .06, .085)), tube(SKIN, [(0, 1.812, .184), (0, 1.768, .201), (0, 1.73, .219), (0, 1.709, .23)], [.018, .018, .02, .0225], 10, 12), *[ell(SKIN, (k * .023, 1.702, .204), (.0175, .0155, .023)) for k in (-1, 1)],
                ell(SKIN, (0, 1.65, .165), (.056, .026, .026))], .0092, 7600, SKIN, 3, [*socket, *nostril])
    x, y, z = hd.V.T
    n = np.sin(x * 90 + 2 * np.sin(y * 60)) + np.sin(y * 110 + z * 70)
    hd.mix('#d99a78', smooth(.6, 1.8, n) * .18)
    for k in (-1, 1):
        hd.mix('#d9826a', smooth(1.3, .2, np.hypot((x - k * .095) / .055, (y - 1.71) / .04)) * (z > .05) * .35)
        hd.mix('#a8705a', smooth(1.25, .7, np.hypot((x - k * .07) / .05, (y - 1.776) / .03)) * (z > .1) * .55)
    hd.mix('#d98a70', smooth(1.2, .2, np.hypot(x / .03, (y - 1.71) / .02)) * (z > .19) * .4)
    beard = np.maximum(smooth(1.668, 1.61, y + .35 * np.abs(x) * (z < .12)), smooth(.03, .018, np.abs(y - 1.674) + .35 * np.abs(x)) * (z > .16)) * smooth(-.09, -.02, z)
    hd.mix('#6d5648', beard * (.3 + .16 * np.sin(x * 310) * np.sin(y * 290 + z * 170)))      # stubble
    hd.mix('#c98a6c', smooth(1.0, .3, np.hypot(x / .03, (y - 1.62) / .008)) * (z > .14) * .4)
    parts = [hd]
    for k in (-1, 1):
        ear = blend([ell(SKIN, (k * .182, 1.755, -.02), (.018, .05, .032), (0, k * .35, 0)), ell(SKIN, (k * .185, 1.715, -.012), (.014, .02, .018))], .007, 420, SKIN, 2)
        ear.mix('#b06f58', smooth(1, .4, np.hypot((ear.V[:, 1] - 1.755) / .034, (ear.V[:, 2] + .012) / .018)) * (np.abs(ear.V[:, 0]) > .186) * .7)
        e = np.array([k * .067, 1.777, .158])
        r = .0272
        parts += [ear, ell('#f1ece6', e, (r, r, r), seg=16, rows=12), ell('#4a3a26', e + (0, 0, .0195), (.0135, .0135, .0105), seg=14, rows=8), ell('#0c0a0a', e + (0, 0, .0255), (.0062, .0062, .0055), seg=10, rows=7), ell('#ffffff', e + (.005, .006, .0305), (.0024,) * 3, seg=6, rows=4)]
        for s_, c in ((1, '#c98f72'), (-1, '#d39a7c')):
            lid = ell(c, (0, 0, 0), (r * 1.14,) * 3, seg=18, rows=14)
            m = lid.V[lid.F].mean(1)
            lid.F = lid.F[(m[:, 1] * s_ > (.0088 if s_ > 0 else .0148))]
            parts.append(lid.tf(e, (.12 * s_, 0, 0)))
        parts.append(tube('#241812', [e + (-.026, .0065, .022), e + (0, .0112, .0302), e + (.027, .005, .02)], [.0018, .003, .002], 5, 8))
        parts.append(tube(HAIR, [(k * .026, 1.812, .2), (k * .066, 1.826, .1955), (k * .118, 1.813, .147)], [.0065, .0085, .0035], 7, 12, squash=(1, .7)))
    up = tube('#b5705f', [(-.05, 1.645, .163), (-.02, 1.655, .186), (0, 1.652, .19), (.02, 1.655, .186), (.05, 1.645, .163)], [.002, .0052, .0056, .0052, .002], 8, 16)
    lo = tube('#bd7766', [(-.045, 1.642, .16), (0, 1.636, .183), (.045, 1.642, .16)], [.002, .0078, .002], 8, 14)
    parts += [up, lo, tube('#5e2a26', [(-.048, 1.645, .163), (0, 1.6445, .1905), (.048, 1.645, .163)], [.002, .0026, .002], 5, 12)]
    hair = blend([ell(HAIR, (0, 1.85, -.05), (.187, .178, .2), seg=30, rows=20), *[ell(HAIR, (math.sin(a) * .165, 1.745, -.06 - math.cos(a) * .135), (.034, .06, .04)) for a in np.linspace(-1.35, 1.35, 11)], *[tube(HAIR, [(k * .172, 1.85, .03), (k * .171, 1.775, .038), (k * .163, 1.715, .035)], [.022, .015, .006], 8, 8, squash=(.6, 1)) for k in (-1, 1)]], .011, 3000, HAIR, 1, [ell(HAIR, (0, 1.7, .2), (.178, .19, .16), seg=24)])
    t = np.arctan2(hair.V[:, 0], hair.V[:, 2] + .05)
    hair.mix('#8a6240', (np.sin(t * 40 + hair.V[:, 1] * 30) * .5 + .5) ** 3 * .5).mix('#2c1a10', (np.sin(t * 31 - hair.V[:, 1] * 22) * .5 + .5) ** 5 * .6)
    parts.append(hair)
    return parts


def fit(parts, k=.525, dy=0):
    """Headwear was modelled on a bigger head: shrink it onto this one."""
    g = join(parts)
    g.V = (g.V - (0, 1.87, -.02)) * k + (0, 1.822 + dy, -.025)
    return g


def cap():
    n = 28
    rows = []
    for t in np.linspace(0, 1, 10):
        y = 1.955 + .325 * math.sin(t * math.pi / 2)
        r = math.cos(t * math.pi / 2) ** .66
        rows.append([(max(r, .01) * .372 * math.sin(a), y + .012 * math.cos(a) * r, -.062 + max(r, .01) * .402 * math.cos(a)) for a in np.linspace(0, math.tau, n, endpoint=False)])
    crown = grid(rows, 'T3')
    a = np.arctan2(crown.V[:, 0], crown.V[:, 2] + .062)
    seam = np.abs(((a / (math.pi / 3)) % 1) - .5) > .42
    crown.mix('T4', seam * .55)
    band = grid([[(.378 * math.sin(a), y, -.062 + .408 * math.cos(a)) for a in np.linspace(0, math.tau, n, endpoint=False)] for y in (1.94, 1.95, 1.995, 2.0)], 'T4', cap=False)
    # brim worn backwards
    rim = []
    for t in np.linspace(0, 1, 7):
        rim.append([(math.sin(a) * (.35 - .01 * t), 1.962 - .06 * t * t - .1 * abs(math.sin(a)) ** 2.2 * t, -.062 - math.cos(a * .92) * (.375 + .27 * t)) for a in np.linspace(-1.15, 1.15, 15)])
    top = grid(rim, 'T4', cap=False, closed=False)
    under = top.copy()
    under.V = under.V - (0, .03, 0)
    under.F = under.F[:, ::-1]
    edge = tube('T4', [np.array(p) - (0, .015, 0) for p in rim[-1]], [.02] * 15, 6, 22)
    if np.mean(top.normals()[:, 1]) < 0:
        top.F, under.F = top.F[:, ::-1], under.F[:, ::-1]
    return [crown, band, top, under, edge, ell('T4', (0, 2.281, -.062), (.03, .016, .03), seg=10, rows=6)]


def arms():
    out = []
    for pts, h, k in (([(-.27, .05, -.06), (-.41, -.15, .06), (-.42, -.25, .26), (-.31, -.21, .5)], (-.275, -.195, .55), 1), ([(.27, .05, -.06), (.38, -.18, .14), (.27, -.27, .42), (-.1, -.2, .7)], (-.2, -.185, .78), -1)):
        up = tube('T1', pts, [.098, .084, .074, .052], 16, 44, round_ends=True)
        d = np.linalg.norm(up.V - np.array(h), axis=1)
        f = np.sin(d * 58 + 3 * np.sin(up.V[:, 0] * 26 + up.V[:, 1] * 9)) * .7 + np.sin(d * 97 + 4 * np.sin(up.V[:, 1] * 21)) * .4
        up.V += up.normals() * (.0055 * f * (d > .36))[:, None]
        up.mix('T2', smooth(.1, 1.1, -f) * (d > .36) * .3)
        total = np.linalg.norm(np.array(pts[0]) - np.array(h))
        up.mix(SKIN, smooth(.345, .335, d))
        up.mix('T2', smooth(.33, .345, d) * smooth(.42, .405, d))
        out += [up, hand(h, k=k).tf(-np.array(h)).tf(h, s=(.86, .86, .92))]
    out.append(torus('#22282a', (-.36, -.237, .4), .061, .012, (1.3, 0, .5), 14, 5))
    return out


def fists(k):
    """One bare arm for boxing. Both pieces point down from their joint: sleeve to the elbow, then forearm and closed fist."""
    up = tube('T1', [(0, .03, 0), (0, -.08, 0), (0, -.2, 0), (0, -.31, 0)], [.086, .083, .073, .066], 14, 20)
    y = up.V[:, 1]
    f = np.sin(y * 85 + 3 * np.sin(up.V[:, 0] * 30))
    up.V += up.normals() * (.004 * f)[:, None]
    up.mix('T2', smooth(.1, 1.1, -f) * .26)
    fore = tube('T1', [(0, .03, 0), (0, -.06, 0), (0, -.13, 0), (0, -.165, 0)], [.065, .068, .064, .06], 14, 14)
    fore.mix('T2', smooth(-.12, -.135, fore.V[:, 1]))
    skin = [tube(SKIN, [(0, -.12, 0), (0, -.2, .004), (0, -.27, 0)], [.062, .056, .044], 12, 10), ell(SKIN, (0, -.33, 0), (.056, .062, .05))]
    for i in range(4):  # knuckles forward (down), fingers curled into the palm
        x = (i - 1.5) * .028
        skin += [tube(SKIN, [(x, -.33, .035), (x, -.385, .03), (x, -.392, -.008), (x, -.35, -.045), (x * .95, -.325, -.03)], [.0175, .0185, .018, .016, .013], 7, 12)]
    skin.append(tube(SKIN, [(-k * .05, -.29, -.01), (-k * .062, -.335, -.045), (-k * .02, -.355, -.066)], [.019, .018, .014], 7, 8))
    h = blend(skin, .0065, 1500, SKIN, 1)
    h.V = (h.V - (0, -.3, 0)) * (.88, .95, .88) + (0, -.3, 0)
    h.mix('#c4836a', smooth(-.375, -.4, h.V[:, 1]) * .55)
    return [up], [fore, h]


KNEE, SOLE = -.73, -.8      # leg units (.62 m): hip to knee, knee to the ground


def cloth(g, amp, col):
    x, y, z = g.V.T
    f = np.sin(y * 38 + 4 * np.sin(x * 12 + z * 8)) * .7 + np.sin(y * 21 - 5 * np.sin(x * 9)) * .5
    g.V += g.normals() * (amp * f)[:, None]
    return g.mix(col, smooth(.1, 1.0, -f) * .65)


def thigh():
    """Hip at the origin, knee at y = KNEE."""
    t = cloth(tube('#46525c', [(-.02, .12, -.012), (-.012, -.06, .004), (0, -.26, .02), (0, -.46, .018), (0, -.64, .006), (0, KNEE - .02, 0)], [.188, .19, .166, .14, .122, .119], 20, 30), .008, '#2f3941')
    t.mix('#2f3941', smooth(.012, .005, np.abs(t.V[:, 2])) * (np.abs(t.V[:, 0]) > .06) * .7)            # side seam
    return [t, box('#3b464f', (.158, -.33, .01), (.045, .2, .17), (0, 0, .07), .25), box('#333d45', (.166, -.25, .01), (.05, .055, .18), (0, 0, .07), .3)]


def shin():
    """Knee at the origin, sole at y = SOLE: trousers tucked into a laced boot."""
    t = cloth(tube('#46525c', [(0, .02, 0), (0, -.09, -.004), (0, -.22, -.028), (0, -.33, -.034), (0, -.42, -.034), (0, -.5, -.036)], [.12, .117, .128, .122, .124, .1], 20, 30), .009, '#2f3941')
    pad = [box('#23292d', (0, -.03, .1), (.17, .2, .07), (-.06, 0, 0), .42, 3), box('#343d42', (0, -.03, .134), (.11, .12, .025), (-.06, 0, 0), .4), *[torus('#23292d', (0, y, -.005), .12, .01, seg=18, k=4) for y in (.035, -.1)]]
    b = join(shoe('#3d3027', '#231b16', False, '#17130f'))
    b.V = (b.V - (0, -1.38, 0)) * (.56, .6, .56) + (0, SOLE, -.005)
    shaft = lathe('#3d3027', [(.0001, -.43), (.108, -.43), (.122, -.445), (.116, -.52), (.108, -.6), (.112, -.68), (.0001, -.68)], 18).tf((0, 0, -.04))
    laces = [tube('#8d7a5a', [(-.05, y, z), (0, y + .012, z + .014), (.05, y, z)], [.008] * 3, 4, 4, round_ends=False) for y, z in ((-.47, .064), (-.52, .062), (-.57, .066))]
    return [t, pad, b, shaft, torus('#231b16', (0, -.44, -.04), .113, .016, seg=18, k=6), laces]


def camo(g):
    v = g.V
    blot = np.sin(v[:, 0] * 14 + 2 * np.sin(v[:, 1] * 8)) + np.sin(v[:, 1] * 11 + v[:, 2] * 13)
    return g.mix('#414e36', smooth(.4, .7, blot)).mix('#85855a', smooth(-.7, -1.1, blot))


def pantsup():
    t = camo(tube('#5f6f4c', [(0, .1, -.01), (0, -.14, .012), (0, -.42, .02), (0, KNEE - .02, 0)], [.194, .194, .17, .143], 18, 20))
    return [t, box('#525f41', (.182, -.33, .01), (.06, .22, .2), (0, 0, .07), .28), box('#414e36', (.19, -.24, .01), (.065, .06, .21), (0, 0, .07), .3)]


def pantslow():
    t = camo(tube('#5f6f4c', [(0, .02, 0), (0, -.25, -.02), (0, -.46, -.035)], [.144, .146, .138], 18, 16))
    return [t, box('#2c3429', (0, -.03, .125), (.2, .23, .08), (-.06, 0, 0), .42, 3), box('#444f3e', (0, -.03, .165), (.13, .13, .03), (-.06, 0, 0), .4), *[torus('#2c3429', (0, y, -.005), .147, .012, seg=16, k=4) for y in (.04, -.11)]]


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


def plates(M, D, T, spikes=False):
    """Steel plate armour over a torso centred on y = 1.15. M metal, D dark metal, T trim."""
    chest = blend([ell(M, (0, 1.2, .05), (.36, .27, .27), seg=26, rows=18), ell(M, (.13, 1.26, .15), (.19, .16, .16)), ell(M, (-.13, 1.26, .15), (.19, .16, .16)), ell(M, (0, 1.2, -.12), (.35, .27, .22))], .024, 1500, M, 3)
    x, y, z = chest.V.T
    chest.mix(D, smooth(.012, .006, np.abs(x)) * (z > 0)).mix(D, (np.sin(x * 41 + y * 23) + np.sin(y * 37 - z * 29) > 1.5) * .35)
    p = [chest, torus(T, (0, 1.44, .02), .165, .03, (.1, 0, 0), 22, 7)]
    for i in range(3):                                  # belly lames
        p.append(lathe(M if i % 2 else D, [(.335 - i * .008, -.05), (.35 - i * .008, -.045), (.335 - i * .008, .045), (.31, .05), (.31, -.05), (.335 - i * .008, -.05)], 26).tf((0, 1.0 - i * .075, 0), s=(1, 1, .78)))
    p += [torus(T, (0, .815, 0), .32, .024, (0, 0, 0), 26, 6, squash=1).tf(s=(1, 1, .8)), box(T, (0, .815, .262), (.12, .09, .03), bev=.25)]
    for k in (-1, 1):
        for i in range(3):                              # layered pauldrons
            q = ell(M if i % 2 == 0 else D, (0, 0, 0), (.175 - i * .012, .12, .19 - i * .012), seg=18, rows=12)
            q.F = q.F[q.V[q.F].mean(1)[:, 1] > -.035]
            p.append(q.tf((k * (.33 + i * .035), 1.4 - i * .065, .0), (0, 0, -k * (.35 + i * .22))))
        p += [cyl(T, (k * .2, 1.33, .29 - .02), (.022, .014, .022), (math.pi / 2, 0, 0), 10)]
        if spikes:
            p += [rod(T, (k * (.33 + j * .07), 1.47 - j * .05, z), (k * (.42 + j * .12), 1.66 - j * .1, z * 1.3), .035, .004, 8, .02) for j in (0, 1) for z in (-.08, .08)]
    return p


def armor():
    e = [box('#e0b040', (0, 1.24, .315), (.1, .13, .02), bev=.3), ell('#2467c9', (0, 1.24, .33), (.034, .042, .015), seg=12, rows=6)]
    return plates('#aab6bd', '#6f7c84', '#d8a83a') + e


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


def small(parts, k=.7):
    """Head and headwear at human size, resting on the same neck. index.html headSize() does the same to hats and glasses."""
    g = join([parts])
    g.V = (g.V - (0, 1.56, -.02)) * (k * .94, k, k) + (0, 1.535, -.02)
    return g


def lean(parts):
    """Torso and what is worn on it: narrower, with the waist higher up."""
    g = join([parts])
    x, y, z = g.V.T
    g.V = np.stack([x * .86, np.where(y < 1.2, 1.2 - (1.2 - y) * .78, y), z * .95], 1)
    return g


def build():
    b, h = lean(body()), small(head())
    model('herobody', [b, h], .6, .18)
    model('herocap', small(fit(cap(), .575, .002)), .5, .1, others=h)
    model('heroarms', arms(), .5, .2)
    for k, n in ((1, 'L'), (-1, 'R')):
        for part, end in zip(fists(k), ('up', 'low')):
            model(f'fist{end}{n}', part, .5, .1)
    model('herothigh', thigh(), .5, .2)
    model('heroshin', shin(), .5, .2)
    model('pantsup', pantsup(), .5, .2)
    model('pantslow', pantslow(), .5, .2)
    model('helmet', small(fit(helmet(), .56, -.005)), .5, .1, others=h)
    model('vest', lean(vest()), .6, .16, others=b)
    model('armor', lean(armor()), .55, .16, others=b)
    model('mask', small(fit(mask(), .58, -.05).tf((0, 0, .022))), .5, .1, others=h)
    model('pants', pants(), .5, .2)
    model('boot', boot(), .55, .2)
    # the bandits' distant version: dozens of them stand in the fort at once
    for n, tris in (('herobody', 2600), ('herocap', 260), ('heroarms', 900), ('herothigh', 260), ('heroshin', 420), ('vest', 520), ('mask', 620), ('boot', 260)):
        simpler(n, n + 'far', tris)
