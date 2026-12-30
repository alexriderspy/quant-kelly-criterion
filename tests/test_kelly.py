import random
import sys
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kelly import card_game, coin_game, grow, kelly


def test_formula():
    assert abs(kelly(0.6) - 0.2) < 1e-9 and kelly(0.5) == 0 and kelly(0.3) == 0 and abs(kelly(0.5, wins=2) - 0.25) < 1e-9


def test_the_card_game_always_ends_the_same():
    random.seed(1)
    for _ in range(300):
        deck = ["red"] * 26 + ["black"] * 26
        random.shuffle(deck)
        assert abs(card_game(deck)[-1] - 2 ** 52 / comb(52, 26)) < 1e-9


def test_kelly_beats_betting_more_and_betting_less():
    middle = {part: np.median(coin_game(part, players=20_000)) for part in (0.1, 0.2, 0.4)}
    assert middle[0.2] > middle[0.1] > middle[0.4]


def test_all_in_loses_everything():
    assert coin_game(1.0, players=1000).max() == 0 and coin_game(0.2, players=1000).min() > 0


def test_money_grows():
    table = pd.DataFrame({"extra": [0.10, -0.10], "cash": [0.0, 0.0]})
    assert abs(grow(table, 1.0).iloc[-1] - 0.99) < 1e-12 and abs(grow(table, 2.0).iloc[-1] - 0.96) < 1e-12
