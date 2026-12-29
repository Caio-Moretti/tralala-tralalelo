from lib import *
from shark import shoe
import face

SKIN, HAIR = '#ecb890', '#5a3a24'
# tints: T1 shirt, T2 dark shirt, T3 cap, T4 dark cap


def mark(g, k):
    """Paint slot 5 is skin and 6 is hair: the colour stays fixed, but the game can multiply it (index.html model())."""
    g.K[g.W < .01] = k
    return g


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
    rows = []
    for dr, h in ((.03, -.05), (.021, -.012), (.0155, .03), (.0125, .056), (.007, .061), (.001, .056), (-.002, .02), (-.002, -.05)):
        row = []
        for a in np.linspace(.2, math.tau - .2, 60):
            up_, open_ = (1 + math.cos(a)) / 2, max(0, h) * .28 * math.exp(-((min(a, math.tau - a) - .2) / .34) ** 2)
            row.append(((.112 + dr + open_ * 1.2) * math.sin(a), 1.478 + h - .028 * up_ - open_ * .5 + .0015 * math.sin(a * 9), -.026 + (.118 + dr + open_ * 1.6) * math.cos(a)))
        rows.append(row)
    band = grid(rows, 'T2', cap=False, closed=False)
    if (band.normals()[:60] * (band.V[:60] - (0, 1.45, -.026))).sum() < 0:
        band.F = band.F[:, ::-1]
    band.mix('T1', smooth(1.5, 1.44, band.V[:, 1]) * .8)
    collar = [band]
    neck = blend([tube(SKIN, [(0, 1.42, -.03), (0, 1.52, -.025), (0, 1.63, -.02)], [.1, .093, .092], 18, 8), *[tube(SKIN, [(k * .03, 1.46, .06), (k * .085, 1.64, -.01)], [.016, .022], 8, 5) for k in (-1, 1)], ell(SKIN, (0, 1.535, .062), (.018, .022, .018))], .011, 1100, SKIN, 2)
    pockets = [box('T2', (k * .13, 1.0, .185), (.13, .13, .03), (0, k * .3, 0), .25, 2) for k in (-1, 1)] + [box(('T2', .8), (k * .13, 1.055, .195), (.14, .04, .03), (0, k * .3, 0), .3, 1) for k in (-1, 1)]
    collar += [tube('#2a2f33', [(0, 1.44, .15), (0, 1.32, .205), (0, 1.15, .212), (0, .98, .19), (0, .82, .197)], [.009] * 5, 5, 20)]
    collar += pockets + [cyl('#d8b02f', (0, 1.4 - i * .001, .19), (.008, .02, .006), seg=6) for i in range(1)] + [torus('#2a2420', (0, .83, 0), .262, .022, (0, 0, 0), 26, 6).tf(s=(1, 1, .76)), box('#b9a05a', (0, .83, .203), (.06, .05, .015), bev=.25)]
    pack = [box('#2b5a68', (0, 1.15, -.33), (.48, .56, .25), bev=.32, seg=3), box('#3c7686', (0, 1.0, -.47), (.36, .26, .12), bev=.35, seg=3), box('#234b57', (0, 1.32, -.34), (.5, .12, .28), bev=.4), tube('#f0c23c', [(-.15, 1.1, -.535), (0, 1.12, -.545), (.15, 1.1, -.535)], [.009] * 3, 5, 6), box('#f0c23c', (.15, 1.075, -.545), (.025, .05, .02), bev=.3, seg=1), tube('#234b57', [(-.07, 1.42, -.33), (0, 1.5, -.33), (.07, 1.42, -.33)], [.02] * 3, 6, 8), box('#f4eee2', (0, .99, -.535), (.12, .09, .02), bev=.3, seg=1)]
    straps = [tube('#234b57', [(k * .19, 1.42, -.22), (k * .2, 1.475, -.02), (k * .21, 1.36, .19), (k * .225, 1.14, .25), (k * .25, .94, .17), (k * .24, .9, -.16)], [.043] * 6, 10, 26, squash=(1.0, .2)) for k in (-1, 1)]
    for q in straps:
        q.V[:, 2] *= .9
    return [torso, collar, mark(neck, 5), pack, straps]


