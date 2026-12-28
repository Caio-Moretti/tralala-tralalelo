from lib import *

# (skin, top, trousers, hair, shoes)
LOOK = [('#8d9a78', '#4d6273', '#3a3742', '#2a2422', '#2a2728'), ('#96a184', '#b4622f', '#39474c', '#2b2724', '#4e3824'),
        ('#a0a382', '#b9b2a0', '#54433a', '#4a382a', '#2c2725'), ('#83906c', '#393437', '#2f3033', '#241d1f', '#262324')]
LEAN = .13


def nz(p, f, s=0):
    """Smooth pseudo noise, about -1..1."""
    x, y, z = (p * f).T
    return (np.sin(x + 1.7 * np.sin(y * .8 + s) + s) + np.sin(y * 1.1 + 1.9 * np.sin(z * .9 + s * 2) + 2) + np.sin(z * 1.2 + 1.5 * np.sin(x * 1.1 + 4) + s * 3)) / 3


def push(g, d):
    g.V = g.V + g.normals() * np.asarray(d)[:, None]
    return g


def lean(g):
    """Hunch: the higher, the further forward, and the neck cranes."""
    y = g.V[:, 1]
    k = np.clip((y - .92) / .8, 0, 1.3)
    g.V[:, 2] += LEAN * k ** 1.6
    g.V[:, 1] -= .02 * k ** 2
    return g


def decay(g, sk, amount=1):
    n, m = nz(g.V, 26, 1), nz(g.V, 55, 5)
    g.mix((sk, .6), smooth(.1, .7, n) * .55 * amount)
    g.mix('#6b5560', smooth(.25, .75, nz(g.V, 17, 9)) * .45 * amount)
    g.mix('#5a231f', smooth(.42, .62, n * .6 + m * .5) * .85 * amount)
    return g


