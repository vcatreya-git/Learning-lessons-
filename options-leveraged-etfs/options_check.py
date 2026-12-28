"""Rules for buying options and leveraged ETFs, in code. Education only, not financial advice. Practice with pretend money.

It answers one question: may I take this trade, and with how many contracts or shares?
It only does sums. It doesn't look up prices, predict anything or place orders.
The limits below are choices, not laws. Only a person should edit them, never the AI that uses this file.

Try it:  python3 options_check.py
"""
import math

LIMITS = dict(
    option_cost=0.02,        # all contracts of one option trade cost at most 2% of the account
    sell_at=0.50,            # sell when the option has lost half its price, so the planned loss is 1% of the account
    max_spread=0.05,         # the gap between bid and ask: at most 5% of the middle price
    min_open_interest=100,   # contracts that exist; fewer means it may be hard to sell
    min_days_left=21,        # calendar days still left on the option when you plan to sell it
    delta_range=(0.45, 0.75),  # strike near today's share price, or a little built-in value
    max_option_trades=3,     # option trades open at the same time
    fund_risk=0.01,          # leveraged fund: planned loss of at most 1% of the account
    fund_cost=0.25,          # leveraged fund: at most 25% of the account in one position
    fund_days=5,             # leveraged fund: hold for at most 5 trading days
    month_loss_stop=0.05,    # after losing 5% of the account in a month, no new trades until next month
)


def _cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def _d1(share, strike, days, vol, rate):
    t = days / 365
    return (math.log(share / strike) + (rate + vol * vol / 2) * t) / (vol * math.sqrt(t))


def option_value(kind, share, strike, days, vol, rate=0.037):
    """Calculated value per share with the Black-Scholes formula (no dividends). Real prices differ."""
    if days <= 0:
        return max(0.0, share - strike if kind == "call" else strike - share)
    d1 = _d1(share, strike, days, vol, rate)
    d2 = d1 - vol * math.sqrt(days / 365)
    pay = strike * math.exp(-rate * days / 365)
    return share * _cdf(d1) - pay * _cdf(d2) if kind == "call" else pay * _cdf(-d2) - share * _cdf(-d1)


def implied_vol(kind, share, strike, days, price, rate=0.037):
    """The volatility, per year, that makes the formula match the market price."""
    lo, hi = 0.01, 5.0
    if not option_value(kind, share, strike, days, lo, rate) < price < option_value(kind, share, strike, days, hi, rate):
        raise ValueError("this price does not fit the share, the strike and the days: check the numbers")
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if option_value(kind, share, strike, days, mid, rate) > price else (mid, hi)
    return (lo + hi) / 2


def ordinary_move(vol, trading_days):
    """An ordinary move of the share over some trading days, as a part of its price."""
    return vol / 16 * math.sqrt(trading_days)


def _positive(**numbers):
    for name, v in numbers.items():
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
            raise ValueError(name + " must be a number above zero")


