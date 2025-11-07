// Configuration du jeu
const config = {
    boardSize: 8,
    cellSize: 50,
    currentPlayer: 'black', // 'black' ou 'white'
    selectedPiece: null,
    validMoves: [],
    gameActive: false,
    gameState: 'waiting', // 'waiting', 'playing', 'gameover'
    moveCount: 0,
    players: {
        black: { name: 'Joueur Noir', pieces: 12, kings: 0 },
        white: { name: 'Joueur Blanc', pieces: 12, kings: 0 }
    },
    board: []
};

// Éléments du DOM
const elements = {
    gameBoard: document.getElementById('game-board'),
    currentPlayerDisplay: document.getElementById('current-player'),
    blackPiecesCount: document.getElementById('black-pieces'),
    whitePiecesCount: document.getElementById('white-pieces'),
    blackKingsCount: document.getElementById('black-kings'),
    whiteKingsCount: document.getElementById('white-kings'),
    moveHistory: document.getElementById('move-history'),
    newGameBtn: document.getElementById('new-game-btn'),
    saveGameBtn: document.getElementById('save-game-btn'),
    resignBtn: document.getElementById('resign-btn'),
    newGameModal: document.getElementById('new-game-modal'),
    startNewGameBtn: document.getElementById('start-new-game'),
    cancelNewGameBtn: document.getElementById('cancel-new-game'),
    blackPlayerInput: document.getElementById('black-player-input'),
    whitePlayerInput: document.getElementById('white-player-input')
};

// Initialisation du jeu
function initGame() {
    setupEventListeners();
    initializeBoard();
    renderBoard();
    updateGameStatus();
    
    // Afficher la modale de nouvelle partie
    showNewGameModal();
}

// Configuration des écouteurs d'événements
function setupEventListeners() {
    // Boutons
    elements.newGameBtn.addEventListener('click', showNewGameModal);
    elements.saveGameBtn.addEventListener('click', saveGame);
    elements.resignBtn.addEventListener('click', resignGame);
    elements.startNewGameBtn.addEventListener('click', startNewGame);
    elements.cancelNewGameBtn.addEventListener('click', hideNewGameModal);
    
    // Clic sur une case du plateau
    document.querySelectorAll('[data-position]').forEach(cell => {
        cell.addEventListener('click', () => handleCellClick(cell.dataset.position));
    });
    
    // Gestion du clavier pour l'accessibilité
    document.addEventListener('keydown', handleKeyPress);
}

// Afficher la modale de nouvelle partie
function showNewGameModal() {
    elements.newGameModal.classList.remove('hidden');
}

// Masquer la modale de nouvelle partie
function hideNewGameModal() {
    elements.newGameModal.classList.add('hidden');
}

// Démarrer une nouvelle partie
function startNewGame() {
    const blackName = elements.blackPlayerInput.value.trim() || 'Joueur Noir';
    const whiteName = elements.whitePlayerInput.value.trim() || 'Joueur Blanc';
    
    config.players.black.name = blackName;
    config.players.white.name = whiteName;
    
    resetGame();
    hideNewGameModal();
}

// Réinitialiser le jeu
function resetGame() {
    config.currentPlayer = 'black';
    config.selectedPiece = null;
    config.validMoves = [];
    config.gameActive = true;
    config.gameState = 'playing';
    config.moveCount = 0;
    config.players.black.pieces = 12;
    config.players.white.pieces = 12;
    config.players.black.kings = 0;
    config.players.white.kings = 0;
    
    initializeBoard();
    renderBoard();
    updateGameStatus();
    clearMoveHistory();
    
    // Démarrer le chronomètre
    startGameTimer();
}

