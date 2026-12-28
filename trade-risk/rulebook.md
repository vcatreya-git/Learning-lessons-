TRADE RISK RULEBOOK (education only, not financial advice)

WORDS
entry = the price you buy at. stop = the price that proves the idea wrong. target = where you take profit.
R = entry - stop, per share. ATR = the average of the last 14 days' true ranges. True range = the day's high minus low, stretched to reach yesterday's close.
R is counted per share here. For the whole trade, multiply by the number of shares.
Written for purchases that hope for a rise.

BEFORE YOU BUY
1. Write the stop first: at the price that proves your reason wrong, for example support.
2. Room: entry - stop must be at least 1 x ATR. Two or three is common. If the chart's stop is closer, use the lower stop or skip.
3. Shares = (account x 1%) / (entry - stop), rounded down.
4. Cap: shares x entry at most 25% of the account. Take the smaller answer.
5. Must win = (1 + costs in R) / (1 + (target - entry) / R). If you have a record, it must be higher than that. No record, or fewer than 30 finished trades: paper money only.
6. Open risk: add up (entry - stop) x shares for every open trade, this one included. At most 3% of the account.
7. At most 2 open trades in one industry.
8. No new trade this month once you have lost 5% of the account.
9. Hold no shares in a company from the day before its quarterly results until the day after has ended. The script can't check this date. You or the AI must.
If any rule fails: zero shares.

WHILE YOU HOLD
Choose one way to run the stop and keep it: a stop order, or a closing rule.
The stop may move up, never down. Time stop: 40 trading days, or 8 weeks on a weekly chart.

AFTERWARDS (one journal line per trade)
date, share, entry, stop, target, shares, planned loss, actual loss or gain, the same in R, reason, lesson.

FOR THE AI AROUND THE SCRIPT
May: read news, look up results dates, explain a refusal, keep the journal, point out repeated mistakes.
May not: change any limit, lower a stop, overrule a refusal, or order more shares than the script allowed.
A person places the orders and holds the off switch. Paper money only until at least 30 finished trades show three things: actual losses close to planned ones, a hit rate above must-win, and an average result above zero after costs.

WHICH NUMBERS ARE HABITS
1%, 25%, 3%, two per industry, 5% a month, 14 days, 1 ATR, 40 days, 8 weeks, the day before and after results, and 30 trades are choices, not proven laws.

WORKED EXAMPLES (pretend $10,000)
Easy: entry 50, stop 46, target 58. R 4. 100 / 4 = 25 shares, cost 1,250. 2 to 1, must win 33% before costs.
Nvidia, Dec 1, 2026: entry 156.67, stop 145.39, target 161.55, ATR 14.27. Sum says 8 shares, but the stop is 0.8 ATR away and it must win 70% before costs, against a record of 61%. Zero shares. Taken anyway, it lost 1.47R.
Nvidia, from Dec 24, 2026: entry 141.83, stop 118.25 on a weekly close, target 165.19 on a weekly close, ATR 7.04. 4 shares, cost 567, planned loss 94. Must win 50% before costs, 59% with a 1.5% currency fee each way. Record: 29 trades, so paper only. Time stop Feb 19, 2027.
