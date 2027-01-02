"""Secondary motion laid over a shot's posed animation.

A scene's pose(t) says where everybody looks and when. This module adds what a living body does on top of that: the
head overshoots a little and settles, the chest and shoulders follow the head, weight shifts, speech nods the head,
eyes jump between fixations, ears lag behind and whip past, an ear flicks now and then, the nose twitches.
Everything is worked out once per shot from the whole motion, so any frame can be asked for in any order.
"""
import copy
import zlib
import numpy as np
from rigs.gait import GAITS

HZ, PRE = 96, .75                                       # simulation rate; seconds run in before the first frame


def spring(x, hz, damp):
    """Response of a damped spring to the target track x."""
    w, dt = 2 * np.pi * hz, 1 / HZ
    y, v, out = x[0], 0., np.empty(len(x))
    for i, a in enumerate(x):
        v += dt * (w * w * (a - y) - 2 * damp * w * v); y += dt * v; out[i] = y
    return out


def whip(push, hz, damp, most):
    """Angle of something limp, shaken by the acceleration `push`; soft limit at `most`."""
    w, dt = 2 * np.pi * hz, 1 / HZ
    y, v, out = 0., 0., np.empty(len(push))
    for i, a in enumerate(push):
        v += dt * (a - w * w * y - 2 * damp * w * v); y += dt * v; out[i] = y
    return most * np.tanh(out / most)


def accel(x):
    """Second derivative, smoothed over about two frames."""
    k = np.hanning(11); k /= k.sum()
    s = np.convolve(np.pad(x, 5, mode='edge'), k, 'valid')
    return np.gradient(np.gradient(s)) * HZ * HZ


def drift(T, rng, rates=(.21, .37, .71)):
    """Slow aimless wandering, about -1..1."""
    return sum(np.sin(2 * np.pi * r * rng.uniform(.85, 1.15) * T + rng.uniform(0, 6.3)) * a for r, a in zip(rates, (.55, .35, .25)))


def darts(T, rng):
    """Eye jumps: hold, then move within two frames."""
    at, v = [T[0]], [0.]
    while at[-1] < T[-1]:
        at.append(at[-1] + rng.uniform(.45, 1.5)); v.append(rng.normal(0, .5))
    k = np.searchsorted(at, T, 'right') - 1
    return np.convolve(np.pad(np.clip(np.array(v)[k], -1, 1), 3, mode='edge'), np.ones(7) / 7, 'valid')


def flicks(T, rng, every):
    """Single quick ear flicks."""
    out, t = np.zeros(len(T)), T[0] + rng.uniform(.2, every)
    while t < T[-1]:
        q = np.clip((T - t) / .26, 0, 1); out += np.sin(np.pi * q ** .6) * rng.uniform(.6, 1.); t += rng.uniform(.5, 1.5) * every
    return out


def actors(p, path=()):
    """Every posed animal inside a pose, by its path."""
    if isinstance(p, dict):
        if 'yaw' in p and 'pitch' in p:
            yield path, p
        for k, v in p.items():
            yield from actors(v, path + (k,))
    elif isinstance(p, list):
        for i, v in enumerate(p):
            yield from actors(v, path + (i,))


def find(p, path):
    for k in path:
        p = p[k]
    return p


def track(tr, name):
    """One channel over the run-in and the shot; the run-in mirrors the start so that speeds carry on."""
    x = np.array([f(name) for f in tr], float); n = int(PRE * HZ)
    return np.r_[2 * x[0] - x[1:n + 1][::-1], x]


