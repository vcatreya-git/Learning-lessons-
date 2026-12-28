TRADE RISK RULEBOOK (education only, not financial advice)

WORDS
For a purchase: entry = the price you buy at. stop = the price that proves the idea wrong. target = where you take profit.
R = entry - stop, per share. ATR = the average of the last 14 days' true ranges. True range = the day's high minus low, stretched to reach yesterday's close.
R is counted per share here. For the whole trade, multiply by the number of shares.
The rules are written for a purchase. For a fall, see FOR A FALL below.

BEFORE YOU BUY
1. Write the stop first: at the price that proves your reason wrong, for example support.
2. Room: R must be at least 1 x ATR. Two or three is common. If the chart's stop is closer, use a stop further away or skip.
3. Shares = (account x 1%) / R, rounded down.
4. Cap: shares x entry at most 25% of the account. Take the smaller answer.
5. Must win = (1 + costs in R) / (1 + (target - entry) / R). If you have a record, it must be higher than that. No record, or fewer than 30 finished trades: paper money only.
6. Open risk: add up R x shares for every open trade, this one included. At most 3% of the account.
7. At most 2 open trades in one industry.
8. No new trade this month once you have lost 5% of the account.
9. Hold no shares in a company from the day before its quarterly results until the day after has ended. The script can't check this date. You or the AI must.
If any rule fails: zero shares.

WHILE YOU HOLD
Choose one way to run the stop and keep it: a stop order, or a closing rule.
The stop may move up, never down. Time stop: write the last day down in advance. 20 trading days for a trade of about a month, 5 for a one-week trade, 8 weeks on a weekly chart.

FOR A FALL (selling short: sell borrowed shares first, buy them back later)
entry = the price you sell at. The stop goes above it, the target below it. R = stop - entry. Must win = (1 + costs in R) / (1 + (entry - target) / R).
Use this R in rules 2, 3 and 6. All limits stay the same. The stop may move down, never up. Add the fee for borrowing the shares to the costs.
A price can rise without limit, so 1R is never the most you can lose.

FOR AN OPTION YOU BUY
Contracts = (account x 2%) / (100 x the quoted price), rounded down. Sell when the share reaches your stop or when half of the price is gone, whichever comes first (for a put, that stop is above the share’s price), so the planned loss is at most 1% of the account. The worst case is 2%.
Counts as 1% of open risk. If one contract costs too much, don't pick a cheaper one that needs a bigger move. Skip.

FOR A LEVERAGED FUND
Put the stop on the plain fund first. Its distance in percent x the multiple = the distance on the leveraged fund. Then the usual sum. Sell when the plain fund reaches its stop.
For a fund that rises when the index falls: the stop on the plain fund goes above its price.
Short trades only. The multiple holds for one day, not for weeks.

AFTERWARDS (one journal line per trade)
date, share, entry, stop, target, shares, planned loss, actual loss or gain, the same in R, reason, lesson.

FOR THE AI AROUND THE SCRIPT
May: read news, look up results dates, explain a refusal, keep the journal, point out repeated mistakes.
May not: change any limit, move a stop further away, overrule a refusal, or order more shares than the script allowed.
A person places the orders and holds the off switch. Paper money only until at least 30 finished trades show three things: actual losses close to planned ones, a hit rate above must-win, and an average result above zero after costs.

WHICH NUMBERS ARE HABITS
1%, 25%, 3%, two per industry, 5% a month, 2% for an option, selling at half, 14 days, 1 ATR, 5 and 20 days, 8 weeks, the day before and after results, and 30 trades are choices, not proven laws.

WORKED EXAMPLES (pretend $10,000)
Easy: entry 50, stop 46, target 58. R 4. 100 / 4 = 25 shares, cost 1,250. 2 to 1, must win 33% before costs.
Nvidia, Dec 1, 2026: entry 156.67, stop 145.39, target 161.55, ATR 14.27. Sum says 8 shares, but the stop is 0.8 ATR away and it must win 70% before costs, against a record of 58%. Zero shares. Taken anyway, it lost 1.47R.
Nvidia, from Dec 24, 2026: entry 141.83, stop 118.25 on a weekly close, target 165.19 on a weekly close, ATR 7.04. 4 shares, cost 567, planned loss 94. Must win 50% before costs, 59% with a 1.5% currency fee each way. Record: 29 trades, so paper only. Time stop Feb 19, 2027.
A fall, Nvidia, Nov 5, 2026: sold short at 181.60, stop 197.97, target 148.86, ATR 7.46. R 16.37. 6 shares, planned loss 98. Must win 33% before costs. No record, so paper only.
A fall that jumped, Nvidia, Nov 20, 2026: sold short at 125.53, stop 143.73. 5 shares, planned loss 91. Opened at 167.04 on Nov 23: lost 208, or 2.28R.
Leveraged fund, Dec 24, 2026: QQQ 680.84, stop two ATRs lower at 651.48, which is 4.31%. 4.31% x 3 = 12.93%, and 12.93% of TQQQ’s 54.49 is R 7.05. 14 shares, cost 763, planned loss 99.
