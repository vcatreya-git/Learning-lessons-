"""Chart levels in code: swings, zones, trendlines and breaks, with no peeking ahead.
Education only, not financial advice. Needs numpy; pandas only to read a file.

Input: daily prices, oldest first, adjusted for splits, as arrays H (high), L (low), C (close).
    python3 levels.py prices.csv            # columns: date,open,high,low,close
    python3 levels.py prices.csv 2026-09-30 # the map as it stood on that day
    python3 levels.py prices.csv 2026-09-30 rival # the same, plus a random rival for each nearest level

A rule book in plain words comes with this file (rulebook.md). Change a number here only
before you look at results, and write down why.
"""
import sys
import numpy as np

SIDE = 5        # a swing is the most extreme day of the 5 days either side, so it is known 5 days late
LOOK = 120      # look back 120 trading days, about half a year
WIDTH = 0.02    # swing prices within 2% of the lowest one belong to the same zone
TOUCH = 2       # a zone needs at least 2 swings
BREAK = 0.01    # a break is a close more than 1% beyond the zone
BACK = 10       # a false break is back inside the zone within 10 trading days
GAP = 10        # the two swings of a trendline are at least 10 trading days apart


def swings(H, L):
    """Day numbers of the swing highs and the swing lows."""
    k, n = SIDE, len(H)
    hi = [i for i in range(k, n - k) if H[i] > max(H[i - k:i]) and H[i] >= max(H[i + 1:i + k + 1])]
    lo = [i for i in range(k, n - k) if L[i] < min(L[i - k:i]) and L[i] <= min(L[i + 1:i + k + 1])]
    return np.array(hi, int), np.array(lo, int)


def zones(H, L, hi, lo, day):
    """Zones known at the close of `day`: (bottom, top, touches, day numbers)."""
    first, last = max(0, day - LOOK), day - SIDE        # the newest 5 days can't hold a known swing
    p = sorted([(H[j], j) for j in hi if first <= j <= last] + [(L[j], j) for j in lo if first <= j <= last])
    out, group = [], []
    for price, j in p + [(float('inf'), -1)]:
        if group and price > group[0][0] * (1 + WIDTH):
            if len(group) >= TOUCH:
                out.append((group[0][0], group[-1][0], len(group), sorted(g[1] for g in group)))
            group = []
        group.append((price, j))
    return out


def nearest(Z, close):
    """The first zone under the price, the zone it is in, and the first zone above it (None if there is none)."""
    under = [z for z in Z if z[1] < close]
    inside = [z for z in Z if z[0] <= close <= z[1]]
    above = [z for z in Z if z[0] > close]
    return (under[-1] if under else None, inside[0] if inside else None, above[0] if above else None)


def breaks(C, zone, start):
    """Follow one zone from the day after `start`. Returns (day, 'up' or 'down', 'false', 'held' or 'too early')."""
    for i in range(start + 1, len(C)):
        for way, edge, s in (('up', zone[1], 1), ('down', zone[0], -1)):
            before = s * (C[i - 1] / edge - 1)
            if s * (C[i] / edge - 1) > BREAK and before <= BREAK:
                later = C[i + 1:i + 1 + BACK]
                if any(s * (c - edge) < 0 for c in later):
                    return i, way, 'false'
                return i, way, 'held' if len(later) == BACK else 'too early'
    return None


def trendline(X, C, sw, day, up=True):
    """The newest rising line under the swing lows (up=True), or falling line over the swing highs, that no
    close has crossed. X is L for up, H for down. Returns (first day, second day, step per day) or None."""
    s = 1 if up else -1
    sw = [j for j in sw if day - LOOK <= j <= day - SIDE]
    for b in range(len(sw) - 1, 0, -1):
        for a in range(b - 1, -1, -1):
            i, j = sw[a], sw[b]
            if j - i < GAP or s * (X[j] - X[i]) <= 0:
                continue
            step = (X[j] - X[i]) / (j - i)
            days = np.arange(i, day + 1)
            if (s * (C[days] - (X[i] + step * (days - i))) >= 0).all():
                return i, j, step
    return None


def usual(C, day, k):
    """The usual move over k trading days: the middle one of all k-day moves of the past year, up or down."""
    c = np.asarray(C[max(0, day - 252):day + 1], float)
    return float(np.median(np.abs(c[k:] / c[:-k] - 1)))


def show(path, when=None, extra=None):
    import pandas as pd
    d = pd.read_csv(path)
    d.columns = [c.lower() for c in d.columns]
    H, L, C = (d[c].to_numpy(float) for c in ('high', 'low', 'close'))
    day = len(d) - 1 if when is None else int(np.where(d.date <= when)[0][-1])
    hi, lo = swings(H[:day + 1], L[:day + 1])           # cut first, so nothing later can leak in
    Z = zones(H, L, hi, lo, day)
    print(d.date[day], 'close %.2f' % C[day])
    for z in reversed(Z):
        where = 'above' if z[0] > C[day] else 'below' if z[1] < C[day] else 'price is here'
        away = '' if where == 'price is here' else '%+.1f%%' % (((z[0] if where == 'above' else z[1]) / C[day] - 1) * 100)
        print('  %.2f to %.2f  %d touches  %6s  %s' % (z[0], z[1], z[2], away, where))
    # nearer than any zone, there may be a single turn: weaker, so it is named as one
    turns = sorted([(H[j], j) for j in hi if day - LOOK <= j <= day - SIDE] + [(L[j], j) for j in lo if day - LOOK <= j <= day - SIDE])
    under, _, above = nearest(Z, C[day])
    near = {}
    for side, zone_edge in (('below', under and under[1]), ('above', above and above[0])):
        t = [p for p, j in turns if (p < C[day] and min(C[j:day + 1]) >= p * (1 - BREAK) if side == 'below'
                                     else p > C[day] and max(C[j:day + 1]) <= p * (1 + BREAK))]     # and not broken since
        t = (max(t) if side == 'below' else min(t)) if t else None
        inside = any(z[0] <= t <= z[1] for z in Z) if t else False
        if t and not inside and (zone_edge is None or abs(t / C[day] - 1) < abs(zone_edge / C[day] - 1)):
            print('  single turn %.2f  %+.1f%%  %s' % (t, (t / C[day] - 1) * 100, side))
            near[side] = t
        elif zone_edge:
            near[side] = zone_edge
        else:
            print('  nothing %s in the last %d trading days' % (side, LOOK))
    if under:
        print('  for a rise, wrong below %.2f' % (under[0] * (1 - BREAK)))
    if above:
        print('  for a fall, wrong above %.2f' % (above[1] * (1 + BREAK)))
    print('  usual move: %s' % ', '.join('%.1f%% in %d days' % (usual(C, day, k) * 100, k) for k in (5, 20) if day >= 60 + k))
    if extra == 'rival':                                # same side, half as far to one and a half times as far away
        import random
        rnd = random.Random('%s %.2f' % (d.date[day], C[day]))      # the same day always gives the same rival
        for side, level in near.items():
            print('  rival for %.2f: %.2f' % (level, C[day] + rnd.uniform(0.5, 1.5) * (level - C[day])))
    for up, X, sw, name in ((True, L, lo, 'rising line'), (False, H, hi, 'falling line')):
        t = trendline(X, C, sw, day, up)
        if t:
            print('  %s through %s and %s, now at %.2f' % (name, d.date[t[0]], d.date[t[1]], X[t[0]] + t[2] * (day - t[0])))


if __name__ == '__main__':
    show(*sys.argv[1:4])