def perform(tr, seed, mood):
    """All additions for one animal: dict of channel -> array over the simulation clock."""
    rng = np.random.default_rng(seed)
    first = tr[0]('_'); ch = lambda k, i=None: track([lambda q, f=f: (f('_')[q] if i is None else f('_')[q][i]) for f in tr], k)
    hare, bust, gait = 'ears' in first, 'at' not in first, first.get('gait')
    planted, limp = gait is not None, first.get('hold', 0) or first['size'] < .5 if 'size' in first else False
    yaw, pitch, roll, jaw = ch('yaw'), ch('pitch'), ch('roll'), ch('jaw')
    T = np.arange(len(yaw)) / HZ - PRE; add = {}
    asleep = first.get('open', 1) == 0
    calm = mood.get('calm', 1.) * (.25 if asleep or limp else .45 if planted else 1.)
    for k, x, g in (('yaw', yaw, 1.8), ('pitch', pitch, 1.8), ('roll', roll, 1.8)):        # overshoot and settle
        add[k] = g * (spring(x, 2.3, .42) - spring(x, 2.3, 1.)) + calm * {'yaw': .030, 'pitch': .022, 'roll': .030}[k] * drift(T, rng)
    talk = 0 * T
    if np.ptp(jaw) > .16 and gait not in ('run', 'gallop') and not limp:                      # stressed syllables carry the head and brows
        env = spring(np.maximum(jaw - np.median(jaw) * .5, 0), 3.0, .9); slow = spring(env, .8, 1.)
        talk = (env - slow) / max(np.ptp(env - slow), .05)
        add['pitch'] += -.19 * talk; add['roll'] += .05 * slow / max(slow.max(), .05) * np.sin(2 * np.pi * .9 * T + rng.uniform(0, 6)); add['yaw'] += .05 * spring(talk, 1.2, .8)
        if hare:
            add['frown'] = .16 * talk; add['open'] = .07 * talk
    if not planted and not limp:
        follow = spring(yaw - yaw[int(PRE * HZ)], 1.1, .75)                                       # shoulders come after the head
        sway, lean = drift(T, rng, (.17, .31, .55)), drift(T, rng, (.19, .33, .6))
        nod = spring(pitch + add['pitch'], 1.3, .7); nod = nod - nod[int(PRE * HZ)]
        if bust:
            add['twist'] = .38 * follow + .02 * sway; add['yaw'] -= .38 * follow
            add['bow'] = -.26 * nod + .012 * lean + .045 * talk; add['tip'] = .022 * sway; add['pitch'] += add['bow']
        else:
            add['turn'] = .45 * follow + .02 * sway * calm; add['yaw'] -= .45 * follow
            add['lean'] = -.30 * nod + .026 * lean * calm + .06 * talk; add['pitch'] += add['lean']
            add['tip'] = .040 * sway * calm; add['roll'] -= .5 * add['tip']
    if hare:
        add['look_x'], add['look_z'] = .07 * calm * darts(T, rng), .05 * calm * darts(T, rng)
        size = first['size']; x, y, z = (ch('at', i) for i in range(3)); turn = ch('turn')
        c = pitch + add['pitch']
        if planted:
            w, cyc, m = ch('walk'), first.get('cycle', 1.95), 1 - (ch('still') if 'still' in first else 0)
            G = GAITS[gait]; z = z + size * m * np.array([G['rise'](q) for q in w]); c = c - .15 * m * np.array([G['pitch'](q) for q in w])
        ahead = np.cos(turn) * accel(-y) + np.sin(turn) * accel(x)                          # the face looks along -Y at turn 0
        side = accel(roll + add['roll']) * .6 + .5 * accel(yaw + add['yaw'] + turn)
        for s in (0, 1):
            back = track([lambda q, f=f: f('_')['ears'][s][0] for f in tr], 0)
            push = (accel(z) * np.sin(back) + ahead * np.cos(back)) / (.62 * size) * 1.6 - accel(c) * 1.1 - .7 * accel(back)
            hz = rng.uniform(2.9, 3.4)
            add['bend', s] = whip(push, hz, .26, .62) + .05 * calm * drift(T, rng, (.5, .9, 1.7)); add['fan', s] = whip(-side, hz * 1.07, .24, .40)
            add['flick', s] = flicks(T, rng, 2.6) * (0. if planted or asleep or limp else .30)
        sniff = np.clip(drift(T, rng, (.4, .7, 1.1)) * 2, 0, 1)
        add['sniff'] = sniff * np.sin(2 * np.pi * 5.5 * T) * (0. if limp else 1.)
        add['chest'] = np.sin(2 * np.pi * T * rng.uniform(.75, .95) * mood.get('breath', 1.) + rng.uniform(0, 6))
    else:
        add['gaze_x'], add['gaze_z'] = .06 * darts(T, rng), .04 * darts(T, rng)
        lag = whip(-accel(pitch + add['pitch']) * .5, 4.2, .35, .25)
        add['ear_l'], add['ear_r'] = lag + .20 * flicks(T, rng, 2.9), lag + .20 * flicks(T, rng, 2.9)
    return add


def live(shot):
    """The shot's pose(t) with secondary motion added."""
    steps = np.arange(int(max(shot.DUR, PRE) * HZ) + HZ // 2) / HZ
    poses = [shot.pose(min(t, shot.DUR)) for t in steps]
    cast = {path: perform([lambda q, a=find(p, path): a for p in poses], zlib.crc32(repr(path).encode()) + 7, getattr(shot, 'MOOD', {}))
            for path, _ in actors(poses[0])}

    def pose(t):
        p = copy.deepcopy(shot.pose(t)); i = min(int(round((t + PRE) * HZ)), len(steps) + int(PRE * HZ) - 1)
        for path, add in cast.items():
            a = find(p, path)
            for k, v in add.items():
                v = float(v[i])
                if isinstance(k, tuple) or k in ('twist', 'bow', 'tip', 'sniff', 'chest'):
                    continue
                if k in ('ear_l', 'ear_r'):
                    a[k] = (a[k][0] + (v if k == 'ear_l' else -v), a[k][1] + .6 * abs(v))
                elif k in a:
                    a[k] += v * (1. if k != 'open' or a['open'] > .5 else 0.)
            for k in ('twist', 'bow', 'tip', 'sniff', 'chest'):
                if k in add:
                    a[k] = float(add[k][i])
            if 'ears' in a:
                a['whip'] = [(float(add['bend', s][i]), float(add['fan', s][i])) for s in (0, 1)]
                a['ears'] = [(b + .35 * a['whip'][s][0] + float(add['flick', s][i]), o + (.35 * a['whip'][s][1] + .4 * float(add['flick', s][i])) * 1.) for s, (b, o) in enumerate(a['ears'])]
        return p

    return pose