// Initialiser le plateau de jeu
function initializeBoard() {
    config.board = [];
    
    for (let row = 0; row < config.boardSize; row++) {
        config.board[row] = [];
        for (let col = 0; col < config.boardSize; col++) {
            // Cases noires (où les pions peuvent être placés)
            if ((row + col) % 2 === 1) {
                // Lignes 0-2: pions noirs
                if (row < 3) {
                    config.board[row][col] = { type: 'pawn', color: 'black', isKing: false };
                }
                // Lignes 5-7: pions blancs
                else if (row > 4) {
                    config.board[row][col] = { type: 'pawn', color: 'white', isKing: false };
                }
                // Cases vides
                else {
                    config.board[row][col] = null;
                }
            }
            // Cases blanches (inaccessibles)
            else {
                config.board[row][col] = null;
            }
        }
    }
}

// Rendu du plateau de jeu
function renderBoard() {
    // Réinitialiser les classes des cellules
    document.querySelectorAll('[data-position]').forEach(cell => {
        cell.className = 'w-12 h-12 border border-gray-400 flex items-center justify-center relative';
        cell.innerHTML = ''; // Supprimer tout contenu existant
        
        // Ajouter la classe de couleur pour les cases noires
        const position = cell.dataset.position;
        const { row, col } = positionToIndices(position);
        
        if ((row + col) % 2 === 1) {
            cell.classList.add('bg-amber-800');
        } else {
            cell.classList.add('bg-amber-100');
        }
    });
    
    // Afficher les pièces
    for (let row = 0; row < config.boardSize; row++) {
        for (let col = 0; col < config.boardSize; col++) {
            const piece = config.board[row][col];
            if (piece) {
                const position = indicesToPosition(row, col);
                const cell = document.querySelector(`[data-position="${position}"]`);
                
                if (cell) {
                    const pieceElement = document.createElement('div');
                    pieceElement.className = `piece ${piece.color} ${piece.isKing ? 'king' : ''}`;
                    pieceElement.dataset.color = piece.color;
                    pieceElement.dataset.position = position;
                    pieceElement.setAttribute('role', 'button');
                    pieceElement.setAttribute('aria-label', `${piece.color === 'black' ? 'Pion noir' : 'Pion blanc'} en position ${position}`);
                    
                    // Ajouter l'effet de sélection
                    if (config.selectedPiece && config.selectedPiece.position === position) {
                        pieceElement.classList.add('selected');
                    }
                    
                    cell.appendChild(pieceElement);
                }
            }
        }
    }
    
    // Afficher les mouvements valides
    config.validMoves.forEach(move => {
        const cell = document.querySelector(`[data-position="${move.to}"]`);
        if (cell) {
            cell.classList.add(move.isCapture ? 'capture-move' : 'valid-move');
        }
    });
}

// Gérer le clic sur une case
function handleCellClick(position) {
    if (!config.gameActive) return;
    
    const { row, col } = positionToIndices(position);
    const piece = config.board[row]?.[col];
    
    // Si une pièce est déjà sélectionnée, essayer de la déplacer
    if (config.selectedPiece) {
        const move = config.validMoves.find(m => m.to === position);
        if (move) {
            makeMove(move);
        } else {
            // Si on clique sur une autre pièce du même joueur, la sélectionner
            if (piece && piece.color === config.currentPlayer) {
                selectPiece(position);
            } else {
                // Sinon, désélectionner
                clearSelection();
            }
        }
    }
    // Si aucune pièce n'est sélectionnée et qu'on clique sur une pièce du joueur actuel
    else if (piece && piece.color === config.currentPlayer) {
        selectPiece(position);
    }
}

// Sélectionner une pièce
function selectPiece(position) {
    const { row, col } = positionToIndices(position);
    const piece = config.board[row][col];
    
    if (!piece || piece.color !== config.currentPlayer) return;
    
    config.selectedPiece = { position, piece };
    config.validMoves = getValidMoves(position);
    
    renderBoard();
}

// Effacer la sélection
function clearSelection() {
    config.selectedPiece = null;
    config.validMoves = [];
    renderBoard();
}

