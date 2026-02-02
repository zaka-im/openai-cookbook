import json
import os
from openai import OpenAI
from .models import Card, Rank, Suit
from .rules import validate_combination, can_play

class TichuAI:
    def __init__(self, api_key=None):
        api_key = api_key or os.environ.get("OPENAI_API_KEY")
        if api_key:
            self.client = OpenAI(api_key=api_key)
        else:
            self.client = None

    def get_move(self, player_hand: list[Card], last_combination, game_state_desc: str) -> list[Card]:
        if not self.client:
            return [] # Cannot get move without client
        # Convert cards to a readable format for the prompt
        hand_str = ", ".join([str(c) for c in player_hand])
        last_comb_str = str(last_combination) if last_combination else "None (You are leading)"

        prompt = f"""
You are a Tichu expert playing a game of Tichu.
Current hand: {hand_str}
Last combination played: {last_comb_str}
Game state: {game_state_desc}

Your task is to choose the best cards to play.
Rules:
- You must play a combination of the same type and length as the last one, but with a higher value.
- If you cannot or do not want to play, return an empty list for "pass".
- Bombs can beat any non-bomb combination.
- Return your move as a JSON object with a "cards" key containing a list of card descriptions like "TWO of Jade".

Possible cards in your hand: {hand_str}

Respond only with JSON.
"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "system", "content": "You are a Tichu AI."},
                          {"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            data = json.loads(response.choices[0].message.content)
            card_names = data.get("cards", [])

            # Map names back to Card objects
            move_cards = []
            hand_copy = list(player_hand)
            for name in card_names:
                for card in hand_copy:
                    if str(card) == name:
                        move_cards.append(card)
                        hand_copy.remove(card)
                        break

            return move_cards
        except Exception as e:
            print(f"AI Error: {e}")
            return [] # Pass on error
