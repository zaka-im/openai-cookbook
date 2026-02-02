from typing import List, Optional, Tuple
from .models import Card, Rank, Suit

class CombinationType:
    SINGLE = "single"
    PAIR = "pair"
    CONSECUTIVE_PAIRS = "consecutive_pairs"
    TRIPLE = "triple"
    FULL_HOUSE = "full_house"
    STRAIGHT = "straight"
    BOMB_FOUR = "bomb_four"
    BOMB_STRAIGHT_FLUSH = "bomb_straight_flush"
    DOG = "dog"

class Combination:
    def __init__(self, type: str, cards: List[Card], value: float):
        self.type = type
        self.cards = cards
        self.value = value

    def __repr__(self):
        return f"Combination({self.type}, value={self.value}, cards={self.cards})"

def get_effective_rank(card: Card, context_rank: Optional[float] = None) -> float:
    if card.rank == Rank.PHOENIX:
        if context_rank is not None:
            return context_rank
        return 1.5 # Default if first single card? Actually Phoenix as single is prev + 0.5
    return float(card.rank.value)

def validate_combination(cards: List[Card], last_combination: Optional[Combination] = None) -> Optional[Combination]:
    if not cards:
        return None

    n = len(cards)

    # Dog is special
    if n == 1 and cards[0].rank == Rank.DOG:
        return Combination(CombinationType.DOG, cards, 0)

    # Sort cards by rank, Phoenix usually at the end or needs special handling
    sorted_cards = sorted(cards, key=lambda c: c.rank.value)
    ranks = [c.rank for c in sorted_cards]

    # Single
    if n == 1:
        card = cards[0]
        if card.rank == Rank.PHOENIX:
            if last_combination and last_combination.type == CombinationType.SINGLE:
                val = last_combination.value + 0.5
                if val > 14.5: val = 14.5 # Max 14.5 (above Ace)
                return Combination(CombinationType.SINGLE, cards, val)
            return Combination(CombinationType.SINGLE, cards, 1.5)
        return Combination(CombinationType.SINGLE, cards, float(card.rank.value))

    # Bombs (can be played any time, but we just validate here)
    # Bomb 4
    if n == 4 and all(r == ranks[0] for r in ranks) and ranks[0] not in [Rank.MAH_JONG, Rank.DOG, Rank.DRAGON, Rank.PHOENIX]:
        return Combination(CombinationType.BOMB_FOUR, sorted_cards, float(ranks[0].value))

    # Straight Flush Bomb
    if n >= 5:
        all_same_suit = all(c.suit == sorted_cards[0].suit for c in sorted_cards)
        if all_same_suit and sorted_cards[0].suit != Suit.SPECIAL:
            is_straight = True
            for i in range(n - 1):
                if sorted_cards[i+1].rank.value != sorted_cards[i].rank.value + 1:
                    is_straight = False
                    break
            if is_straight:
                return Combination(CombinationType.BOMB_STRAIGHT_FLUSH, sorted_cards, float(n * 100 + sorted_cards[-1].rank.value))

    # Regular combinations
    # Pair
    if n == 2:
        if ranks[0] == ranks[1] and ranks[0] not in [Rank.MAH_JONG, Rank.DOG, Rank.DRAGON, Rank.PHOENIX]:
            return Combination(CombinationType.PAIR, sorted_cards, float(ranks[0].value))
        if Rank.PHOENIX in ranks:
            other = ranks[0] if ranks[1] == Rank.PHOENIX else ranks[1]
            if other not in [Rank.MAH_JONG, Rank.DOG, Rank.DRAGON, Rank.PHOENIX]:
                return Combination(CombinationType.PAIR, sorted_cards, float(other.value))

    # Triple
    if n == 3:
        if ranks[0] == ranks[1] == ranks[2] and ranks[0] not in [Rank.MAH_JONG, Rank.DOG, Rank.DRAGON, Rank.PHOENIX]:
            return Combination(CombinationType.TRIPLE, sorted_cards, float(ranks[0].value))
        if ranks.count(Rank.PHOENIX) == 1:
            # Check if other two are same
            others = [r for r in ranks if r != Rank.PHOENIX]
            if others[0] == others[1] and others[0] not in [Rank.MAH_JONG, Rank.DOG, Rank.DRAGON, Rank.PHOENIX]:
                return Combination(CombinationType.TRIPLE, sorted_cards, float(others[0].value))

    # Full House
    if n == 5:
        # Without Phoenix
        if (ranks[0] == ranks[1] == ranks[2] and ranks[3] == ranks[4]) or \
           (ranks[0] == ranks[1] and ranks[2] == ranks[3] == ranks[4]):
            val = ranks[2].value # Middle card in sorted 3+2 or 2+3 is always part of the triple
            return Combination(CombinationType.FULL_HOUSE, sorted_cards, float(val))
        # With Phoenix (complex, but let's try simple cases)
        if Rank.PHOENIX in ranks:
            others = [r for r in ranks if r != Rank.PHOENIX]
            # Cases: 2+2 (Phoenix makes one a triple), or 3+1 (Phoenix makes the 1 a pair)
            if others[0] == others[1] and others[2] == others[3]:
                # 2 pairs, Phoenix can make either a triple. Best is to make the higher one triple.
                val = max(others[0].value, others[2].value)
                return Combination(CombinationType.FULL_HOUSE, sorted_cards, float(val))
            if others[0] == others[1] == others[2]:
                # 1 triple and 1 single, Phoenix makes it a full house
                val = others[0].value
                return Combination(CombinationType.FULL_HOUSE, sorted_cards, float(val))

    # Straight
    if n >= 5:
        # With Phoenix as wild card
        # Try all possible ranks for Phoenix
        if Rank.PHOENIX not in ranks:
            is_straight = True
            for i in range(n - 1):
                if sorted_cards[i+1].rank.value != sorted_cards[i].rank.value + 1:
                    is_straight = False
                    break
            if is_straight:
                return Combination(CombinationType.STRAIGHT, sorted_cards, float(sorted_cards[-1].rank.value))
        else:
            others = [r.value for r in ranks if r != Rank.PHOENIX]
            if len(set(others)) == len(others): # No duplicates
                min_r, max_r = min(others), max(others)
                if max_r - min_r < n:
                    # Could be a straight
                    # Value is the max possible rank
                    val = max(max_r, min_r + n - 1)
                    if val <= 14:
                        return Combination(CombinationType.STRAIGHT, sorted_cards, float(val))

    # Consecutive pairs
    if n >= 4 and n % 2 == 0:
        # Without Phoenix
        if Rank.PHOENIX not in ranks:
            is_consecutive_pairs = True
            for i in range(0, n, 2):
                if ranks[i] != ranks[i+1]:
                    is_consecutive_pairs = False
                    break
            if is_consecutive_pairs:
                for i in range(0, n - 2, 2):
                    if ranks[i+2].value != ranks[i].value + 1:
                        is_consecutive_pairs = False
                        break
            if is_consecutive_pairs:
                return Combination(CombinationType.CONSECUTIVE_PAIRS, sorted_cards, float(ranks[-1].value))
        else:
            # Phoenix as wild card in consecutive pairs (complex, but let's try a simple version)
            # Try all possible ranks for Phoenix
            pass

    return None

def can_play(new_comb: Combination, last_comb: Optional[Combination]) -> bool:
    if not last_comb:
        return True

    # Bombs
    if new_comb.type == CombinationType.BOMB_STRAIGHT_FLUSH:
        if last_comb.type != CombinationType.BOMB_STRAIGHT_FLUSH:
            return True
        return new_comb.value > last_comb.value

    if new_comb.type == CombinationType.BOMB_FOUR:
        if last_comb.type == CombinationType.BOMB_STRAIGHT_FLUSH:
            return False
        if last_comb.type != CombinationType.BOMB_FOUR:
            return True
        return new_comb.value > last_comb.value

    # Regular
    if new_comb.type != last_comb.type:
        return False

    if len(new_comb.cards) != len(last_comb.cards):
        return False

    return new_comb.value > last_comb.value
