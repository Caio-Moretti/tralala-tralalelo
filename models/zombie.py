from lib import *

# (skin, top, trousers, hair)
LOOK = [('#7fae62', '#5a7f9b', '#4a4560', '#3b2f3f'), ('#8cb87a', '#e07b35', '#3d5257', '#2b2b2b'), ('#9aa95c', '#cfc6ae', '#5d4538', '#6b4a2f'), ('#6f9a58', '#3b3436', '#2f3033', '#241d1f')]


def rot_spots(g, sk, amount=.5):
    x, y, z = g.V.T
    n = np.sin(x * 23 + 3 * np.sin(y * 17)) + np.sin(y * 29 + z * 19) + np.sin(z * 31 + x * 11)
    g.mix((sk, .62), smooth(1.0, 1.7, n) * amount)
    g.mix('#8c3038', smooth(2.0, 2.5, n) * .7)
    return g


def head(i, sk, hair):
    j = blend([ell(sk, (0, 1.72, .02), (.25, .25, .25), seg=20), ell(sk, (0, 1.56, .11), (.17, .12, .16)), ell(sk, (.13, 1.63, .17), (.08, .06, .07)), ell(sk, (-.13, 1.63, .17), (.08, .06, .07)), ell(sk, (0, 1.79, .2), (.2, .05, .08))], .022, 900, sk, 3, [ell(sk, (0, 1.545, .28), (.115, .065 + .012 * min(i, 2), .12), seg=16), ell(sk, (.1, 1.71, .275), (.07, .06, .05)), ell(sk, (-.1, 1.71, .275), (.07, .065, .05))])
    def paint(g):
        x, y, z = g.V.T
        g.paint(sk)
        rot_spots(g, sk)
        q = np.linalg.norm((g.V - (0, 1.545, .28)) / (.12, .075 + .012 * min(i, 2), .125), axis=1)
        g.mix('#4a1420', (q < 1.03) * 1.)
        for k in (-1, 1):
            q = np.linalg.norm((g.V - (k * .1, 1.71, .275)) / (.075, .07, .055), axis=1)
            g.mix((sk, .35), (q < 1.04) * 1.)
    j.paint(paint)
    p = [j]
    for k, r in ((1, .062), (-1, .05)):
        p += [ell('#fff3b0', (k * .1, 1.712, .245), (r, r, r * .8), seg=12, rows=8), ell('#c4222f', (k * .1 + .012, 1.708, .245 + r * .66), (.024, .026, .014), seg=8, rows=6)]
    for x, up, h in ((-.075, 1, .045), (-.03, 1, .035), (.045, 1, .05), (-.05, 0, .04), (.02, 0, .05), (.07, 0, .035)):
        y = 1.545 + (.06 if up else -.06)
        p.append(rod('#e6dcae', (x, y, .265), (x + .004, y + (-h if up else h), .272), .018, .01, 5, .1))
    p += [ell(sk, (k * .25, 1.7, 0), (.03, .07, .05), (0, 0, k * -.2), 9, 7) for k in (-1, 1)]
    p.append(ell((sk, .8), (0, 1.65, .275), (.03, .035, .03), seg=8, rows=6))
    if i == 3:  # clenched, snarling teeth and an open steel helmet
        for up in (1, -1):
            for j in range(-4, 5):
                p.append(box('#e6dcae', (j * .023, 1.545 + up * .024, .262 - abs(j) * .006), (.02, .046, .022), bev=.25, seg=1))
        p += [tube((sk, .7), [(k * .03, 1.775, .285), (k * .1, 1.80, .275), (k * .17, 1.835, .22)], [.02, .03, .016], 7, 7) for k in (-1, 1)]
        h = ell('#7c868b', (0, 1.79, -.02), (.3, .3, .3), seg=26, rows=20)
        c = h.V[h.F].mean(1)
        h.F = h.F[(c[:, 1] > 1.8) | (c[:, 2] < .06)]
        h.mix('#5b3a2c', (np.sin(h.V[:, 0] * 31 + h.V[:, 1] * 19) + np.sin(h.V[:, 2] * 27) > 1.1) * .6)
        p += [h, box('#4b5459', (0, 1.79, .275), (.045, .15, .03), bev=.25), torus('#4b5459', (0, 1.81, -.02), .3, .022, seg=28, k=6)]
        p += [rod('#d8cfae', (k * .27, 1.93, 0), (k * .43, 2.12, .05), .05, .006, 9, .02) for k in (-1, 1)]
    elif i == 1:  # plant worker
        p += [lathe('#f0c23c', [(.0001, .24), (.1, .235), (.2, .17), (.262, .05), (.275, -.02), (.33, -.035), (.33, -.05), (.26, -.05), (.0001, -.02)][::-1], 22).tf((0, 1.86, -.01), (-.12, 0, .1)), box('#d8a82f', (0, 2.03, -.03), (.06, .13, .36), (-.12, 0, .1), .4), cyl('#22282a', (.0, 1.965, .245), (.045, .02, .045), (1.3, 0, 0), 10)]
    else:
        n = 9 if i == 0 else 7
        c = [ell(hair, (0, 1.85, -.04), (.255, .16, .24), (-.15, 0, 0), 18)] + [rod(hair, (math.sin(a) * .15, 1.9, -.03 + math.cos(a) * .14), (math.sin(a) * (.24 if i else .2), 2.06 if i == 0 else 1.92, -.03 + math.cos(a) * (.22 if i else .2)), .07, .012, 6) for a in np.arange(n) * math.tau / n]
        p.append(blend(c, .025, 420, hair, 1))
    return p


