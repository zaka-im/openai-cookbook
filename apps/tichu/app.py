from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from engine.game import Game
from engine.models import Card, Rank, Suit
from engine.ai import TichuAI
from engine.rules import validate_combination, can_play
import os
import time

app = Flask(__name__, static_folder='ui')
CORS(app)

game = None

@app.route('/')
def index():
    return send_from_directory('ui', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('ui', path)

@app.route('/api/start', methods=['POST'])
def start_game():
    global game
    data = request.json
    player_names = data.get('players', ['Player 1', 'AI 1', 'AI 2', 'AI 3'])
    game = Game(player_names)
    game.start_game()
    # Automate all exchanges for now
    for i in range(4):
        # Just exchange first 3 cards to other players
        cards = list(game.players[i].hand[:3])
        targets = [j for j in range(4) if j != i]
        for target, card in zip(targets, cards):
            game.exchange_card(i, target, card)

    # If it's AI turn to play first
    handle_ai_turns()

    return jsonify(get_game_state())

@app.route('/api/state', methods=['GET'])
def state():
    if not game:
        return jsonify({"error": "No game started"}), 400
    return jsonify(get_game_state())

@app.route('/api/play', methods=['POST'])
def play():
    if not game:
        return jsonify({"error": "No game started"}), 400
    data = request.json
    player_id = data.get('player_id')
    card_data = data.get('cards', [])

    # Map card data to Card objects
    player = game.players[player_id]
    cards_to_play = []
    for c_data in card_data:
        rank = Rank[c_data['rank']]
        suit = Suit[c_data['suit']]
        # Find the card in hand
        for card in player.hand:
            if card.rank == rank and card.suit == suit:
                cards_to_play.append(card)
                break

    success = game.play_move(player_id, cards_to_play)
    if success:
        handle_ai_turns()
        return jsonify(get_game_state())
    else:
        return jsonify({"error": "Invalid move"}), 400

def handle_ai_turns():
    global game
    ai = TichuAI()
    while not game.game_over and "AI" in game.players[game.current_turn].name:
        # For prototype, if no API key, use simple AI (play first valid card or pass)
        player = game.players[game.current_turn]
        if not os.environ.get("OPENAI_API_KEY"):
            # Mock AI logic: try to play a single card or pass
            move = []
            for card in player.hand:
                comb = validate_combination([card], game.last_combination)
                if comb and can_play(comb, game.last_combination):
                    move = [card]
                    break
            game.play_move(game.current_turn, move)
        else:
            # Use real AI
            # Need to provide game state desc
            desc = f"Phase: {game.phase}, Last combination: {game.last_combination}"
            move = ai.get_move(player.hand, game.last_combination, desc)
            game.play_move(game.current_turn, move)

@app.route('/api/exchange', methods=['POST'])
def exchange():
    if not game:
        return jsonify({"error": "No game started"}), 400
    data = request.json
    from_p = data.get('from_player')
    to_p = data.get('to_player')
    c_data = data.get('card')

    rank = Rank[c_data['rank']]
    suit = Suit[c_data['suit']]
    player = game.players[from_p]
    card_to_ex = None
    for card in player.hand:
        if card.rank == rank and card.suit == suit:
            card_to_ex = card
            break

    if card_to_ex:
        success = game.exchange_card(from_p, to_p, card_to_ex)
        if success:
            return jsonify(get_game_state())

    return jsonify({"error": "Invalid exchange"}), 400

def get_game_state():
    return {
        "phase": game.phase,
        "current_turn": game.current_turn,
        "players": [
            {
                "id": p.id,
                "name": p.name,
                "hand": [{"rank": c.rank.name, "suit": c.suit.name} for c in p.hand],
                "won_cards_count": len(p.won_cards),
                "finished_rank": p.finished_rank
            } for p in game.players
        ],
        "last_combination": {
            "type": game.last_combination.type,
            "value": game.last_combination.value,
            "cards": [{"rank": c.rank.name, "suit": c.suit.name} for c in game.last_combination.cards]
        } if game.last_combination else None,
        "scores": game.scores,
        "game_over": game.game_over
    }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