def head(i, sk, hair):
    e, r = ell, 1 if i != 2 else -1
    skull = [e(sk, (0, 1.765, -.012), (.1, .122, .122), seg=26, rows=18), e(sk, (0, 1.675, .035), (.07, .09, .075), seg=20), e(sk, (0, 1.6, .078), (.034, .024, .028)),
             e(sk, (0, 1.772, .098), (.07, .014, .02)), rod(sk, (0, 1.76, .108), (0, 1.712, .136), .011, .016, 10), e(sk, (0, 1.706, .124), (.022, .011, .016))]
    for k in (-1, 1):
        skull += [e(sk, (k * .056, 1.712, .078), (.025, .015, .03), (0, k * .5, k * -.2)), e(sk, (k * .1, 1.728, -.005), (.012, .034, .022), (0, k * .5, 0)),
                  rod(sk, (k * .062, 1.69, .0), (k * .034, 1.6, .07), .02, .017, 9), rod(sk, (k * .045, 1.63, -.03), (k * .07, 1.47, -.02), .024, .03, 9)]
    skull += [rod(sk, (0, 1.68, -.03), (0, 1.44, -.02), .056, .062, 14)]
    gape = (.03, .021 + .006 * (i % 3), .05)
    cut = [e(sk, (k * .038, 1.738, .122), (.0235, .0175, .03)) for k in (-1, 1)] + [e(sk, (0, 1.642, .112), gape, seg=16)] + \
          [e(sk, (k * .083, 1.662, .07), (.02, .03, .034), (0, k * .3, 0)) for k in (-1, 1)]
    g = blend(skull, .0075, 4200 if i != 3 else 3200, sk, 3, cut)
    push(g, .0022 * nz(g.V, 60, 2) + .0018 * nz(g.V, 120, 4))

    def paint(g):
        g.paint(sk)
        decay(g, sk)
        x, y, z = g.V.T
        for k in (-1, 1):
            q = np.linalg.norm((g.V - (k * .038, 1.738, .112)) / (.034, .029, .035), axis=1)
            g.mix('#3a2230', smooth(1.35, .75, q) * .85)
        q = np.linalg.norm((g.V - (0, 1.642, .112)) / np.array(gape), axis=1)
        g.mix('#5b1d1a', smooth(1.75, 1.12, q) * .9).mix('#1d0a0b', (q < 1.05) * 1.)
        run = smooth(.035, .012, np.abs(x + .006 * np.sin(y * 90))) * smooth(1.63, 1.6, y) * (z > .03)
        g.mix('#4c1210', run * .9)
        # one cheek has rotted down to the bone
        q = np.linalg.norm((g.V - (r * .06, 1.672, .075)) / (.026, .032, .05), axis=1) + .18 * nz(g.V, 70)
        g.mix('#4a1614', smooth(1.25, .95, q)).mix('#b9ab8c', smooth(.62, .45, q) * .8)
    g.paint(paint)
    p = [g, e('#2a0d0e', (0, 1.642, .07), (.034, .03, .03), seg=10, rows=7)]
    for k in (-1, 1):
        dead = k == r and i != 1
        p += [e('#c9c8ae' if not dead else '#8f8f7c', (k * .038, 1.737, .0935), (.0175, .0165, .0175), seg=16, rows=12), e((sk, .62), (k * .038, 1.7485, .0965), (.0225, .0085, .0185), (.25, 0, k * -.22), 14, 8), e((sk, .55), (k * .038, 1.7262, .0955), (.021, .0062, .0172), (-.2, 0, k * .1), 14, 8)]
        p += [e('#7d2f22' if not dead else '#a7a899', (k * .038 + .002, 1.7365, .1095), (.0066, .0066, .0032), seg=12, rows=6)]
        if not dead:
            p.append(e('#0d0808', (k * .038 + .002, 1.7365, .1121), (.003, .003, .0016), seg=8, rows=5))
    rnd = random.Random(i + 3)
    for up in (1, -1):
        for j in range(-4, 5):
            if rnd.random() < .22:
                continue
            x, h = j * .0068, rnd.uniform(.011, .018)
            z = .121 - abs(j) ** 1.7 * .0021
            y0 = 1.642 + up * (gape[1] * (1 - (abs(j) / 5.4) ** 2) ** .5 + .003)
            p.append(rod(('#b5a67c', rnd.uniform(.72, 1.05)), (x, y0, z), (x + rnd.uniform(-.002, .002), y0 - up * h, z + .001), .0036, .0022, 6))
    hx, hy, hz = 0, 1.765, -.012
    if i == 3:
        h = ell('#6d7478', (0, 1.775, -.012), (.132, .14, .15), seg=30, rows=22)
        c = h.V[h.F].mean(1)
        h.F = h.F[(c[:, 1] > 1.785) | (c[:, 2] < .03) & (c[:, 1] > 1.68)]
        h.mix('#5b3a2c', smooth(.1, .5, nz(h.V, 32, 3)) * .8)
        p += [h, box('#4b5459', (0, 1.755, .142), (.02, .075, .012), bev=.25), torus('#4b5459', (0, 1.788, -.012), .136, .009, seg=30, k=6, squash=1)]
        p += [rod('#c4b996', (k * .12, 1.86, -.01), (k * .215, 1.97, .03), .024, .003, 10, .02) for k in (-1, 1)]
    elif i == 1:
        h = lathe('#c99a2c', [(.0001, .098), (.05, .094), (.095, .068), (.122, .02), (.128, -.02), (.158, -.03), (.158, -.037), (.12, -.036), (.0001, -.02)][::-1], 30).tf((.004, 1.835, -.008), (-.1, 0, .11), (1, 1, 1.12))
        h.mix('#5e5340', smooth(.05, .55, nz(h.V, 30, 2)) * .7)
        p += [h, box('#a87f24', (.0, 1.925, -.01), (.02, .03, .2), (-.1, 0, .11), .4)]
    else:
        cap = ell(hair, (hx, hy + .008, hz - .008), (.103, .122, .124), seg=26, rows=18)
        c = cap.V[cap.F].mean(1)
        edge = 1.785 - .11 * smooth(.05, -.07, c[:, 2]) + .014 * nz(c, 60, 3)
        bald = nz(c, 24, 6 + i) > .55
        cap.F = cap.F[(c[:, 1] > edge) & ~bald]
        cap.shade(.75 + .35 * nz(cap.V, 90))
        p.append(cap)
        for j in range(74):  # matted strands that hang from the scalp
            a, u = rnd.uniform(0, math.tau), rnd.uniform(.25, 1.25)
            d = np.array([math.sin(a) * math.sin(u), math.cos(u), math.cos(a) * math.sin(u)])
            s = np.array([hx, hy, hz]) + d * (.103, .124, .125)
            if s[2] > .07 and s[1] < 1.83:
                continue
            l = rnd.uniform(.025, .06) if i else rnd.uniform(.03, .085)
            out = d * (1, 0, 1) + (rnd.uniform(-.4, .4), 0, rnd.uniform(-.4, .4))
            m, t = s + d * .008 + out * l * .35, s + out * l * .5 + (0, -l * .9, 0)
            p.append(tube((hair, rnd.uniform(.7, 1.35)), [s - d * .004, m, t], [.0065, .005, .0012], 4, 4, round_ends=False))
    for q in p:  # sunk between the shoulders
        q.V[:, 1] -= .038 * smooth(1.44, 1.6, q.V[:, 1])
    # the head is a touch larger than life so it reads from across the street
    for q in p:
        q.V = (q.V - (0, 1.55, 0)) * (1 + .13 * smooth(1.5, 1.62, q.V[:, 1]))[:, None] + (0, 1.55, 0)
    return p


