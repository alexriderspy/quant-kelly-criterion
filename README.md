# How much should you bet? The Kelly criterion

A card game that always ends with $9.08, a coin that 100,000 players bet on, and 100 years of the real stock market.

- `kelly.py` the formula, the card game, the coin game and the market version
- `run.py` runs all three
- `get_data.py` downloads the US market from the Kenneth R. French Data Library
- `tests/` unit tests, one checks that the card game ends at 2^52 / C(52, 26) for every shuffle

## Run it

    pip install -r requirements.txt
    python get_data.py
    python run.py
    python -m pytest tests

## Results

Coin with 60% heads, 300 flips, starting with $25:

| bet each time | player in the middle | broke |
|---|---|---|
| 10% | $2,279 | 0% |
| 20% (Kelly) | $10,504 | 0.4% |
| 40% | $12 | 38% |
| 50% | $0 | 78% |

US stock market since 1956, every January the bet is calculated from the last 30 years:

| | 1 dollar became | worst fall |
|---|---|---|
| full Kelly | $22 | almost -100% |
| half Kelly | $479 | -97% |
| quarter Kelly | $205 | -76% |
| all money in stocks | $1,364 | -55% |

The formula is right when you know the chances. In the stock market you only have a guess. This is a learning project and not investment advice.
