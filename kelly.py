"""How much should you bet? The Kelly formula, on a card game, on a coin, and on the real stock market."""
import io
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).parent / "data"
DAYS = 252


def kelly(chance, wins=1.0):
    """How much of your money to bet. wins = what you get for every dollar."""
    return max(0.0, chance - (1 - chance) / wins)


def card_game(deck):
    """Before every card we bet on red or black."""
    red, black = deck.count("red"), deck.count("black")
    money = [1.0]
    for card in deck:
        color = "red" if red >= black else "black"
        chance = max(red, black) / (red + black)
        bet = money[-1] * kelly(chance)
        money.append(money[-1] + (bet if card == color else -bet))
        red, black = red - (card == "red"), black - (card == "black")
    return money


def coin_game(part, chance=0.6, flips=300, players=100_000):
    """Everybody bets the same part of their money, again and again."""
    random = np.random.default_rng(1)
    money = np.full(players, 25.0)
    for _ in range(flips):
        bet = money * part
        heads = random.random(players) < chance
        money = np.where(heads, money + bet, money - bet)
    return money


def load():
    """The return of the US stock market, and of cash, for every day since 1926."""
    file = next(DATA.glob("F-F_Research_Data_Factors_daily*"))
    rows = [line for line in file.read_text().splitlines() if line.strip()[:8].isdigit()]
    table = pd.read_csv(io.StringIO("\n".join([",extra,small,cheap,safe"] + rows)), index_col=0)
    table.index = pd.to_datetime(table.index.astype(str), format="%Y%m%d")
    return pd.DataFrame({"extra": table["extra"], "cash": table["safe"]}) / 100


def grow(table, part):
    """1 = all your money in stocks, 2 = borrow the same amount again."""
    day = 1 + table["cash"] + part * table["extra"]
    return day.clip(lower=0).cumprod()


def market_kelly(table):
    """For many small bets, Kelly is the average gain divided by the variance."""
    return table["extra"].mean() / table["extra"].var()
