# Stock screening rulebook (paper trading)

Education only, not financial advice. The same rules as Python code are in screener.py.

## Every weekend: the screen
Start list: the companies in the S&P 500. Use daily prices adjusted for splits. (In a split, a company swaps each share for several cheaper ones. Unadjusted prices then show a fall that never happened.)
Keep a stock only if every answer is yes:
1. Easy to trade: the price is $10 or more, and price times volume averages $50 million a day or more over 20 trading days.
2. Rising: the close is above its 20, 50 and 200-day simple moving averages, the 50-day is above the 200-day, and the 200-day is higher than 21 trading days ago.
3. Strong: its gain over the last 126 trading days (six months) is in the top quarter of the start list.
4. Volume agrees: over the last 50 trading days, total volume on rising days is above total volume on falling days.
5. Not stretched: the 14-day RSI is 70 or less, and the close is not above the upper Bollinger Band (20-day average plus two standard deviations).

Then make the short list: strongest six-month gain first, no more than 2 from one sector, 10 at most.

## By hand, for each name
- Next results date. If it falls within ten trading days, leave the stock alone until it has passed. Check again on the day of the trigger.
- Did one single day make most of the gain? Why has it been rising?
- Is the S&P 500 above its own 200-day average? If not, trade smaller or wait.

## Every evening: the watch list
Follow each name for 20 trading days. Drop it if it closes below its 200-day average.
Wait for a dip and a bullish candle pattern. The candlestick lesson has those rules, as patterns.py and its own rulebook.
Write three prices before any trade: trigger, target, wrong-if level. Compare all three with closing prices. No close above the trigger within five trading days, no trade.

## Judge it honestly
Keep a journal of every paper trade. After 42 trading days, compare each short list with the average stock on the start list. The average stock is not the index: every company counts the same. screener.py prints both numbers when you give it the old date and newer prices.
Take a first look after 30 trades: it is a sign, not proof. Change one rule at a time, write down why, and start counting again.
For the record: over 108 months (October 2017 to September 2026, 241 companies, no volume rule, no costs) the short list gained 2.3 percent in two months and the average stock 2.7 percent.

## If you give this to an AI assistant
Use it to write and check code, explain each name and sum up news. Don't let it change a rule, pick a stock that failed a rule, or place an order.