def head(lite=False):
    """Young man's head at human size: chin at y = 1.55, crown at 2.02. The surface itself comes from face.py."""
    hd = face.skin(SKIN, 4800 if lite else 11000)
    z_at = face.depth(hd)
    x, y, z = hd.V.T
    ax = np.abs(x)
    front = smooth(.0, .06, z)
    b = face.bump
    hd.mix('#d98f76', b(ax, y, .088, 1.722, .034, .028) * front * .38)                      # blood under the skin: cheeks, nose, ears, chin
    hd.mix('#d4846c', b(ax, y, 0, 1.708, .026, .012) * front * .4)
    hd.mix('#b9775f', b(ax, y, .064, 1.79, .032, .012) * front * .3)
    hd.mix('#b98572', b(ax, y, .06, 1.758, .028, .007) * front * .28)
    hd.mix('#f3c8a4', b(ax, y, 0, 1.88, .09, .04) * front * .35)
    beard = smooth(1.672, 1.64, y + .4 * np.clip(ax - .05, 0, 1) * -1.6) * smooth(-.06, .02, z)
    beard = np.maximum(beard, smooth(1.692, 1.682, y) * smooth(1.655, 1.662, y) * smooth(.05, .035, ax) * front)
    hd.mix('#94705c', beard * .8)
    line = face.mouth(ax)
    w = np.clip(1 - (ax / .0475) ** 2, 0, 1)
    lips = smooth(.0016, -.0008, np.where(y > line, y - line - .0132 * w ** .8 * (1 - .2 * np.exp(-(ax / .006) ** 2)), line - y - .0165 * w ** .7)) * (ax < .0475) * (z > .1)
    hd.mix(SKIN, lips).mix('#bd6f60', lips * .72)
    hd.mix('#6d332c', np.exp(-((y - line) / .0017) ** 2) * (ax < .044) * (z > .1) * .85)
    hd.mix('#4a241d', b(ax, y, .0125, 1.6925, .0062, .0036) * (z > .15) * .95)                 # nostrils
    hd.mix('#8a6248', np.exp(-((y - 1.8175 - .0125 * np.sin(np.minimum(1, np.clip((ax - .024) / .083, 0, 1) * 1.18) * math.pi * .62) + .016 * np.clip((ax - .024) / .083 - .6, 0, 1)) / (.0098 - .045 * np.clip(ax - .024, 0, .1))) ** 2) * smooth(.016, .03, ax) * smooth(.118, .1, ax) * front * .6)
    mark(hd, 5)
    parts = [hd]
    ez = face.eye_z()
    r = face.R
    for k in (-1, 1):
        parts.append(mark(face.ear(k, SKIN, 420 if lite else 1500), 5))
        white = ell('#e6ddd4', (k * face.EYE[0], face.EYE[1], ez), (r, r, r), seg=36, rows=26)
        m = white.V[white.F].mean(1)
        white.F = white.F[(m[:, 2] > ez) & (face.almond(m[:, 0], m[:, 1], k) < .001)]       # only what the lids can show
        parts.append(white)
        e = np.array([k * face.EYE[0], face.EYE[1], ez])
        look = e + (0, .0012, 0)
        parts += [ell('#2b1c12', look + (0, 0, r - .0052), (.0126, .0126, .0062), seg=18, rows=10), ell('#5b3d25', look + (0, 0, r - .0046), (.0108, .0108, .0062), seg=18, rows=10), ell('#080606', look + (0, 0, r - .0033), (.0052, .0052, .0056), seg=12, rows=8), ell('#ffffff', look + (.0038, .0042, r + .0012), (.0019, .0019, .0012), seg=6, rows=4)]
        parts.append(ell('#c98476', e + (-k * .0245, -.001, .0135), (.0042, .0038, .004), seg=8, rows=6))
        parts.append(tube('#2a1a13', face.lidline(k, True, out=.0008), [.0012] + [.0024] * 11 + [.0015], 6, 26))
        parts.append(mark(tube('#b57b66', face.lidline(k, False, out=.0002), [.0011] + [.0015] * 11 + [.0011], 5, 22), 5))
        rng = random.Random(5 + k)
        for i in range(60 if lite else 190):                                                                 # eyebrow, hair by hair
            u = rng.random()
            thick = .0084 * (1 - .7 * u) + .0014
            bx, by = .024 + u * .083, 1.8175 + .0125 * math.sin(min(1, u * 1.18) * math.pi * .62) - .016 * max(0, u - .6) + rng.uniform(-1, 1) * thick
            dx, dy = .0125, (.0095 * (1 - u) ** 1.5 - .0045 * u) + rng.uniform(-.0015, .0015)
            p = [(k * (bx + dx * t), by + dy * t) for t in (0, .5, 1)]
            parts.append(mark(tube(rng.choice(('#5e4029', '#4e3522', '#40291a')), [(q[0], q[1], z_at(*q) + .0006 + .0012 * (i_ == 1)) for i_, q in enumerate(p)], [.0011, .0015, .0005] if lite else [.0007, .0009, .0003], 3, 3, round_ends=False), 6))
    hair = blend([ell(HAIR, (0, 1.86, -.045), (.174, .172, .2), seg=30, rows=20), *[ell(HAIR, (math.sin(a) * .15, 1.745, -.06 - math.cos(a) * .128), (.03, .06, .036)) for a in np.linspace(-1.3, 1.3, 11)], *[tube(HAIR, [(k * .16, 1.85, .03), (k * .157, 1.785, .034), (k * .149, 1.725, .032)], [.02, .012, .004], 8, 8, squash=(.6, 1)) for k in (-1, 1)]], .0105, 1300 if lite else 3000, HAIR, 1, [ell(HAIR, (0, 1.7, .2), (.178, .19, .16), seg=24)])
    t = np.arctan2(hair.V[:, 0], hair.V[:, 2] + .05)
    lock = np.sin(t * 46 + hair.V[:, 1] * 34 + 2 * np.sin(hair.V[:, 1] * 23))
    hair.V += hair.normals() * (.0022 * lock)[:, None]
    hair.mix('#7a5638', smooth(.2, 1, lock) * .45).mix('#2c1a10', smooth(-.1, -1, lock) * .6)
    parts.append(mark(hair, 6))
    return parts


