"""Trade risk rules in code. Education only, not financial advice. Practice with pretend money.

It answers one question: may I take this trade, and with how many shares?
The limits below are choices, not laws. Only a person should edit them, never the AI that uses this file.

Try it:  python3 risk.py
"""
import math

LIMITS = dict(
    risk_per_trade=0.01,    # lose at most 1% of the account on one trade
    max_cost=0.25,          # one share may take up at most 25% of the account
    max_open_risk=0.03,     # if every stop were hit on one day: at most 3% of the account
    max_same_industry=2,    # at most 2 open trades in one industry
    month_loss_stop=0.05,   # after losing 5% of the account in a month, no new trades until next month
    min_atr_room=1.0,       # the stop must sit at least one average day's move (1 ATR) from the entry
    min_record=30,          # fewer finished trades than this: the record proves nothing, so paper money only
)


def atr(highs, lows, closes, n=14):
    """Average true range: the usual size of one day's move, jumps between days included. Newest price last."""
    tr = [max(h, pc) - min(l, pc) for h, l, pc in zip(highs[1:], lows[1:], closes[:-1])]
    if len(tr) < n:
        raise ValueError("need at least %d days of prices" % (n + 1))
    return sum(tr[-n:]) / n


def plan(account, entry, stop, target, atr_now, industry, hit_rate=None, record=0,
         open_trades=(), month_loss=0.0, cost_r=0.0, limits=LIMITS, side="rise"):
    """One planned trade in a share.
    side: "rise" for a purchase (stop below the entry), "fall" for selling short (stop above the entry).
    hit_rate and record: how often trades like this reached the target, and how many were counted.
    open_trades: a list of dict(entry, stop, shares, industry) for what you hold now. Add side="fall" to a short position.
    month_loss: money lost so far this month. cost_r: trading costs as a part of R, for example 0.1.
    Returns a dict: shares (0 means no trade), the sums, and the reasons.
    """
    for name, v in (("account", account), ("entry", entry), ("stop", stop), ("target", target), ("atr_now", atr_now)):
        if not (isinstance(v, (int, float)) and math.isfinite(v) and v > 0):
            raise ValueError(name + " must be a number above zero")
    if side == "rise":
        if not stop < entry < target:
            raise ValueError("a purchase needs stop < entry < target")
    elif side == "fall":
        if not target < entry < stop:
            raise ValueError("a trade on a fall needs target < entry < stop")
    else:
        raise ValueError('side must be "rise" or "fall"')
    r = abs(entry - stop)                               # risk per share, also called R
    ratio = abs(target - entry) / r                        # possible gain, counted in R
    need = min(1.0, (1 + cost_r) / (1 + ratio))         # break-even hit rate, costs included
    by_risk = math.floor(account * limits["risk_per_trade"] / r + 1e-9)
    by_cost = math.floor(account * limits["max_cost"] / entry + 1e-9)
    shares = min(by_risk, by_cost)
    open_risk = sum(max(0.0, (t["stop"] - t["entry"]) if t.get("side") == "fall" else (t["entry"] - t["stop"])) * t["shares"]
                    for t in open_trades)

    no = []
    if month_loss >= account * limits["month_loss_stop"]:
        no.append("month's loss limit reached")
    if r < limits["min_atr_room"] * atr_now:
        no.append("stop is closer than one average day's move (%.1f ATR)" % (r / atr_now))
    if hit_rate is not None and hit_rate <= need:
        no.append("must win %.0f%% of the time, record is %.0f%%" % (100 * need, 100 * hit_rate))
    if sum(t["industry"] == industry for t in open_trades) >= limits["max_same_industry"]:
        no.append("already %d open trades in %s" % (limits["max_same_industry"], industry))
    if shares < 1:
        no.append("even one share would risk or cost too much")
    if open_risk + shares * r > account * limits["max_open_risk"] + 1e-9:
        no.append("open risk would pass the limit")
    return dict(shares=0 if no else shares, reasons=no,
                money="none" if no else ("a person decides" if hit_rate is not None and record >= limits["min_record"] else "paper only"),
                sized_at=shares, risk_per_share=round(r, 2), planned_loss=round(shares * r, 2), cost=round(shares * entry, 2),
                ratio=round(ratio, 2), must_win=round(need, 3))


def new_stop(old, wanted, side="rise"):
    """For a purchase a stop may move up, never down. For a trade on a fall it may move down, never up."""
    return max(old, wanted) if side == "rise" else min(old, wanted)


def result(entry, stop, exit_price, shares, side="rise"):
    """For the journal: money won or lost, and the same thing counted in R."""
    gain = exit_price - entry if side == "rise" else entry - exit_price
    return dict(money=round(gain * shares, 2), R=round(gain / abs(entry - stop), 2))


if __name__ == "__main__":
    print("Easy example: ", plan(10000, 50, 46, 58, 2, "example"))
    print("Nvidia, Dec 1:", plan(10000, 156.67, 145.39, 161.55, 14.27, "chips", hit_rate=0.58, record=698))
    print("  if taken:   ", result(156.67, 145.39, 140.05, 8))
    print("Nvidia, Dec 24:", plan(10000, 141.83, 118.25, 165.19, 7.04, "chips", hit_rate=0.66, record=29))
    print("A fall, Nvidia, Nov 5: ", plan(10000, 181.60, 197.97, 148.86, 7.46, "chips", side="fall"))
    print("  at the target:", result(181.60, 197.97, 148.86, 6, side="fall"))
    print("  a jump instead, Nov 20 to 23:", result(125.53, 143.73, 167.04, 5, side="fall"))
