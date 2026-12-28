CHART LEVELS RULE BOOK (education only, not financial advice)
Goes with the lesson "Reading the chart, explained". levels.py does all of this in code.

PRICES
Daily highs, lows and closes, adjusted for share splits. Highs and lows mark a level. The close judges it.

SWINGS
Swing high: a day whose high beats the highs of the 5 trading days before it and the 5 after it.
Swing low: the same with lows, upside down.
A swing is only known 5 trading days later. Never use it earlier.

ZONES
Look back 120 trading days. Sort all swing prices, highs and lows together.
Start with the lowest. Every swing within 2% above it joins the group. The next one starts a new group.
A group of 2 or more is a zone. It runs from its lowest swing price to its highest. Each swing in it is a touch.
Nearest floor: the first zone below the close. Nearest ceiling: the first zone above it.
No zone above: use the highest price of the past year, and mark it as a single turn. A single turn stops counting once a close is more than 1% beyond it.

TRENDLINES
Rising: joins two swing lows at least 10 trading days apart, the second one higher, with no close below the line so far.
Falling: joins two swing highs, the second one lower, with no close above the line so far.
Use the newest pair that fits. Broken: a close more than 1% beyond the line. It can turn out to be a false break, just like with a zone.

BREAKS
Poke: past the zone during the day, back by the close. The zone stands.
Break: a close more than 1% beyond the edge of the zone.
False break: within 10 trading days, a close is back across that edge.
Stronger signs: the next close is also beyond the edge, the first close is 4% or more beyond, or volume is at least twice its 50-day average.

PLAN
For a rise you count on the nearest floor. Wrong if: a close more than 1% below its bottom edge.
For a fall you count on the nearest ceiling. Wrong if: a close more than 1% above its top edge.
Write it down before you start. Selling short has no upper limit on the loss.
No zone below: use the lowest price of the past year, and mark it as a single turn.
A gap can jump over that price, so stay out from the day before company results until the day after.
Never move a level after you have written it down.

TIME (for trades of about a week to a month)
Usual move: take every 5-day move of the past 252 trading days, first close to last, without the plus or minus. The middle one is the usual week. The same with 20 days is the usual month.
Compare the distance to a level with it. More than three usual moves away is rarely reached in time.
Draw the map on the stock or index that an option or a leveraged ETF follows, not on the option or the fund.

SCORE (paper trading)
One line for each level: date, stock, zone, the close that breaks it, rival, result.
Rival: a random price on the same side, from half as far to one and a half times as far away as the level. levels.py picks it: add the word rival.
Bounce: the price closes 3% back on the near side before it closes 3% through, within 10 trading days of touching it. Neither: leave it out.
30 of each build the habit, but luck alone can still make one side look better by 10 percentage points or more. Proof takes thousands, so count old prices with the script too.

WHAT OUR TESTS FOUND
241 of today's S&P 500 companies, December 2016 to December 2026, unless noted. No trading costs. Companies that left the index are missing.
Floors: bounced 51.2% of 18,385 cases. Random prices: 51.5% of 26,831.
Ceilings: 44.4% of 16,406. Random prices: 44.7% of 29,376.
Floors with 4 or more touches: 50.6% of 2,405.
Round prices ($10, $50 or $100 apart): 50.4% below the price, 44.0% above it.
Rising lines: 38.8%. Random lines with the same slope: 39.9%. Falling lines: 32.6% against 33.6%.
Return to a broken ceiling: 49.1%. Random price nearby: 49.3%.
Breakouts: 8,931, and 51% closed back below the edge within 10 trading days. After a second close: 46%. First close 4% or more beyond: 29%.
Breakdowns: 7,545, and 60% closed back above the edge. After a second close: 55%. First close 4% or more beyond: 39%.
Breakouts by volume (503 companies, two years): below usual 59%, at least double 47%.
Next 20 trading days after a breakout, against the average stock: no difference, give or take 0.3 percentage points.
Falls: 20 trading days after a breakdown the stock was lower in 45.5% of 7,477 cases. After any day: 44.7%.
Levels within one usual month's move: reached within 20 trading days 79% of the time above the price and 72% below it. More than three usual moves away: 6% and 4%.
The same for a week: 73% and 71% within one usual week's move, 3% on both sides beyond three.
Bullish candlestick patterns at a level: 66.9% reached the target first. Elsewhere: 66.8%. The average trade earned less than a tenth of the amount at risk (the distance from the buying price to the wrong-if level) in both groups.
Bearish patterns: 59.0% in both cases.
Shuffled price charts had 3.73 zones in half a year. Real ones had 3.75.
The margins of error are about 1 to 3 percentage points, so none of the level-against-random gaps counts as a difference.