def fit(parts, k=.525, dy=0):
    """Headwear was modelled on a bigger head: shrink it onto this one."""
    g = join(parts)
    g.V = (g.V - (0, 1.87, -.02)) * k + (0, 1.822 + dy, -.025)
    return g


def style():
    """Swept-back hair with volume, shown whenever the cap is off: thick locks rise at the hairline and fall back over the crown."""
    rng, p = random.Random(11), [ell(HAIR, (0, 1.885, -.05), (.171, .165, .19), seg=26, rows=18)]
    for row, (n, lift, start) in enumerate(((13, .05, .0), (11, .046, .055), (9, .038, .12))):
        for i in range(n):
            a = -1.32 + 2.64 * i / (n - 1) + rng.uniform(-.05, .05)
            c, s = math.cos(a), math.sin(a)
            x, z = s * (.147 - start * .35), -.03 + c * (.176 - start)
            y = 1.905 + .05 * c + start * .75 - .035 * abs(s)
            up = lift * (.45 + .75 * max(0, c)) * rng.uniform(.88, 1.12)
            side = .028 * c + rng.uniform(-.01, .01)       # everything leans a little to one side, like a side parting
            p.append(tube(HAIR, [(x, y - .012, z), (x + side * .3, y + up * .75, z + .016 * c), (x * .97 + side, y + up * 1.15, z - .035), (x * .92 + side * 1.6, y + up * .95 + .01, z - .1), (x * .86 + side * 1.8, y + up * .3, z - .175)], [.013, .023, .0255, .021, .007], 8, 16, squash=(1, .8)))
    g = blend(p, .0072, 3400, HAIR, 1, [ell(HAIR, (0, 1.7, .2), (.178, .19, .16), seg=24)])
    x, y, z = g.V.T
    f = np.sin(x * 260 + 26 * np.sin(z * 9) + y * 30) * .6 + np.sin(x * 121 + z * 40) * .5
    g.V += g.normals() * (.0016 * f)[:, None]
    return mark(g.mix('#8a6340', smooth(.25, 1, f) * .45).mix('#24150d', smooth(-.1, -1, f) * .6), 6)


def cap():
    n = 84
    rows = []
    for t in np.linspace(0, 1, 14):
        y = 1.955 + .325 * math.sin(t * math.pi / 2)
        r = math.cos(t * math.pi / 2) ** .66
        rows.append([(max(r, .01) * .372 * math.sin(a), y + .012 * math.cos(a) * r, -.062 + max(r, .01) * .402 * math.cos(a)) for a in np.linspace(0, math.tau, n, endpoint=False)])
    crown = grid(rows, 'T3')
    a = np.arctan2(crown.V[:, 0], crown.V[:, 2] + .062)
    seam = np.abs(((a / (math.pi / 3)) % 1) - .5) > .47
    crown.mix('T4', seam * .7)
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


