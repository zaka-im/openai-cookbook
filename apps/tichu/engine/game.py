from typing import List, Optional, Dict
from .models import Card, Rank, Suit, Deck
from .rules import Combination, validate_combination, can_play, CombinationType

class Player:
    def __init__(self, id: int, name: str):
        self.id = id
        self.name = name
        self.hand: List[Card] = []
        self.team = id % 2
        self.won_cards: List[Card] = []
        self.called_tichu = False
        self.called_grand_tichu = False
        self.finished_rank: Optional[int] = None # 1st, 2nd, 3rd, 4th

    def __repr__(self):
        return f"Player({self.id}, {self.name})"

class Game:
    def __init__(self, player_names: List[str]):
        self.players = [Player(i, name) for i, name in enumerate(player_names)]
        self.deck = Deck()
        self.current_turn = 0
        self.last_combination: Optional[Combination] = None
        self.last_player_to_play: Optional[int] = None
        self.passed_players: List[int] = []
        self.trick_cards: List[Card] = []
        self.game_over = False
        self.scores = [0, 0] # Team 0, Team 1
        self.phase = "DEALING" # DEALING, EXCHANGING, PLAYING, SCORING
        self.exchange_matrix: Dict[int, Dict[int, Optional[Card]]] = {i: {j: None for j in range(4) if i != j} for i in range(4)}

    def start_game(self):
        self.deck = Deck()
        hands = self.deck.deal()
        for i, hand in enumerate(hands):
            self.players[i].hand = hand
        self.phase = "EXCHANGING"
        # In a real game, Mah Jong holder starts.
        for i, player in enumerate(self.players):
            for card in player.hand:
                if card.rank == Rank.MAH_JONG:
                    self.current_turn = i
                    break

    def exchange_card(self, from_player: int, to_player: int, card: Card):
        if self.phase != "EXCHANGING":
            return False
        if card not in self.players[from_player].hand:
            return False
        self.exchange_matrix[from_player][to_player] = card
        # Check if all exchanges done
        all_done = True
        for i in range(4):
            for j in range(4):
                if i != j and self.exchange_matrix[i][j] is None:
                    all_done = False
        if all_done:
            self.apply_exchanges()
            self.phase = "PLAYING"
        return True

    def apply_exchanges(self):
        for i in range(4):
            for j in range(4):
                if i != j:
                    card = self.exchange_matrix[i][j]
                    self.players[i].hand.remove(card)
        for i in range(4):
            for j in range(4):
                if i != j:
                    card = self.exchange_matrix[j][i]
                    self.players[i].hand.append(card)

    def play_move(self, player_id: int, cards: List[Card]) -> bool:
        if self.phase != "PLAYING":
            return False
        if player_id != self.current_turn:
            # Bombs can be played out of turn, but let's simplify for now.
            return False

        if not cards: # Pass
            if self.last_combination is None:
                return False # Cannot pass if starting a trick
            self.passed_players.append(player_id)
            self.next_turn()
            if len(self.passed_players) >= 3: # Everyone else passed
                self.resolve_trick()
            return True

        comb = validate_combination(cards, self.last_combination)
        if not comb:
            return False

        if not can_play(comb, self.last_combination):
            return False

        # Valid move
        for card in cards:
            self.players[player_id].hand.remove(card)

        self.trick_cards.extend(cards)
        self.last_combination = comb
        self.last_player_to_play = player_id
        self.passed_players = []

        if not self.players[player_id].hand:
            # Player finished
            if self.players[player_id].finished_rank is None:
                rank = len([p for p in self.players if p.finished_rank is not None]) + 1
                self.players[player_id].finished_rank = rank

        self.next_turn()
        return True

    def next_turn(self):
        while True:
            self.current_turn = (self.current_turn + 1) % 4
            if self.players[self.current_turn].hand:
                break
            # If only one player left with cards, game over
            players_with_cards = [p for p in self.players if p.hand]
            if len(players_with_cards) <= 1:
                self.game_over = True
                self.phase = "SCORING"
                self.calculate_scores()
                break

    def resolve_trick(self):
        # last_player_to_play wins the trick
        winner = self.last_player_to_play
        # Special Dragon rule
        if self.last_combination.cards[0].rank == Rank.DRAGON:
            # Give trick to opponent
            opponent_team = 1 - self.players[winner].team
            # Pick one opponent from the opponent team
            opponents = [p.id for p in self.players if p.team == opponent_team]
            opponent = opponents[0]
            self.players[opponent].won_cards.extend(self.trick_cards)
        else:
            self.players[winner].won_cards.extend(self.trick_cards)

        self.trick_cards = []
        self.last_combination = None
        self.passed_players = []
        self.current_turn = winner
        if not self.players[winner].hand:
            self.next_turn()

    def calculate_scores(self):
        # Scoring rules
        # If one team finishes 1st and 2nd, they get 200 points, other team 0.
        winners = sorted([p for p in self.players if p.finished_rank is not None], key=lambda p: p.finished_rank)
        if winners[0].team == winners[1].team:
            self.scores[winners[0].team] += 200
        else:
            # Count points in won_cards
            for p in self.players:
                p_points = sum(c.get_points() for c in p.won_cards)
                self.scores[p.team] += p_points

            # The player who is still holding cards gives them to the other team.
            # And their won cards to the winner.
            loser = next(p for p in self.players if p.hand)
            winner_of_round = winners[0]
            # won cards to winner
            self.scores[winner_of_round.team] += sum(c.get_points() for c in loser.won_cards)
            # hand cards to opponent team
            opponent_team = 1 - loser.team
            self.scores[opponent_team] += sum(c.get_points() for c in loser.hand)

        # Tichu/Grand Tichu bonuses... (omitted for simplicity)