def body(i):
    sk, top, trs, hair = LOOK[i]
    t = blend([ell(top, (0, 1.18, -.01), (.27, .24, .19), seg=20), ell(top, (0, .97, 0), (.225, .2, .17), seg=20), cyl(top, (0, .84, 0), (.215, .14, .165), seg=20), ell(top, (.22, 1.3, -.01), (.1, .09, .1)), ell(top, (-.22, 1.3, -.01), (.1, .09, .1)), rod(top, (0, 1.3, -.01), (0, 1.5, .02), .09)], .024, 1500, top, 3)
    def paint(g):
        x, y, z = g.V.T
        g.paint(top)
        g.mix((top, .7), smooth(.2, 1, np.sin(y * 34 + 3 * np.sin(x * 9))) * .35)
        g.mix(sk, smooth(1.39, 1.41, y))
        # torn cloth showing flesh
        hem = .84 + .035 * np.sin(np.arctan2(x, z) * 9)
        g.mix(sk, smooth(hem + .01, hem - .01, y))
        hole = np.minimum(np.hypot(x - .11, y - 1.02) / .085, np.hypot((x + .13) / 1.3, y - 1.22) / .05) + .12 * np.sin(np.arctan2(y - 1.02, x - .11) * 7)
        g.mix((sk, .8), (hole < 1) * (z > .05) * 1.)
        g.mix('#7a2630', smooth(.62, .4, hole) * (z > .05))
        g.mix('#5a2a26', smooth(1.4, 2.1, np.sin(x * 13 + y * 7) + np.sin(y * 19 - x * 8)) * .6)
        if i == 1:
            for b in (1.0, 1.24):
                g.mix('#f3f0c0', smooth(.03, .022, np.abs(y - b)))
    t.paint(paint)
    p = [t, *head(i, sk, hair)]
    p += [tube('#e6dcae', [(.06, 1.045 - k * .038, .165), (.11, 1.05 - k * .038, .172), (.16, 1.045 - k * .038, .145)], [.008, .013, .008], 5, 6) for k in range(3)]
    p.append(cyl('#33272b', (0, .85, 0), (.222, .045, .172), seg=18, bev=.3))
    if i == 3:
        from hero import plates
        p += [q.tf(s=(.82, 1, .84), p=(0, 0, -.005)) for q in plates('#7c868b', '#4b5459', '#7a5a34', True)]
    if i == 2:
        p += [plate('#a33a35', [(-.022, 1.38), (.022, 1.38), (.03, 1.32), (.045, 1.08), (.0, 1.02), (-.045, 1.08), (-.03, 1.32)], .014, .004, (0, 0, .19), (0, math.pi / 2, .08)), *[tube('#e9e2cf', [(k * .02, 1.41, .1), (k * .09, 1.37, .15), (k * .06, 1.31, .185)], [.03, .034, .01], 6, 6) for k in (-1, 1)]]
    if i == 1:
        p.append(box('#f4eee2', (-.1, 1.12, .185), (.09, .06, .012), (0, -.2, .1), .2, 1))
    return p


