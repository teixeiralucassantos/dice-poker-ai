from itertools import combinations, product

from dice_poker_ai import best_reroll, score_hand
from dice_poker_ai.dice_poker import _hand_value


def _brute_force_ev(kept, num_rerolled):
    total = 0
    count = 0
    for outcome in product(range(1, 7), repeat=num_rerolled):
        total += _hand_value(kept + outcome)
        count += 1
    return total / count


class TestScoreHand:
    def test_hand_categories_rank_in_the_correct_order(self):
        hands = [
            (6, 4, 2, 1, 3),      # nothing
            (6, 6, 1, 2, 3),      # one pair
            (5, 5, 2, 2, 1),      # two pair
            (4, 4, 4, 1, 2),      # three of a kind
            (1, 2, 3, 4, 5),      # straight
            (2, 2, 2, 5, 5),      # full house
            (3, 3, 3, 3, 5),      # four of a kind
            (3, 3, 3, 3, 3),      # five of a kind
        ]
        scores = [score_hand(h) for h in hands]
        assert scores == sorted(scores)


class TestBestReroll:
    def test_keeps_four_matching_dice_and_rerolls_the_odd_one_out(self):
        dice = (3, 3, 3, 3, 5)
        keep, ev = best_reroll(dice)
        assert sorted(dice[i] for i in keep) == [3, 3, 3, 3]

    def test_a_perfect_five_of_a_kind_is_kept_entirely(self):
        dice = (6, 6, 6, 6, 6)
        keep, ev = best_reroll(dice)
        assert sorted(keep) == [0, 1, 2, 3, 4]

    def test_the_chosen_ev_is_the_true_maximum_over_every_possible_keep_subset(self):
        """The strongest available correctness check: exhaustively
        recomputes the expected value of every one of the 32
        possible keep/reroll subsets independently, and confirms
        best_reroll's chosen EV genuinely equals the maximum of
        all of them, not just a locally good choice."""
        dice = (3, 3, 3, 3, 5)
        _, ev = best_reroll(dice)

        all_evs = []
        for size in range(6):
            for indices in combinations(range(5), size):
                kept = tuple(dice[i] for i in indices)
                all_evs.append(_brute_force_ev(kept, 5 - size))

        assert abs(ev - max(all_evs)) < 1e-9