// Obtenir les mouvements valides pour une pièce
function getValidMoves(position) {
    const { row, col } = positionToIndices(position);
    const piece = config.board[row][col];
    const moves = [];
    
    if (!piece) return moves;
    
    const directions = [];
    
    // Déterminer les directions de déplacement en fonction du type de pièce
    if (piece.isKing || piece.color === 'black') {
        directions.push({ dr: 1, dc: -1 }); // Bas-gauche
        directions.push({ dr: 1, dc: 1 });  // Bas-droite
    }
    
    if (piece.isKing || piece.color === 'white') {
        directions.push({ dr: -1, dc: -1 }); // Haut-gauche
        directions.push({ dr: -1, dc: 1 });  // Haut-droite
    }
    
    // Vérifier les déplacements simples
    for (const dir of directions) {
        const newRow = row + dir.dr;
        const newCol = col + dir.dc;
        
        if (isValidPosition(newRow, newCol) && !config.board[newRow][newCol]) {
            moves.push({
                from: position,
                to: indicesToPosition(newRow, newCol),
                isCapture: false
            });
        }
    }
    
    // Vérifier les prises
    const captures = findCaptures(position, piece.color, new Set());
    if (captures.length > 0) {
        return captures; // Si des prises sont possibles, on ne peut faire que des prises
    }
    
    return moves;
}

// Trouver toutes les prises possibles
function findCaptures(position, color, capturedPieces, depth = 0) {
    const { row, col } = positionToIndices(position);
    const piece = config.board[row][col];
    const captures = [];
    
    if (!piece || piece.color !== color) return captures;
    
    const directions = [
        { dr: 1, dc: -1 }, // Bas-gauche
        { dr: 1, dc: 1 },  // Bas-droite
        { dr: -1, dc: -1 }, // Haut-gauche
        { dr: -1, dc: 1 }   // Haut-droite
    ];
    
    for (const dir of directions) {
        const jumpRow = row + dir.dr;
        const jumpCol = col + dir.dc;
        const landRow = row + 2 * dir.dr;
        const landCol = col + 2 * dir.dc;
        
        // Vérifier si le saut est valide
        if (isValidPosition(jumpRow, jumpCol) && 
            isValidPosition(landRow, landCol) &&
            config.board[jumpRow][jumpCol] && 
            config.board[jumpRow][jumpCol].color !== color &&
            !config.board[landRow][landCol]) {
            
            const capturedPosition = indicesToPosition(jumpRow, jumpCol);
            
            // Éviter les boucles infinies avec des pièces déjà capturées
            if (capturedPieces.has(capturedPosition)) continue;
            
            // Vérifier les prises multiples
            const newCaptured = new Set([...capturedPieces, capturedPosition]);
            const fromPos = depth === 0 ? position : indicesToPosition(row, col);
            const toPos = indicesToPosition(landRow, landCol);
            
            // Vérifier les prises supplémentaires depuis la nouvelle position
            const additionalCaptures = findCaptures(toPos, color, newCaptured, depth + 1);
            
            if (additionalCaptures.length > 0) {
                captures.push(...additionalCaptures);
            } else {
                captures.push({
                    from: fromPos,
                    to: toPos,
                    isCapture: true,
                    captured: capturedPosition
                });
            }
        }
    }
    
    return captures;
}

