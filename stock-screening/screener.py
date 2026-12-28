"""The stock screen from the lesson, as code. Education only, not financial advice.

Needs Python with pandas. Input 1: a CSV (or parquet) table of daily prices with the columns
    date, ticker, close, volume          (add high, low and open to use patterns.py later)
prices adjusted for splits, at least 230 trading days per stock.
Input 2: a CSV with the columns Symbol and GICS Sector (or ticker and sector) for the stocks on your start list.

    python3 screener.py prices.csv sectors.csv              the newest day in the table
    python3 screener.py prices.csv sectors.csv 2026-09-30   any earlier day

That gives the strong list, stocks that may rise. Add the word weak at the end for the weak list, stocks that may fall:
    python3 screener.py prices.csv sectors.csv weak
    python3 screener.py prices.csv sectors.csv 2026-09-30 weak

It prints how many stocks are left after each rule, then the short list. For an earlier day it also prints how the
short list and the average stock did afterwards, over 21 trading days or as many as the table has.
A weak list did its job if it fell, not if it rose. Look up results dates yourself.
"""
import sys
import pandas as pd

RULES = dict(min_price=10, min_dollar_volume=50e6, quarter=0.25, max_rsi=70, min_rsi=30, per_sector=2, list_size=10)


def rsi(close, n=14):
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    down = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return 100 - 100 / (1 + up / down)


def checks(C, V, side='strong', r=RULES):
    """C and V are tables of closes and volumes: one row per day, one column per stock. Returns the gain and (name, yes/no table) pairs."""
    a20, a50, a200 = (C.rolling(n).mean() for n in (20, 50, 200))
    gain = C / C.shift(126) - 1                                   # six months is about 126 trading days
    move = C.diff()
    up_volume = V.where(move > 0, 0).rolling(50).sum()
    down_volume = V.where(move < 0, 0).rolling(50).sum()
    width = 2 * C.rolling(20).std(ddof=0)                         # two standard deviations: the Bollinger Bands
    rank, R = gain.rank(axis=1, pct=True), rsi(C)
    easy = (C >= r['min_price']) & ((C * V).rolling(20).mean() >= r['min_dollar_volume'])
    if side == 'weak':
        return gain, [
            ('easy to trade', easy),
            ('falling', (C < a20) & (C < a50) & (C < a200) & (a50 < a200) & (a200 < a200.shift(21))),
            ('weaker than most', rank <= r['quarter']),
            ('volume agrees', up_volume / down_volume < 1),
            ('not stretched', (R >= r['min_rsi']) & (C >= a20 - width)),
        ]
    return gain, [
        ('easy to trade', easy),
        ('rising', (C > a20) & (C > a50) & (C > a200) & (a50 > a200) & (a200 > a200.shift(21))),
        ('stronger than most', rank > 1 - r['quarter']),
        ('volume agrees', up_volume / down_volume > 1),
        ('not stretched', (R <= r['max_rsi']) & (C <= a20 + width)),
    ]


def screen(C, V, sector, day=None, side='strong', r=RULES):
    day = pd.Timestamp(day) if day else C.index[-1]
    gain, steps = checks(C, V, side, r)
    ok = C.loc[day].notna()
    counts = [('start list', int(ok.sum()))]
    for name, table in steps:
        ok &= table.loc[day]
        counts.append((name, int(ok.sum())))
    short, used = [], {}
    for t in gain.loc[day][ok].sort_values(ascending=side == 'weak').index:   # most extreme first
        s = sector.get(t, 'unknown')
        if used.get(s, 0) < r['per_sector'] and len(short) < r['list_size']:
            short.append(t)
            used[s] = used.get(s, 0) + 1
    counts.append(('short list', len(short)))
    table = pd.DataFrame({'sector': [sector.get(t, '') for t in short], 'close': C.loc[day, short].round(2).values,
                          'six months %': (100 * gain.loc[day, short]).round(0).values, 'RSI': rsi(C).loc[day, short].round(0).values}, index=short)
    return counts, table


def load(prices, sectors):
    p = pd.read_parquet(prices) if prices.endswith('.parquet') else pd.read_csv(prices)
    p['date'] = pd.to_datetime(p['date'])
    s = pd.read_csv(sectors).rename(columns={'Symbol': 'ticker', 'GICS Sector': 'sector'})
    s['ticker'] = s.ticker.str.replace('.', '-')                   # BRK.B is written BRK-B in Yahoo prices
    have = set(p.ticker)
    names = [t for t in s.ticker if t in have]
    C = p.pivot(index='date', columns='ticker', values='close')[names]
    V = p.pivot(index='date', columns='ticker', values='volume')[names]
    return C, V, s.set_index('ticker').sector.to_dict()


def afterwards(C, short, day, days=21):
    """Average gain in percent of the short list, and of every stock on the start list counted the same."""
    i = C.index.get_loc(day)
    j = min(i + days, len(C) - 1)
    gain = 100 * (C.iloc[j] / C.iloc[i] - 1)
    return j - i, C.index[j].date(), gain[short].mean(), gain.mean()


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a not in ('strong', 'weak')]
    side = 'weak' if 'weak' in sys.argv else 'strong'
    if len(args) < 2:
        sys.exit(__doc__)
    C, V, sector = load(*args[:2])
    day = args[2] if len(args) > 2 else None
    counts, table = screen(C, V, sector, day, side)
    for name, n in counts:
        print(f'{n:>6}  {name}')
    print(f'\nThe {side} list')
    print(table.to_string() if len(table) else 'no stock passed')
    if day and len(table):
        n, end, mine, average = afterwards(C, list(table.index), pd.Timestamp(day))
        if n:
            print(f'\n{n} trading days later, on {end}: {side} list {mine:+.1f}%, average stock {average:+.1f}%')
