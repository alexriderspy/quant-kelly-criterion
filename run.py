"""python run.py"""
import json
import random
from math import comb

import numpy as np
import pandas as pd

from kelly import DAYS, card_game, coin_game, grow, kelly, load, market_kelly

random.seed(4)
games = []
for _ in range(10_000):
    deck = ["red"] * 26 + ["black"] * 26
    random.shuffle(deck)
    games.append(card_game(deck))
ends = [g[-1] for g in games]
print("card game, 10,000 shuffles: from", round(min(ends), 6), "to", round(max(ends), 6), "| by hand", round(2 ** 52 / comb(52, 26), 6))
lows = [min(g) for g in games]
print("lowest point on the way:", round(min(lows), 3), "| usual", round(float(np.median(lows)), 2))

print("coin that lands on heads 60% of the time, kelly =", round(kelly(0.6), 2))
coin = {}
for part in (0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.7, 1.0):
    ends = coin_game(part)
    coin[part] = dict(middle=float(np.median(ends)), broke=float((ends < 1).mean()), less=float((ends < 25).mean()))
    print(part, {k: round(v, 4) for k, v in coin[part].items()})

table = load()
print("the Kelly bet on October 19th, 1987:", round(float(table.loc["1987-10-19", "cash"] + market_kelly(table["1957":"1986"]) * table.loc["1987-10-19", "extra"]), 3))
parts = np.round(np.arange(0, 5.01, 0.1), 1)
out = {}
for name, some in {"1926 to 2026": table, "1926 to 1949": table[:"1949"], "1950 to 1979": table["1950":"1979"], "1980 to 1999": table["1980":"1999"], "2000 to 2026": table["2000":]}.items():
    ends = [grow(some, p).iloc[-1] for p in parts]
    best = parts[int(np.argmax(ends))]
    year = lambda p: grow(some, p).iloc[-1] ** (DAYS / len(some)) - 1
    fall = lambda p: (grow(some, p) / grow(some, p).cummax() - 1).min()
    print(name, "formula", round(market_kelly(some), 2), "best", best, {p: f"{year(p):.1%} / {fall(p):.0%} / ${grow(some, p).iloc[-1]:,.2f}" for p in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0)})
    out[name] = [round(float(np.log10(max(e, 1e-6))), 3) for e in ends]
# honest: only use the past. every january, look at the last 30 years
yearly, picks = [], []
for y in range(1956, 2027):
    p = market_kelly(table[str(y - 30):str(y - 1)])
    picks.append((y, round(float(p), 2)))
    for part, k in (("full", 1.0), ("half", 0.5), ("quarter", .25)):
        yearly.append((part, 1 + table.loc[str(y), "cash"] + k * p * table.loc[str(y), "extra"]))
test = table["1956":]
paths = {part: pd.concat([d for n, d in yearly if n == part]).clip(lower=0).cumprod() for part in ("full", "half", "quarter")}
paths["all in stocks"] = grow(test, 1.0)
for n, m in paths.items():
    print(n, f"${m.iloc[-1]:,.0f}", f"{m.iloc[-1] ** (DAYS / len(m)) - 1:.1%} a year, worst fall {(m / m.cummax() - 1).min():.0%}")
print(picks[::7])
step = slice(None, None, 40)
json.dump({"card": [[round(v, 3) for v in g] for g in games[:6]], "coin": coin, "parts": parts.tolist(), "ends": out,
           "paths": {n: [[round(d.year + d.dayofyear / 366, 2), round(float(np.log10(max(v, 1e-6))), 3)] for d, v in m.iloc[step].items()] for n, m in paths.items()}}, open("out/results.json", "w"))
