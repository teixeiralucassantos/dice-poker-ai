# dice-poker-ai

A 5-dice poker AI - built entirely from scratch - decides which
dice to keep and which to reroll by exhaustively enumerating every
possible outcome of every possible reroll choice and picking
whichever choice has the highest true expected hand score, not a
heuristic approximation of it.

## Decisions worth knowing

- **Every reroll subset's expected value is computed exactly, not
  estimated**: with 5 dice there are only `2^5 = 32` keep/reroll
  subsets, and rerolling `k` dice has exactly `6^k` equally likely
  outcomes (at most 7776) - small enough to enumerate completely.
  The resulting average *is* the mathematical expected value, with
  no Monte Carlo randomness in the decision itself.
- **Hands rank by category first, then by value within it**: five
  of a kind beats a straight no matter what numbers either shows, so
  `score_hand` returns `(category_rank, tiebreak_value)` where
  category always outweighs the tiebreak.
- **The AI can keep dice that look "bad" on their own** - caught
  directly during testing: for the hand `(1, 2, 3, 4, 4)`, intuition
  says keep the near-straight `1,2,3,4` and reroll the duplicate.
  Exhaustive search instead found keeping the pair of 4s has a far
  higher expected value (276.37 vs 203.11) - completing a straight
  needs one exact value, while building on a pair has many more
  ways to land a strong hand. This was verified independently with
  a separate brute-force script before trusting it, since it
  contradicted the obvious-looking play.

## Usage

```python
from dice_poker_ai import best_reroll, score_hand

keep_indices, expected_value = best_reroll((1, 2, 3, 4, 4))
```

## Tests

`pytest` (4 tests, including an exhaustive cross-check against
every one of the 32 possible keep subsets) plus an end-to-end demo
showing the pair-over-near-straight result directly.

- `test_the_chosen_ev_is_the_true_maximum_over_every_possible_keep_subset`
  is the strongest available correctness check - it independently
  recomputes the expected value of all 32 possible subsets and
  confirms the chosen one genuinely equals the true maximum.

## Known limitations

- Only models a single reroll decision, not a full multi-round dice
  poker game (like Yacht, which allows up to 2 rerolls and has its
  own specific scoring categories).
- Hand scoring here uses a simplified poker-style category/tiebreak
  system, not any one specific commercial dice game's exact rules.