def folds(V, s=0):
    x, y, z = V.T
    a = np.arctan2(x, z)
    f = np.sin(y * 62 + 5 * np.sin(a * 1.5 + s) + 3 * np.sin(y * 17 + a * 2))
    return .6 * np.sign(f) * np.abs(f) ** .7 * (.5 + .5 * np.sin(y * 11 + a * 3 + s)) + .4 * nz(V, 30, s)


def body(i):
    sk, top, trs, hair, _ = LOOK[i]
    t = [ell(top, (0, 1.3, -.01), (.168, .17, .112), seg=26, rows=16), ell(top, (0, 1.38, -.02), (.18, .075, .095), seg=22), ell(top, (0, 1.1, 0), (.142, .17, .1), seg=24), ell(top, (0, .955, 0), (.163, .11, .118), seg=24), cyl(top, (0, .885, 0), (.17, .1, .125), seg=24)]
    t += [q for k in (-1, 1) for q in (ell(top, (k * .175, 1.415, -.012), (.06, .055, .062)), rod(top, (k * .05, 1.485, -.025), (k * .175, 1.44, -.018), .046, .05), ell(top, (k * .075, 1.335, .075), (.07, .055, .032)))]
    hole = (-.085 if i % 2 else .085, 1.17, .1)
    g = blend(t, .011, 5200, top, 3, [ell(top, (hole[0], hole[1], .115), (.055, .068, .045), (0, 0, .2), seg=16)])
    x, y, z = g.V.T
    near = np.linalg.norm((g.V - hole) / (.075, .085, .08), axis=1)
    push(g, .0085 * folds(g.V, i) * smooth(.9, 1.15, near) + .006 * smooth(1.0, .87, y))
    x, y, z = g.V.T
    a = np.arctan2(x, z)
    hem = .862 + .02 * np.sin(a * 7 + i) + .016 * np.sin(a * 17)
    c = g.V[g.F].mean(1)
    g.F = g.F[c[:, 1] > .862 + .02 * np.sin(np.arctan2(c[:, 0], c[:, 2]) * 7 + i) + .016 * np.sin(np.arctan2(c[:, 0], c[:, 2]) * 17)]

    def paint(g):
        x, y, z = g.V.T
        g.paint(top)
        g.shade(.86 + .26 * folds(g.V, i))
        g.mix('#3b3128', smooth(-.1, .6, nz(g.V, 14, 3)) * .55).mix('#2b2420', smooth(hem + .06, hem, y) * .7)
        if i == 1:
            for b in (1.03, 1.29):
                g.mix('#c9c79a', smooth(.022, .017, np.abs(y - b)) * .85)
        blood = nz(g.V, 21, 7)
        g.mix('#43100e', smooth(.05, .3, blood + .9 * smooth(.09, .0, np.abs(x)) * smooth(1.05, 1.45, y) * (z > 0) - .35) * .92)
        g.mix('#5a1a17', smooth(1.3, 1.02, near + .12 * nz(g.V, 60)) * .95).mix('#2c0b0c', smooth(.95, .75, near))
    g.paint(paint)
    p = [g]
    for k in range(4):  # ribs in the open wound
        y0, s = 1.215 - k * .028, hole[0] / abs(hole[0])
        p.append(tube(('#b7a883', .8 + .06 * k), [(hole[0] - s * .055, y0 + .012, .085), (hole[0], y0, .098 - k * .001), (hole[0] + s * .055, y0 - .006, .07)], [.0055, .008, .006], 7, 7))
    p.append(ell('#5c1c1b', (hole[0], 1.165, .062), (.05, .062, .03), seg=12, rows=8))
    # trousers seat under the torn hem, belt
    seat = blend([ell(trs, (0, .87, 0), (.152, .085, .112), seg=20), ell(trs, (-.075, .81, 0), (.085, .08, .095)), ell(trs, (.075, .81, 0), (.085, .08, .095))], .014, 700, trs, 2)
    seat.shade(.85 + .25 * folds(seat.V, 2))
    p.append(seat)
    if i in (0, 2):  # open collar
        p += [tube((top, .95), [(k * .03, 1.49, -.085), (k * .085, 1.485, -.02), (k * .06, 1.455, .07), (k * .02, 1.41, .098)], [.014, .017, .015, .006], 7, 10, (1, .5)) for k in (-1, 1)]
    if i == 2:
        tie = plate('#5e1f1d', [(-.016, 1.41), (.016, 1.41), (.013, 1.385), (.03, 1.16), (.006, 1.12), (-.026, 1.17), (-.013, 1.385)], .009, .003, (.004, 0, .128), (-.02, math.pi / 2, 0))
        push(tie, .003 * nz(tie.V, 50))
        p.append(tie)
    if i == 1:
        p.append(box('#c9c2b0', (.085, 1.3, .118), (.06, .04, .006), (-.1, .2, .1), .2, 1))
    if i == 3:
        from hero import plates
        p += [q.tf(s=(.68, 1, .62), p=(0, .02, -.005)) for q in plates('#6d7478', '#4b5459', '#6a4e30', True)]
    p += head(i, sk, hair)
    return [lean(q) for q in p]