// Effectuer un mouvement
function makeMove(move) {
    const { from, to, isCapture, captured } = move;
    const fromPos = positionToIndices(from);
    const toPos = positionToIndices(to);
    const piece = config.board[fromPos.row][fromPos.col];
    
    if (!piece) return false;
    
    // Déplacer la pièce
    config.board[toPos.row][toPos.col] = { ...piece };
    config.board[fromPos.row][fromPos.col] = null;
    
    // Gérer la capture d'une pièce
    if (isCapture && captured) {
        const capturedPos = positionToIndices(captured);
        config.board[capturedPos.row][capturedPos.col] = null;
        
        // Mettre à jour le compteur de pièces
        const opponentColor = piece.color === 'black' ? 'white' : 'black';
        config.players[opponentColor].pieces--;
    }
    
    // Promouvoir en dame si nécessaire
    if ((piece.color === 'black' && toPos.row === 7) || 
        (piece.color === 'white' && toPos.row === 0)) {
        if (!piece.isKing) {
            config.board[toPos.row][toPos.col].isKing = true;
            config.players[piece.color].kings++;
        }
    }
    
    // Vérifier si la partie est terminée
    checkGameOver();
    
    // Changer de joueur si nécessaire
    if (!isCapture || !hasMoreCaptures(to)) {
        config.currentPlayer = config.currentPlayer === 'black' ? 'white' : 'black';
        config.moveCount++;
    }
    
    // Mettre à jour l'affichage
    updateGameStatus();
    addMoveToHistory(move);
    clearSelection();
    renderBoard();
    
    return true;
}

// Vérifier si une pièce a des captures supplémentaires
function hasMoreCaptures(position) {
    const { row, col } = positionToIndices(position);
    const piece = config.board[row][col];
    
    if (!piece) return false;
    
    const captures = findCaptures(position, piece.color, new Set());
    return captures.length > 0;
}

// Vérifier si la partie est terminée
function checkGameOver() {
    // Vérifier si un joueur n'a plus de pièces
    if (config.players.black.pieces === 0) {
        endGame('white', 'Toutes les pièces noires ont été capturées !');
        return;
    }
    
    if (config.players.white.pieces === 0) {
        endGame('black', 'Toutes les pièces blanches ont été capturées !');
        return;
    }
    
    // Vérifier si le joueur actuel peut jouer
    const currentPlayer = config.currentPlayer;
    let canMove = false;
    
    for (let row = 0; row < config.boardSize; row++) {
        for (let col = 0; col < config.boardSize; col++) {
            const piece = config.board[row][col];
            if (piece && piece.color === currentPlayer) {
                const position = indicesToPosition(row, col);
                const moves = getValidMoves(position);
                if (moves.length > 0) {
                    canMove = true;
                    break;
                }
            }
        }
        if (canMove) break;
    }
    
    if (!canMove) {
        const winner = currentPlayer === 'black' ? 'white' : 'black';
        endGame(winner, `Le joueur ${currentPlayer} ne peut plus jouer !`);
    }
}

// Terminer la partie
function endGame(winner, message) {
    config.gameActive = false;
    config.gameState = 'gameover';
    
    alert(`Partie terminée ! ${config.players[winner].name} a gagné !\n${message}`);
    
    // Mettre à jour l'interface utilisateur
    updateGameStatus();
}

// Mettre à jour l'état du jeu dans l'interface utilisateur
function updateGameStatus() {
    // Mettre à jour le joueur actuel
    elements.currentPlayerDisplay.textContent = `Joueur actuel : ${config.currentPlayer === 'black' ? 'Noir' : 'Blanc'}`;
    
    // Mettre à jour les compteurs de pièces
    elements.blackPiecesCount.textContent = config.players.black.pieces;
    elements.whitePiecesCount.textContent = config.players.white.pieces;
    elements.blackKingsCount.textContent = config.players.black.kings;
    elements.whiteKingsCount.textContent = config.players.white.kings;
    
    // Mettre à jour l'état des boutons
    elements.saveGameBtn.disabled = !config.gameActive;
    elements.resignBtn.disabled = !config.gameActive;
}

// Ajouter un mouvement à l'historique
function addMoveToHistory(move) {
    const moveElement = document.createElement('div');
    moveElement.className = 'border-b border-gray-200 py-1';
    moveElement.textContent = `#${config.moveCount + 1}: ${move.from} → ${move.to}`;
    
    if (move.isCapture) {
        moveElement.textContent += ` (prise en ${move.captured})`;
    }
    
    elements.moveHistory.prepend(moveElement);
    
    // Supprimer le message par défaut s'il est présent
    const defaultMessage = elements.moveHistory.querySelector('.text-gray-500');
    if (defaultMessage) {
        defaultMessage.remove();
    }
}