def option_plan(account, kind, share, strike, days, bid, ask, open_interest, stop, target, hold_days,
                results_inside, open_option_trades=0, month_loss=0.0, limits=LIMITS):
    """One planned purchase of calls or puts.
    days: calendar days until the option expires. hold_days: calendar days until you plan to sell at the latest.
    stop, target: prices of the SHARE, from its chart. results_inside: True if quarterly results come out while you hold.
    """
    _positive(account=account, share=share, strike=strike, days=days, bid=bid, ask=ask, stop=stop, target=target, hold_days=hold_days)
    if kind not in ("call", "put"):
        raise ValueError("kind must be 'call' or 'put'")
    if not (stop < share < target if kind == "call" else target < share < stop):
        raise ValueError("a call needs stop < share < target, a put needs target < share < stop")
    if ask < bid:
        raise ValueError("the ask can't be below the bid: the prices are out of date")
    middle = (bid + ask) / 2
    vol = implied_vol(kind, share, strike, days, middle)
    delta = _cdf(_d1(share, strike, days, vol, 0.037)) - (0 if kind == "call" else 1)
    left = days - hold_days
    at = {name: round(option_value(kind, s, strike, max(left, 0), vol), 2) for name, s in (("target", target), ("no move", share), ("stop", stop))}
    contract = ask * 100
    n = math.floor(account * limits["option_cost"] / contract + 1e-9)
    planned = contract * (1 - limits["sell_at"])
    ratio = (at["target"] * 100 - contract) / planned

    no = []
    if month_loss >= account * limits["month_loss_stop"]:
        no.append("month's loss limit reached")
    if open_option_trades >= limits["max_option_trades"]:
        no.append("already %d option trades open" % open_option_trades)
    if (ask - bid) / middle > limits["max_spread"]:
        no.append("gap between bid and ask is %.0f%% of the price" % (100 * (ask - bid) / middle))
    if open_interest < limits["min_open_interest"]:
        no.append("only %d contracts exist" % open_interest)
    if left < limits["min_days_left"]:
        no.append("only %d days would be left when you sell" % left)
    if not limits["delta_range"][0] <= abs(delta) <= limits["delta_range"][1]:
        no.append("delta is %.2f, outside the range" % delta)
    if results_inside:
        no.append("quarterly results come out while you hold")
    if ratio <= 0:
        no.append("even at the target the option would not be worth more than you pay")
    if n < 1:
        no.append("one contract costs $%.0f, more than %.0f%% of the account" % (contract, 100 * limits["option_cost"]))
    return dict(contracts=0 if no else n, reasons=no, one_contract=round(contract, 2),
                planned_loss=0 if no else round(n * planned, 2), whole_loss=0 if no else round(n * contract, 2),
                implied_vol=round(vol, 3), delta=round(delta, 2), calculated_value=at,
                gain_in_R=round(ratio, 2), must_win=round(1 / (1 + ratio), 2) if ratio > 0 else 1.0)


def fund_plan(account, price, multiple, index_now, index_stop, index_target, hold_days, month_loss=0.0, limits=LIMITS):
    """One planned purchase of a leveraged ETF. multiple: 2, 3, -1, -2 or -3. The stop and target are prices of the
    plain fund or index it follows. hold_days: trading days. The conversion is exact for one day and close for a few."""
    _positive(account=account, price=price, index_now=index_now, index_stop=index_stop, index_target=index_target, hold_days=hold_days)
    if multiple == 0 or abs(multiple) > 5:
        raise ValueError("multiple must be something like 3 or -3")
    lose, gain = multiple * (index_stop / index_now - 1), multiple * (index_target / index_now - 1)
    if not (lose < 0 < gain):
        raise ValueError("the stop must be on the losing side and the target on the winning side")
    risk = price * min(1.0, -lose)
    by_risk = math.floor(account * limits["fund_risk"] / risk + 1e-9)
    by_cost = math.floor(account * limits["fund_cost"] / price + 1e-9)
    n = min(by_risk, by_cost)
    no = []
    if month_loss >= account * limits["month_loss_stop"]:
        no.append("month's loss limit reached")
    if hold_days > limits["fund_days"]:
        no.append("planned for %d trading days, the limit is %d" % (hold_days, limits["fund_days"]))
    if n < 1:
        no.append("even one share would risk or cost too much")
    return dict(shares=0 if no else n, reasons=no, fund_stop=round(price * (1 + max(-1, lose)), 2), fund_target=round(price * (1 + gain), 2),
                risk_per_share=round(risk, 2), planned_loss=0 if no else round(n * risk, 2), cost=0 if no else round(n * price, 2))


if __name__ == "__main__":
    print("Made-up share at $50:", option_plan(10000, "call", 50, 50, 45, 1.97, 2.00, 900, 47.5, 54, 14, False))
    print("Nvidia, Dec 4, 2026: ", option_plan(10000, "call", 138.81, 140, 27, 8.85, 9.05, 2219, 128, 155, 14, False))
    print("Nvidia, Dec 24, 2026:", option_plan(10000, "call", 141.83, 140, 85, 14.60, 14.80, 46739, 118.25, 165.19, 57, False))
    print("TQQQ, Nov 4, 2026:   ", fund_plan(10000, 62.24, 3, 691.95, 677.25, 721.35, 5))