def grip(o, col=SKIN):
    """Hand closed around an upright pistol grip at the origin. o = side of the back of the hand (-1 for the right hand)."""
    p = [ell(col, (o * .026, .002, -.026), (.026, .047, .036), (0, o * .5, 0), 16, 12), ell(col, (o * .012, .026, -.046), (.026, .024, .022), seg=12, rows=8), tube(col, [(o * .036, -.012, -.062), (o * .03, -.004, -.04), (o * .032, 0, -.01)], [.031, .031, .026], 12, 8)]
    for i in range(1, 4):                              # three fingers wrap the grip, the index lies along the trigger guard
        y, q = .034 - .0245 * i, 1 - .06 * i
        p.append(tube(col, [(o * .036, y, -.018), (o * .05, y, .012), (o * .04, y - .002, .04), (o * .008, y - .004, .051), (-o * .022, y - .005, .042), (-o * .031, y - .005, .018)], [.0125 * q, .0142 * q, .0128 * q, .0126 * q, .0112 * q, .0098 * q], 9, 22))
    p.append(tube(col, [(o * .036, .036, -.018), (o * .047, .038, .014), (o * .043, .041, .046), (o * .026, .042, .07), (o * .008, .042, .078)], [.0125, .0138, .0122, .011, .0094], 9, 20))
    p.append(tube(col, [(o * .008, .022, -.05), (-o * .024, .036, -.036), (-o * .037, .041, -.008), (-o * .036, .04, .022)], [.018, .0165, .0135, .0105], 9, 16))
    g = blend(p, .0046, 2300, col, 1)
    x, y, z = g.V.T
    knuckle = np.exp(-((z - .012) / .009) ** 2) * (x * o > .046)
    return g.mix('#cf8a70', knuckle * .45).mix('#d08f76', smooth(.05, .075, z) * .3)


def cradle(o, col=SKIN):
    """Loose hand under the fore-end: palm up, fingers curled round the far side, thumb over the near side, so it also looks right with nothing in it. o = side the arm comes from."""
    p = [ell(col, (0, -.014, -.002), (.046, .019, .046), (0, 0, o * .12), 16, 12), ell(col, (o * .034, -.004, -.024), (.024, .02, .03), seg=12, rows=8), tube(col, [(o * .088, -.022, -.068), (o * .055, -.016, -.036), (o * .02, -.013, -.008)], [.031, .029, .02], 12, 8)]
    for i in range(4):
        z, q = .037 - .0245 * i, (.95, 1, .96, .84)[i]
        p.append(tube(col, [(o * .012, -.012, z * .9), (-o * .03, -.017, z), (-o * .05, .0, z + .002), (-o * .049, .024, z + .003), (-o * .03, .04 * q, z + .003), (-o * .008, .037 * q, z + .002)], [.0125 * q, .0142 * q, .0128 * q, .0122 * q, .0112 * q, .0096 * q], 9, 24))
    p.append(tube(col, [(o * .034, 0, -.03), (o * .048, .016, -.01), (o * .04, .04, .008), (o * .014, .053, .016)], [.0175, .016, .0132, .0104], 9, 16))
    g = blend(p, .0046, 2300, col, 1)
    x, y, z = g.V.T
    return g.mix('#cf8a70', np.exp(-((y + .004) / .009) ** 2) * (x * o < -.05) * .45)


RIGHT = ([(-.27, .05, -.06), (-.41, -.15, .06), (-.42, -.25, .26), (-.311, -.207, .488)], (-.275, -.195, .55), -1, grip)
GUN = (RIGHT, ([(.27, .05, -.06), (.38, -.18, .14), (.27, -.27, .42), (-.112, -.207, .712)], (-.2, -.185, .78), 1, cradle))
BLADE = (RIGHT, ([(.27, .05, -.06), (.4, -.2, .1), (.17, -.34, .33), (-.215, -.312, .488)], (-.254, -.3, .55), 1, grip))      # sword, axe, pickaxe, bat: the left hand under the right one


def arms(pose=GUN):
    out = []
    for pts, h, o, make in pose:
        P = [np.array(q) for q in pts]
        to = lambda t: tuple(P[2] + (P[3] - P[2]) * t)
        end = .74 if o < 0 else .82
        out.append(mark(tube(SKIN, [to(.45), to(.75), pts[3]], [.047, .04, .033], 14, 12), 5))
        up = tube('T1', [*pts[:3], to(end)], [.098, .086, .073, .049], 18, 52)
        d = np.linalg.norm(up.V - P[3], axis=1)
        e = np.linalg.norm(up.V - P[1], axis=1)
        f = np.sin(d * 58 + 3 * np.sin(up.V[:, 0] * 26 + up.V[:, 1] * 9)) * .55 + np.sin(d * 97 + 4 * np.sin(up.V[:, 1] * 21)) * .35 + .9 * np.sin(e * 85) * smooth(.17, .05, e)     # folds bunch up at the elbow
        up.V += up.normals() * (.0058 * f)[:, None]
        up.mix('T2', smooth(.1, 1.1, -f) * .3)
        cuff = tube('T2', [to(end - .15), to(end - .07), to(end)], [.0565, .0555, .0535], 18, 10, round_ends=False)
        rib = np.sin(np.arange(len(cuff.V)) * math.tau / 3)
        hem = tube('T2', [to(end - .012), to(end + .004)], [.0535, .047], 18, 3)
        cuff.V += cuff.normals() * (.0006 * rib)[:, None]
        out += [up, cuff, hem, mark(make(o), 5).tf(h)]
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
    return [up], [fore, mark(fist(k), 5)]