// Effacer l'historique des coups
function clearMoveHistory() {
    elements.moveHistory.innerHTML = '<div class="text-gray-500 italic">Aucun coup joué pour le moment</div>';
}

// Sauvegarder la partie
function saveGame() {
    const gameData = {
        board: config.board,
        currentPlayer: config.currentPlayer,
        players: config.players,
        moveCount: config.moveCount
    };
    
    localStorage.setItem('dames_saved_game', JSON.stringify(gameData));
    alert('Partie sauvegardée avec succès !');
}

// Charger une partie sauvegardée
function loadGame() {
    const savedGame = localStorage.getItem('dames_saved_game');
    if (savedGame) {
        try {
            const gameData = JSON.parse(savedGame);
            config.board = gameData.board;
            config.currentPlayer = gameData.currentPlayer;
            config.players = gameData.players;
            config.moveCount = gameData.moveCount;
            config.gameActive = true;
            
            renderBoard();
            updateGameStatus();
            clearMoveHistory();
            
            // Reconstruire l'historique (simplifié)
            elements.moveHistory.innerHTML = '<div class="text-gray-500 italic">Chargement de la partie...</div>';
            
            alert('Partie chargée avec succès !');
            return true;
        } catch (e) {
            console.error('Erreur lors du chargement de la partie :', e);
            alert('Erreur lors du chargement de la partie.');
        }
    } else {
        alert('Aucune partie sauvegardée trouvée.');
    }
    return false;
}

// Abandonner la partie
function resignGame() {
    if (confirm('Êtes-vous sûr de vouloir abandonner la partie ?')) {
        const winner = config.currentPlayer === 'black' ? 'white' : 'black';
        endGame(winner, `${config.players[config.currentPlayer].name} a abandonné.`);
    }
}

// Gérer les touches du clavier
function handleKeyPress(event) {
    if (!config.gameActive) return;
    
    // Échap pour annuler la sélection
    if (event.key === 'Escape') {
        clearSelection();
    }
    
    // Ctrl+Z pour annuler le dernier coup
    if ((event.ctrlKey || event.metaKey) && event.key === 'z') {
        // Implémenter l'annulation du dernier coup si nécessaire
    }
}

// Convertir les coordonnées de position (ex: 'a1') en indices de tableau (ligne, colonne)
function positionToIndices(position) {
    const col = position.charCodeAt(0) - 'a'.charCodeAt(0);
    const row = 8 - parseInt(position[1]);
    return { row, col };
}

// Convertir les indices de tableau en position (ex: 0,0 -> 'a8')
function indicesToPosition(row, col) {
    const colChar = String.fromCharCode('a'.charCodeAt(0) + col);
    const rowNum = 8 - row;
    return `${colChar}${rowNum}`;
}

// Vérifier si une position est valide
function isValidPosition(row, col) {
    return row >= 0 && row < config.boardSize && col >= 0 && col < config.boardSize;
}

// Démarrer le chronomètre de jeu
function startGameTimer() {
    let seconds = 0;
    const timerElement = document.getElementById('timer-value');
    
    // Réinitialiser le chronomètre
    timerElement.textContent = '00:00';
    
    // Mettre à jour le chronomètre chaque seconde
    const timerInterval = setInterval(() => {
        if (!config.gameActive) {
            clearInterval(timerInterval);
            return;
        }
        
        seconds++;
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = seconds % 60;
        
        timerElement.textContent = `${minutes.toString().padStart(2, '0')}:${remainingSeconds.toString().padStart(2, '0')}`;
    }, 1000);
}

// Démarrer le jeu lorsque le DOM est chargé
document.addEventListener('DOMContentLoaded', initGame);
