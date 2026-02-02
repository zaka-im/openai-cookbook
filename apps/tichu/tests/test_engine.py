import unittest
from apps.tichu.engine.models import Card, Rank, Suit
from apps.tichu.engine.rules import validate_combination, CombinationType, can_play
from apps.tichu.engine.game import Game

class TestTichuEngine(unittest.TestCase):
    def test_single_card(self):
        c = Card(Rank.TWO, Suit.JADE)
        comb = validate_combination([c])
        self.assertIsNotNone(comb)
        self.assertEqual(comb.type, CombinationType.SINGLE)
        self.assertEqual(comb.value, 2.0)

    def test_pair(self):
        c1 = Card(Rank.THREE, Suit.JADE)
        c2 = Card(Rank.THREE, Suit.SWORD)
        comb = validate_combination([c1, c2])
        self.assertIsNotNone(comb)
        self.assertEqual(comb.type, CombinationType.PAIR)
        self.assertEqual(comb.value, 3.0)

    def test_phoenix_pair(self):
        c1 = Card(Rank.FOUR, Suit.PAGODA)
        c2 = Card(Rank.PHOENIX, Suit.SPECIAL)
        comb = validate_combination([c1, c2])
        self.assertIsNotNone(comb)
        self.assertEqual(comb.type, CombinationType.PAIR)
        self.assertEqual(comb.value, 4.0)

    def test_straight(self):
        cards = [
            Card(Rank.TWO, Suit.JADE),
            Card(Rank.THREE, Suit.SWORD),
            Card(Rank.FOUR, Suit.PAGODA),
            Card(Rank.FIVE, Suit.STAR),
            Card(Rank.SIX, Suit.JADE)
        ]
        comb = validate_combination(cards)
        self.assertIsNotNone(comb)
        self.assertEqual(comb.type, CombinationType.STRAIGHT)
        self.assertEqual(comb.value, 6.0)

    def test_can_play(self):
        c1 = Card(Rank.FIVE, Suit.JADE)
        comb1 = validate_combination([c1])

        c2 = Card(Rank.TEN, Suit.SWORD)
        comb2 = validate_combination([c2])

        self.assertTrue(can_play(comb2, comb1))
        self.assertFalse(can_play(comb1, comb2))

    def test_game_init(self):
        game = Game(["P1", "P2", "P3", "P4"])
        game.start_game()
        self.assertEqual(len(game.players[0].hand), 14)
        self.assertEqual(game.phase, "EXCHANGING")

    def test_bomb_beats_single(self):
        c1 = Card(Rank.ACE, Suit.JADE)
        comb1 = validate_combination([c1])

        bomb_cards = [
            Card(Rank.TWO, Suit.JADE),
            Card(Rank.TWO, Suit.SWORD),
            Card(Rank.TWO, Suit.PAGODA),
            Card(Rank.TWO, Suit.STAR)
        ]
        bomb_comb = validate_combination(bomb_cards)

        self.assertTrue(can_play(bomb_comb, comb1))

    def test_full_house(self):
        cards = [
            Card(Rank.FIVE, Suit.JADE),
            Card(Rank.FIVE, Suit.SWORD),
            Card(Rank.FIVE, Suit.PAGODA),
            Card(Rank.TWO, Suit.STAR),
            Card(Rank.TWO, Suit.JADE)
        ]
        comb = validate_combination(cards)
        self.assertIsNotNone(comb)
        self.assertEqual(comb.type, CombinationType.FULL_HOUSE)
        self.assertEqual(comb.value, 5.0)

    def test_consecutive_pairs(self):
        cards = [
            Card(Rank.THREE, Suit.JADE),
            Card(Rank.THREE, Suit.SWORD),
            Card(Rank.FOUR, Suit.PAGODA),
            Card(Rank.FOUR, Suit.STAR)
        ]
        comb = validate_combination(cards)
        self.assertIsNotNone(comb)
        self.assertEqual(comb.type, CombinationType.CONSECUTIVE_PAIRS)
        self.assertEqual(comb.value, 4.0)

if __name__ == "__main__":
    unittest.main()