def fist(k, tris=2600):
    """Closed fist at the end of a forearm that points down. Knuckles are down, the back of the hand is +z, the fingers curl round to -z and the thumb (side -k) lies across them."""
    p = [tube(SKIN, [(0, -.12, 0), (0, -.2, .003), (0, -.262, .002)], [.058, .049, .036], 14, 10, squash=(1, .86)),
         ell(SKIN, (0, -.315, .008), (.05, .058, .032), seg=18, rows=12), ell(SKIN, (-k * .034, -.298, -.014), (.022, .034, .024), seg=12, rows=8), ell(SKIN, (0, -.352, -.004), (.046, .032, .03), seg=16, rows=10), ell(SKIN, (-k * .034, -.352, -.004), (.0195, .036, .036), seg=14, rows=12)]
    for i in range(4):                                 # index first, on the thumb's side
        x, q, d = -k * (.0372 - .0248 * i), (1, 1.04, 1, .88)[i], (.004, 0, .004, .013)[i]
        p.append(tube(SKIN, [(x * .8, -.318, .026), (x, -.36 + d, .029), (x, -.386 + d, .012), (x, -.39 + d, -.016), (x * .98, -.37 + d, -.037), (x * .96, -.342 + d, -.038), (x * .95, -.33 + d, -.024)], [n * q for n in (.0105, .0135, .0128, .0125, .012, .0112, .01)], 9, 26))
    p.append(tube(SKIN, [(-k * .036, -.275, -.002), (-k * .054, -.312, -.01), (-k * .056, -.348, -.026), (-k * .036, -.368, -.05), (-k * .008, -.37, -.056)], [.018, .0172, .0152, .0138, .0108], 10, 20))
    h = blend(p, .0036, tris, SKIN, 1)
    x, y, z = h.V.T
    gap = np.min([np.abs(x + k * (.0372 - .0248 * (i + .5))) for i in range(3)], 0)
    h.mix('#a8674f', np.exp(-(gap / .0032) ** 2) * smooth(-.335, -.355, y) * .7)                     # between the fingers
    h.mix('#cf8168', np.exp(-((y + .378) / .016) ** 2) * smooth(-.004, .02, z) * .5)                # knuckles
    h.mix('#a8674f', np.exp(-((np.hypot(x + k * .036, y + .345) - .026) / .003) ** 2) * (x * -k > .03) * (z > -.03) * .35)      # where the thumb presses on the index finger
    return h.mix('#c07e66', np.exp(-((y + .3) / .05) ** 2) * smooth(-.01, -.04, z) * .25)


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
    model('heroarmsK', arms(BLADE), .5, .2)
    simpler('heroarmsK', 'heroarmsK', 5200)
    model('herohair', small([style()]), .5, .1, others=h)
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
    # what phones draw, and the bandits up close: under half the triangles
    for n, tris in (('herocap', 900), ('heroarms', 3400), ('herothigh', 900), ('heroshin', 1700)):
        simpler(n, n + '2', tris)
    # the light body keeps its eyes and mouth: only the clothes are simplified, the head is built again with fewer triangles
    model('_clothes', b, .6, .18, others=h)
    simpler('_clothes', '_light', 5000)
    h2 = small(head(True))
    MODELS['herobody2'] = join([MODELS['_light'], model('_head', h2, .6, .18, others=b)])
    import skins
    skins.build_extra(small(head(True)))
    print('herobody2 ', len(MODELS['herobody2'].F), 'tris', flush=True)
    for n in ('_clothes', '_light', '_head'):
        del MODELS[n]
    # the bandits' distant version: dozens of them stand in the fort at once
    for n, tris in (('herobody', 2600), ('herocap', 260), ('heroarms', 900), ('herothigh', 260), ('heroshin', 420), ('vest', 520), ('mask', 620), ('boot', 260)):
        simpler(n, n + 'far', tris)