def hand(sk, c, k, curl):
    h = [ell(sk, c, (.036, .017, .045), seg=14, rows=9)]
    for j in range(4):
        x, l = (j - 1.5) * .0185, (.9, 1.05, 1, .8)[j]
        a = c + (x, .004, .036)
        b = a + (x * .35, .006, .042 * l)
        d = b + (x * .15, -.018 - curl * .5, .028 * l)
        f = d + (0, -.03 * l, .006 - curl * .3)
        h.append(tube(sk, [a, b, d, f], [.0095, .0098, .0085, .0055], 7, 9))
    th = [c + (-k * .028, 0, -.01), c + (-k * .056, -.008, .018), c + (-k * .06, -.026, .044)]
    h.append(tube(sk, th, [.012, .0105, .006], 7, 7))
    g = blend(h, .0062, 1500, sk, 1)
    decay(g, sk, .9)
    x, y, z = g.V.T
    g.mix('#40110f', smooth(c[2] + .05, c[2] + .11, z) * .8)
    nails = []
    for j in range(4):
        x, l = (j - 1.5) * .0185, (.9, 1.05, 1, .8)[j]
        q = c + (x * 1.5, -.05 * l + .0 - curl * .5, .036 + .07 * l + .009 - curl * .3)
        nails.append(ell('#3b3527', q, (.0048, .013, .0035), (.2, 0, 0), 6, 5))
    return [g, *nails]


