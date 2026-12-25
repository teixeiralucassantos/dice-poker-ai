"""Dice poker AI via exhaustive expected-value reroll analysis, built from scratch."""

from .dice_poker import best_reroll, score_hand

__version__ = "0.1.0"

__all__ = ["score_hand", "best_reroll"]
