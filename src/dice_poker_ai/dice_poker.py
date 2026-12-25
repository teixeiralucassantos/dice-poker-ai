"""A 5-dice poker AI - built from scratch - decides which dice to
keep and which to reroll by exhaustively enumerating every possible
outcome of every possible reroll choice and picking whichever
choice has the highest true expected hand score, not a heuristic
approximation of it.

## Why every reroll subset's expected value is computed exactly,
not estimated

With 5 dice there are only `2^5 = 32` possible keep/reroll subsets,
and rerolling `k` dice has exactly `6^k` equally likely outcomes
(at most `6^5 = 7776`) - small enough to enumerate completely rather
than approximate. `_expected_value_for_keeping` does exactly that:
for a given set of kept dice, it tries every possible combination of
values the rerolled dice could land on, scores the resulting hand
each time, and averages all of those scores together. That average
*is* the mathematical expected value, not a sampled estimate of it -
there's no Monte Carlo randomness involved in the decision itself.

## Why hand scoring ranks by category first, then by value within
that category

Five of a kind beats a straight no matter what numbers either hand
shows, so `score_hand` returns a `(category_rank, tiebreak_value)`
pair where comparing two hands always compares `category_rank`
first - only hands in the *same* category ever get compared by
their actual die values, which is exactly how real poker-style hand
rankings resolve ties.

## Why the AI reroll choice can keep dice that look "bad" on their
own

Keeping a single low die by itself usually isn't valuable - but if
every other reroll subset's expected value is lower (for example,
because breaking up an existing pair to chase a straight is overall
worse on average, even though a straight scores higher than a
pair), the exhaustive search will correctly keep the dice the
intuitive heuristic would have rerolled away. This is the entire
point of computing real expected values instead of following
simple rules of thumb.
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations, product

__all__ = ["score_hand", "best_reroll"]

_NOTHING, _ONE_PAIR, _TWO_PAIR, _THREE_KIND, _STRAIGHT, _FULL_HOUSE, _FOUR_KIND, _FIVE_KIND = range(8)


def score_hand(dice):
    """Returns `(category_rank, tiebreak_value)` for a 5-dice
    hand, where higher is always better and category always
    outweighs tiebreak value."""
    counts = Counter(dice)
    count_values = sorted(counts.values(), reverse=True)
    sorted_dice = tuple(sorted(dice, reverse=True))

    if count_values == [5]:
        return (_FIVE_KIND, sorted_dice)
    if count_values == [4, 1]:
        return (_FOUR_KIND, sorted_dice)
    if count_values == [3, 2]:
        return (_FULL_HOUSE, sorted_dice)
    if sorted(dice) in ([1, 2, 3, 4, 5], [2, 3, 4, 5, 6]):
        return (_STRAIGHT, sorted_dice)
    if count_values == [3, 1, 1]:
        return (_THREE_KIND, sorted_dice)
    if count_values == [2, 2, 1]:
        return (_TWO_PAIR, sorted_dice)
    if count_values == [2, 1, 1, 1]:
        return (_ONE_PAIR, sorted_dice)
    return (_NOTHING, sorted_dice)


def _hand_value(hand):
    category, tiebreak = score_hand(hand)
    return category * 100 + sum(tiebreak)


def _expected_value_for_keeping(kept_dice, num_rerolled):
    if num_rerolled == 0:
        return _hand_value(kept_dice)

    total = 0
    outcomes = 0
    for rerolled in product(range(1, 7), repeat=num_rerolled):
        hand = kept_dice + rerolled
        total += _hand_value(hand)
        outcomes += 1

    return total / outcomes


def best_reroll(dice):
    """Returns `(keep_indices, expected_value)` for the subset of
    dice indices to keep that maximizes the true expected hand
    score after rerolling the rest, found by exhaustive search over
    every possible keep subset and every possible reroll outcome."""
    n = len(dice)
    best_keep = None
    best_ev = float("-inf")

    for keep_size in range(n + 1):
        for keep_indices in combinations(range(n), keep_size):
            kept_dice = tuple(dice[i] for i in keep_indices)
            num_rerolled = n - keep_size
            ev = _expected_value_for_keeping(kept_dice, num_rerolled)
            if ev > best_ev:
                best_ev = ev
                best_keep = keep_indices

    return best_keep, best_ev