def arms(i):
    sk, top, *_ = LOOK[i]
    p = []
    for k in (-1, 1):
        dy, curl = (.07, .0) if k > 0 else (-.05, .014)
        el, wr = np.array([k * .235, -.13, .15]), np.array([k * .19, -.1 + dy, .405])
        sl = tube(top, [(k * .165, .01, -.02), (k * .215, -.045, .045), el * (1, 1, 1), el * .72 + wr * .28], [.066, .062, .056, .06], 18, 18)
        push(sl, .0075 * folds(sl.V[:, [0, 2, 1]] * (1, .9, 1), i + k))
        c = sl.V[sl.F].mean(1)
        cut = (.205 if k > 0 else .235) + .018 * np.sin(np.arctan2(c[:, 0] - k * .22, c[:, 1] + .12) * 6)
        sl.F = sl.F[c[:, 2] < cut]
        sl.shade(.86 + .24 * folds(sl.V[:, [0, 2, 1]], i + k)).mix('#3b3128', smooth(0, .6, nz(sl.V, 15, 2)) * .5).mix('#43100e', smooth(.13, .23, sl.V[:, 2] + .03 * nz(sl.V, 40)) * .75)
        fa = blend([tube(sk, [el + (0, .01, -.05), el, el * .6 + wr * .4, wr], [.04, .042, .041, .024], 14, 14), ell(sk, el + (k * .01, -.028, -.005), (.018, .018, .02)), rod(sk, el * .4 + wr * .6 + (0, .014, 0), wr + (0, .008, .015), .012, .011, 8)], .009, 1100, sk, 2)
        push(fa, .002 * nz(fa.V, 70, 1))
        decay(fa, sk)
        q = np.linalg.norm((fa.V - (el * .45 + wr * .55 + (0, .03, 0))) / (.026, .03, .06), axis=1) + .15 * nz(fa.V, 80)
        fa.mix('#4a1412', smooth(1.2, .9, q)).mix('#a89a78', smooth(.5, .35, q) * .7)
        p += [sl, fa, *hand(sk, wr + (0, -.004, .045), k, curl)]
    return p


def leg(i):
    sk, top, trs, _, s = LOOK[i]
    t = tube(trs, [(0, .05, 0), (0, -.13, .012), (0, -.34, .022), (0, -.5, -.004), (0, -.665, -.012)], [.092, .087, .068, .066, .072], 20, 30, round_ends=False)
    x, y, z = t.V.T
    push(t, .0075 * folds(t.V * (1, .8, 1), i * 2 + 1) * (.5 + smooth(-.2, -.6, y)) + .006 * np.sin(y * 95) * smooth(-.5, -.62, y))
    c = t.V[t.F].mean(1)
    t.F = t.F[c[:, 1] > -.655 + .02 * np.sin(np.arctan2(c[:, 0], c[:, 2]) * 5 + i)]
    x, y, z = t.V.T
    t.shade(.84 + .26 * folds(t.V * (1, .8, 1), i * 2 + 1)).mix('#4a3f33', smooth(-.25, -.66, y + .08 * nz(t.V, 20)) * .75)
    q = np.hypot(x - .015, (y + .33) / 1.2) / .034 + .25 * nz(t.V, 60)
    t.mix('#38100f', smooth(1.5, 1.0, q) * (z > 0)).mix(sk, smooth(.85, .7, q) * (z > 0)).mix('#5a1a17', smooth(.45, .3, q) * (z > 0))
    ft = blend([ell(s, (0, -.752, .1), (.047, .03, .085), seg=18), ell(s, (0, -.735, .03), (.044, .045, .07)), ell(s, (0, -.74, -.045), (.04, .045, .045)), rod(s, (0, -.72, -.02), (0, -.64, -.018), .045, .05)], .009, 900, s, 2)
    push(ft, .0025 * nz(ft.V, 45, 3))
    ft.shade(.9 + .25 * nz(ft.V, 40)).mix('#54483a', smooth(-.72, -.78, ft.V[:, 1]) * .6)
    sole = grid([[(.05 * w * math.cos(a) * (1 if math.sin(a) > -.2 else .86), y, .045 + .138 * w * math.sin(a)) for a in np.linspace(0, math.tau, 22, endpoint=False)] for y, w in ((-.8, .95), (-.797, 1), (-.778, 1), (-.775, .96))], (s, .55))
    lace = [tube((s, 1.7), [(-.022, -.722 + j * .011, .1 - j * .022), (0, -.713 + j * .012, .106 - j * .022), (.022, -.722 + j * .011, .1 - j * .022)], [.003] * 3, 4, 5) for j in range(4)]
    return [t, ft, sole, *lace]


def build():
    for i in range(4):
        model(f'zombie{i}', body(i), .72, .16)
        model(f'zombiearms{i}', arms(i), .55, .1)
        model(f'zombieleg{i}', leg(i), .5, .1)
        simpler(f'zombie{i}', f'zombie{i}far', 1500)
        simpler(f'zombiearms{i}', f'zombiearms{i}far', 620)
        simpler(f'zombieleg{i}', f'zombieleg{i}far', 260)
