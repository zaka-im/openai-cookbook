from enum import Enum, IntEnum
from typing import List, Optional, Tuple, Union

class Suit(Enum):
    JADE = "Jade"
    SWORD = "Sword"
    PAGODA = "Pagoda"
    STAR = "Star"
    SPECIAL = "Special"

class Rank(IntEnum):
    MAH_JONG = 1
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13
    ACE = 14
    PHOENIX = 15
    DRAGON = 16
    DOG = 0

class Card:
    def __init__(self, rank: Rank, suit: Suit):
        self.rank = rank
        self.suit = suit

    def __repr__(self):
        return f"{self.rank.name} of {self.suit.value}"

    def __eq__(self, other):
        if not isinstance(other, Card):
            return False
        return self.rank == other.rank and self.suit == other.suit

    def __hash__(self):
        return hash((self.rank, self.suit))

    def get_points(self) -> int:
        if self.rank == Rank.FIVE:
            return 5
        if self.rank == Rank.TEN or self.rank == Rank.KING:
            return 10
        if self.rank == Rank.DRAGON:
            return 25
        if self.rank == Rank.PHOENIX:
            return -25
        return 0

import random
class Deck:
    def __init__(self):
        self.cards = []
        for suit in [Suit.JADE, Suit.SWORD, Suit.PAGODA, Suit.STAR]:
            for rank in range(2, 15):
                self.cards.append(Card(Rank(rank), suit))

        self.cards.append(Card(Rank.MAH_JONG, Suit.SPECIAL))
        self.cards.append(Card(Rank.DOG, Suit.SPECIAL))
        self.cards.append(Card(Rank.PHOENIX, Suit.SPECIAL))
        self.cards.append(Card(Rank.DRAGON, Suit.SPECIAL))

    def shuffle(self):
        random.shuffle(self.cards)

    def deal(self) -> List[List[Card]]:
        self.shuffle()
        hands = [[] for _ in range(4)]
        for i, card in enumerate(self.cards):
            hands[i % 4].append(card)
        return hands
