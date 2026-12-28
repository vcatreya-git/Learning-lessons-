# Stock screening rulebook (paper trading)

Education only, not financial advice. For trades of about a week to a month, for rises and for falls. The same rules as Python code are in screener.py.

## Every weekend: two screens
Start list: the companies in the S&P 500. Use daily prices adjusted for splits. (In a split, a company swaps each share for several cheaper ones. Unadjusted prices then show a fall that never happened.)

The strong list holds stocks that may rise. Keep a stock only if every answer is yes:
1. Easy to trade: the price is $10 or more, and price times volume averages $50 million a day or more over 20 trading days.
2. Rising: the close is above its 20, 50 and 200-day simple moving averages, the 50-day is above the 200-day, and the 200-day is higher than 21 trading days ago.
3. Stronger than most: its gain over the last 126 trading days (six months) is in the top quarter of the start list.
4. Volume agrees: over the last 50 trading days, total volume on rising days is above total volume on falling days.
5. Not stretched: the 14-day RSI is 70 or less, and the close is not above the upper Bollinger Band (20-day average plus two standard deviations).

The weak list holds stocks that may fall. The same rules, turned around:
1. Easy to trade: the same.
2. Falling: the close is below its 20, 50 and 200-day averages, the 50-day is below the 200-day, and the 200-day is lower than 21 trading days ago.
3. Weaker than most: its six-month gain is in the bottom quarter of the start list.
4. Volume agrees: total volume on falling days is above total volume on rising days.
5. Not stretched: the RSI is 30 or more, and the close is not below the lower Bollinger Band.

Then make the short lists: most extreme six-month gain first, no more than 2 from one sector, 10 at most on each list. A stock that is neither rising nor falling goes on no list.

## By hand, for each name
- Next results date. If it falls before the day you plan to be out, leave the stock alone, or plan to be out the evening before. Check again on the day of the trigger.
- Did one single day make most of the move? Why has it been rising or falling?
- Is the S&P 500 above its own 200-day average? If it is, be careful with bets on a fall. If it isn't, be careful with both, because prices swing hard then and weak stocks can suddenly jump. Careful means a smaller trade, or none.
- If you plan to use an option: does this stock have options with a narrow spread and many open contracts? If you plan to use a leveraged ETF: what does it follow, and do you plan in days, not weeks?

## Every evening: the watch list
Follow each name for 10 trading days after it last passed the screen. Drop a strong name if it closes below its 200-day average, and a weak name if it closes above it.
Strong name: wait for a dip and a bullish candle pattern. Weak name: wait for a bounce and a bearish one. The candlestick lesson has those rules, as patterns.py and its own rulebook.
Write three prices before any trade: trigger, target, wrong-if level. For a fall, the target lies below the trigger and the wrong-if level above it. Compare all three with closing prices. No close past the trigger within five trading days, no trade.
Out after 21 trading days at the latest, whatever the price. For a one-week plan, make it five.

## Judge it honestly
Keep a journal of every paper trade, rises and falls apart. A bet on a fall did its job only if the price fell. After 21 trading days, compare each short list with the average stock on the start list. The average stock is not the index: every company counts the same. screener.py prints both numbers when you give it the old date and newer prices.
Take a first look after 30 trades: it is a sign, not proof. Change one rule at a time, write down why, and start counting again.
For the record, over the 21 trading days after each month-end list (late 2017 to October 2026, 241 companies, without the easy-to-trade and volume rules, no costs): 109 strong lists gained 1.1 percent on average and the average stock 1.4. 106 weak lists gained 1.7 percent, so they rose, and the average stock gained 1.3. They really fell in 47 of the 106 months. The rules showed no edge in either direction.

## If you give this to an AI assistant
Use it to write and check code, explain each name and sum up news. Don't let it change a rule, pick a stock that failed a rule, or place an order.