def arms(i):
    sk, top, *_ = LOOK[i]
    p = []
    for k, dy in ((-1, 0), (1, .05)):
        sl = tube(top, [(k * .27, .02, -.04), (k * .34, -.02, .1), (k * .35, 0, .27)], [.1, .095, .105], 10, 8)
        sl.mix((top, .6), smooth(.2, .29, sl.V[:, 2]))
        fl = rot_spots(tube(sk, [(k * .345, -.01, .18), (k * .35, -.02 + dy * .4, .4), (k * .34, -.02 + dy, .6)], [.07, .062, .048], 9, 10), sk)
        c = np.array([k * .34, -.03 + dy, .67])
        h = [ell(sk, c, (.07, .038, .075), seg=10, rows=7)]
        for j in range(4):
            x = (j - 1.5) * .036
            h.append(tube(sk, [c + (x, 0, .04), c + (x * 1.4, .01, .13), c + (x * 1.5, -.045, .19)], [.019, .018, .011], 5, 5))
        h.append(tube(sk, [c + (-k * .05, 0, 0), c + (-k * .1, -.01, .07)], [.02, .014], 5, 4))
        p += [sl, fl, blend(h, .013, 420, (sk, .92), 1)]
        p += [ell('#3a3a26', c + ((j - 1.5) * .054, -.045, .2), (.01, .007, .017), (.5, 0, 0), 6, 4) for j in range(4)]
    return p


def leg(i):
    sk, top, trs, _ = LOOK[i]
    t = tube(trs, [(0, .08, 0), (0, -.15, .015), (0, -.36, .02), (0, -.56, -.01)], [.125, .12, .1, .11], 12, 12)
    x, y, z = t.V.T
    t.mix((trs, .65), smooth(.3, 1, np.sin(y * 40 + 2 * np.sin(x * 20))) * .4).mix('#5a4a3a', smooth(-.35, -.58, y) * .5)
    q = np.hypot(x, y + .33) / .06 + .15 * np.sin(np.arctan2(y + .33, x) * 6)
    t.mix(sk, (q < 1) * (z > 0) * 1.).mix('#7a2630', smooth(.6, .3, q) * (z > 0))
    s = '#2e2a2c' if i != 1 else '#6b4a2a'
    return [t, cyl(sk, (0, -.62, -.01), (.06, .12, .06), seg=10), blend([ell(s, (0, -.73, .08), (.1, .075, .19)), cyl(s, (0, -.69, -.02), (.09, .12, .1), seg=12)], .02, 260, s, 2), box((s, .6), (0, -.782, .075), (.19, .035, .37), bev=.4)]


def build():
    for i in range(4):
        model(f'zombie{i}', body(i), .65, .22)
        model(f'zombiearms{i}', arms(i), .5, .15)
        model(f'zombieleg{i}', leg(i), .5, .15)
        simpler(f'zombie{i}', f'zombie{i}far', 1100 if i < 3 else 1500)
        simpler(f'zombiearms{i}', f'zombiearms{i}far', 520)
        simpler(f'zombieleg{i}', f'zombieleg{i}far', 240)
