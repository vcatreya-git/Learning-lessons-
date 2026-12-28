"""Candlestick rulebook in code: pattern rules plus one trade plan, applied the same way to any stock.
Education only, not financial advice. Needs pandas. Input: a DataFrame with columns o, h, l, c
(open, high, low, close), oldest candle first, prices adjusted for splits.

    signals = find(df)                 # every pattern, with its trigger, target and wrong-if level
    results = [play(df, s) for s in signals]
"""
import pandas as pd

WAIT = 5      # candles allowed for the confirming close
HOLD = 20     # candles before the time stop (about a month of daily candles; use 5 for a one-week trade, 8 on weekly)


def parts(df):
    d = df.copy()
    d['body'] = (d.c - d.o).abs()
    d['rng'] = (d.h - d.l).clip(lower=1e-9)
    d['up'] = d.h - d[['o', 'c']].max(axis=1)      # upper wick
    d['lo'] = d[['o', 'c']].min(axis=1) - d.l      # lower wick
    d['avg'] = d.body.rolling(10).mean().shift(1)  # usual body size, from the 10 candles before
    d['atr'] = d.rng.rolling(14).mean().shift(1)   # usual candle height
    sma = d.c.rolling(20).mean()
    # trend going INTO a candle: where the close before it sat against a rising or falling 20-candle average
    d['dn'] = ((d.c < sma) & (sma < sma.shift(5))).shift(1, fill_value=False)
    d['upt'] = ((d.c > sma) & (sma > sma.shift(5))).shift(1, fill_value=False)
    return d


def find(df):
    d = parts(df)
    R = d.to_dict('records')
    out = []

    def add(name, side, i, n):
        hi = max(r['h'] for r in R[i - n + 1:i + 1]); lo = min(r['l'] for r in R[i - n + 1:i + 1])
        ht = hi - lo
        out.append(dict(name=name, side=side, i=i, n=n, high=hi, low=lo, height=ht,
                        trigger=hi if side > 0 else lo,
                        target=hi + ht if side > 0 else lo - ht,
                        wrong=lo if side > 0 else hi))

    for i in range(26, len(R)):
        a, b, c = R[i - 2], R[i - 1], R[i]
        g = lambda r: r['c'] > r['o']
        red = lambda r: r['c'] < r['o']
        long = lambda r: r['body'] >= r['avg']
        mid = lambda r: (r['o'] + r['c']) / 2
        big = c['rng'] >= 0.8 * c['atr']
        # one candle
        if c['body'] > 0 and big and c['lo'] >= 2 * c['body'] and c['up'] <= 0.15 * c['rng']:
            if c['dn']: add('Hammer', 1, i, 1)
            elif c['upt']: add('Hanging man', -1, i, 1)
        if c['body'] > 0 and big and c['up'] >= 2 * c['body'] and c['lo'] <= 0.15 * c['rng']:
            if c['upt']: add('Shooting star', -1, i, 1)
            elif c['dn']: add('Inverted hammer', 1, i, 1)
        # two candles (trend is read before the first one)
        if b['dn'] and red(b) and g(c):
            if c['o'] <= b['c'] and c['c'] >= b['o'] and c['body'] > b['body']: add('Bullish engulfing', 1, i, 2)
            elif long(b) and c['o'] < b['c'] and mid(b) < c['c'] < b['o']: add('Piercing line', 1, i, 2)
            elif long(b) and c['o'] >= b['c'] and c['c'] <= b['o'] and c['body'] <= 0.5 * b['body']: add('Bullish harami', 1, i, 2)
        if b['upt'] and g(b) and red(c):
            if c['o'] >= b['c'] and c['c'] <= b['o'] and c['body'] > b['body']: add('Bearish engulfing', -1, i, 2)
            elif long(b) and c['o'] > b['c'] and b['o'] < c['c'] < mid(b): add('Dark cloud cover', -1, i, 2)
            elif long(b) and c['o'] <= b['c'] and c['c'] >= b['o'] and c['body'] <= 0.5 * b['body']: add('Bearish harami', -1, i, 2)
        # three candles
        small = b['body'] <= 0.4 * a['body']
        if a['dn'] and red(a) and long(a) and small and max(b['o'], b['c']) <= mid(a) and g(c) and c['c'] > mid(a): add('Morning star', 1, i, 3)
        if a['upt'] and g(a) and long(a) and small and min(b['o'], b['c']) >= mid(a) and red(c) and c['c'] < mid(a): add('Evening star', -1, i, 3)
        if all(g(r) and r['body'] >= 0.7 * r['avg'] and r['up'] <= 0.3 * r['rng'] for r in (a, b, c)) and a['c'] < b['c'] < c['c'] \
                and a['o'] <= b['o'] <= a['c'] and b['o'] <= c['o'] <= b['c']: add('Three white soldiers', 1, i, 3)
        if all(red(r) and r['body'] >= 0.7 * r['avg'] and r['lo'] <= 0.3 * r['rng'] for r in (a, b, c)) and a['c'] > b['c'] > c['c'] \
                and a['o'] >= b['o'] >= a['c'] and b['o'] >= c['o'] >= b['c']: add('Three black crows', -1, i, 3)
        # continuation: a long candle, a short rest inside its range (2 to 4 small candles), then a new close beyond it
        for k in (4, 3, 2):
            f = R[i - k - 1]; rest = R[i - k:i]
            if not long(f) or any(r['body'] > 0.5 * f['body'] or r['h'] > f['h'] or r['l'] < f['l'] for r in rest): continue
            if g(f) and f['upt'] and g(c) and c['c'] > f['c']: add('Rising methods', 1, i, k + 2); break
            if red(f) and f['dn'] and red(c) and c['c'] < f['c']: add('Falling methods', -1, i, k + 2); break
    return out


def play(df, s, wait=WAIT, hold=HOLD):
    """Wait for a close beyond the pattern, enter there, then see which comes first on a closing basis."""
    C = df.c.values; i = s['i']; sd = s['side']
    start = i if sd * (C[i] - s['trigger']) > 0 else i + 1
    for e in range(start, min(i + wait + 1, len(C))):
        if sd * (C[e] - s['wrong']) < 0: return dict(s, state='no trigger')
        if sd * (C[e] - s['trigger']) > 0: break
    else:
        return dict(s, state='no trigger' if i + wait < len(C) else 'waiting')
    ent = C[e]; risk = sd * (ent - s['wrong'])
    for x in range(e + 1, min(e + hold + 1, len(C))):
        if sd * (C[x] - s['target']) >= 0: return dict(s, state='target', e=e, x=x, R=sd * (C[x] - ent) / risk)
        if sd * (C[x] - s['wrong']) < 0: return dict(s, state='wrong', e=e, x=x, R=sd * (C[x] - ent) / risk)
    x = min(e + hold, len(C) - 1)
    return dict(s, state='time' if e + hold < len(C) else 'open', e=e, x=x, R=sd * (C[x] - ent) / risk)
