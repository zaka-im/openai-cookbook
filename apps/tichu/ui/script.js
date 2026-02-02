let gameState = null;
let selectedCards = [];
let myPlayerId = 0; // Assume we are player 0

async function startGame() {
    const response = await fetch('/api/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ players: ['Human', 'AI 1', 'AI 2', 'AI 3'] })
    });
    gameState = await response.json();
    document.getElementById('game-info').style.display = 'none';
    document.getElementById('game-board').style.display = 'block';
    render();
}

function render() {
    if (!gameState) return;

    document.getElementById('status').innerText = `Phase: ${gameState.phase} | Current Turn: ${gameState.players[gameState.current_turn].name}`;

    // Render my hand
    const handDiv = document.getElementById('my-hand');
    handDiv.innerHTML = '';
    const myHand = gameState.players[myPlayerId].hand;
    myHand.forEach((card, index) => {
        const cardDiv = document.createElement('div');
        cardDiv.className = `card ${card.suit}`;
        cardDiv.innerText = `${card.rank}\n${card.suit}`;
        cardDiv.onclick = () => toggleSelect(card, cardDiv);
        if (selectedCards.find(c => c.rank === card.rank && c.suit === card.suit)) {
            cardDiv.classList.add('selected');
        }
        handDiv.appendChild(cardDiv);
    });

    // Render last combination
    const lastCombDiv = document.getElementById('last-comb');
    lastCombDiv.innerHTML = '';
    if (gameState.last_combination) {
        gameState.last_combination.cards.forEach(card => {
            const cardDiv = document.createElement('div');
            cardDiv.className = `card ${card.suit}`;
            cardDiv.innerText = `${card.rank}\n${card.suit}`;
            lastCombDiv.appendChild(cardDiv);
        });
    } else {
        lastCombDiv.innerText = "None";
    }

    // Render players
    const playersDiv = document.getElementById('players-info');
    playersDiv.innerHTML = '<h3>Players:</h3>';
    gameState.players.forEach(p => {
        const pDiv = document.createElement('div');
        pDiv.innerText = `${p.name}: ${p.hand.length} cards | Won: ${p.won_cards_count}`;
        if (p.id === gameState.current_turn) pDiv.style.fontWeight = 'bold';
        playersDiv.appendChild(pDiv);
    });
}

function toggleSelect(card, el) {
    const index = selectedCards.findIndex(c => c.rank === card.rank && c.suit === card.suit);
    if (index > -1) {
        selectedCards.splice(index, 1);
        el.classList.remove('selected');
    } else {
        selectedCards.push(card);
        el.classList.add('selected');
    }
}

async function playMove() {
    const response = await fetch('/api/play', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ player_id: myPlayerId, cards: selectedCards })
    });
    const result = await response.json();
    if (result.error) {
        alert(result.error);
    } else {
        gameState = result;
        selectedCards = [];
        render();
    }
}

async function passTurn() {
    const response = await fetch('/api/play', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ player_id: myPlayerId, cards: [] })
    });
    const result = await response.json();
    if (result.error) {
        alert(result.error);
    } else {
        gameState = result;
        selectedCards = [];
        render();
    }
}
