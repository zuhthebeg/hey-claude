// 게임 상태
let currentPlayer = 'X';
let gameBoard = ['', '', '', '', '', '', '', '', ''];
let gameActive = true;
let scores = {
    X: 0,
    O: 0,
    draw: 0
};

// 승리 조건
const winConditions = [
    [0, 1, 2], // 첫 번째 행
    [3, 4, 5], // 두 번째 행
    [6, 7, 8], // 세 번째 행
    [0, 3, 6], // 첫 번째 열
    [1, 4, 7], // 두 번째 열
    [2, 5, 8], // 세 번째 열
    [0, 4, 8], // 대각선 \
    [2, 4, 6]  // 대각선 /
];

// DOM 요소
const cells = document.querySelectorAll('.cell');
const statusElement = document.querySelector('.status');
const restartBtn = document.getElementById('restart-btn');
const resetScoreBtn = document.getElementById('reset-score-btn');
const modal = document.getElementById('winner-modal');
const modalTitle = document.getElementById('modal-title');
const playAgainBtn = document.getElementById('play-again-btn');
const scoreXElement = document.getElementById('score-x');
const scoreOElement = document.getElementById('score-o');
const scoreDrawElement = document.getElementById('score-draw');

// 초기화
function init() {
    cells.forEach(cell => {
        cell.addEventListener('click', handleCellClick);
    });

    restartBtn.addEventListener('click', restartGame);
    resetScoreBtn.addEventListener('click', resetScore);
    playAgainBtn.addEventListener('click', closeModalAndRestart);
    modal.addEventListener('click', (e) => {
        if (e.target === modal) closeModalAndRestart();
    });

    // 키보드 이벤트
    document.addEventListener('keydown', handleKeyPress);

    // 로컬 스토리지에서 점수 불러오기
    loadScores();
    updateScoreDisplay();
    updateStatus();
}

// 셀 클릭 처리
function handleCellClick(e) {
    const cell = e.target;
    const cellIndex = parseInt(cell.dataset.cellIndex);

    if (gameBoard[cellIndex] !== '' || !gameActive) {
        return;
    }

    makeMove(cell, cellIndex);
}

// 이동 처리
function makeMove(cell, index) {
    gameBoard[index] = currentPlayer;
    cell.textContent = currentPlayer;
    cell.setAttribute('data-mark', currentPlayer);
    cell.disabled = true;

    checkResult();
}

// 결과 확인
function checkResult() {
    let roundWon = false;
    let winningCombination = null;

    for (let i = 0; i < winConditions.length; i++) {
        const [a, b, c] = winConditions[i];
        if (gameBoard[a] === '' || gameBoard[b] === '' || gameBoard[c] === '') {
            continue;
        }
        if (gameBoard[a] === gameBoard[b] && gameBoard[b] === gameBoard[c]) {
            roundWon = true;
            winningCombination = [a, b, c];
            break;
        }
    }

    if (roundWon) {
        gameActive = false;
        highlightWinningCells(winningCombination);
        scores[currentPlayer]++;
        saveScores();
        updateScoreDisplay();
        setTimeout(() => {
            showModal(`🎉 Player ${currentPlayer} 승리!`);
        }, 500);
        return;
    }

    // 무승부 확인
    if (!gameBoard.includes('')) {
        gameActive = false;
        scores.draw++;
        saveScores();
        updateScoreDisplay();
        setTimeout(() => {
            showModal('🤝 무승부!');
        }, 300);
        return;
    }

    // 플레이어 전환
    currentPlayer = currentPlayer === 'X' ? 'O' : 'X';
    updateStatus();
}

// 승리 셀 강조
function highlightWinningCells(combination) {
    combination.forEach(index => {
        cells[index].classList.add('win');
    });
}

// 상태 업데이트
function updateStatus() {
    const playerSpan = statusElement.querySelector('.current-player');
    playerSpan.textContent = `Player ${currentPlayer}`;
    statusElement.setAttribute('data-player', currentPlayer);
    statusElement.innerHTML = `<span class="current-player">Player ${currentPlayer}</span>의 차례`;
}

// 점수 표시 업데이트
function updateScoreDisplay() {
    scoreXElement.textContent = scores.X;
    scoreOElement.textContent = scores.O;
    scoreDrawElement.textContent = scores.draw;
}

// 모달 표시
function showModal(message) {
    modalTitle.textContent = message;
    modal.classList.add('show');
}

// 모달 닫기 및 재시작
function closeModalAndRestart() {
    modal.classList.remove('show');
    restartGame();
}

// 게임 재시작
function restartGame() {
    gameBoard = ['', '', '', '', '', '', '', '', ''];
    gameActive = true;
    currentPlayer = 'X';

    cells.forEach(cell => {
        cell.textContent = '';
        cell.disabled = false;
        cell.removeAttribute('data-mark');
        cell.classList.remove('win');
    });

    updateStatus();
}

// 점수 초기화
function resetScore() {
    if (confirm('점수를 초기화하시겠습니까?')) {
        scores = { X: 0, O: 0, draw: 0 };
        saveScores();
        updateScoreDisplay();
    }
}

// 로컬 스토리지에 점수 저장
function saveScores() {
    localStorage.setItem('tictactoe-scores', JSON.stringify(scores));
}

// 로컬 스토리지에서 점수 불러오기
function loadScores() {
    const savedScores = localStorage.getItem('tictactoe-scores');
    if (savedScores) {
        scores = JSON.parse(savedScores);
    }
}

// 키보드 입력 처리
function handleKeyPress(e) {
    if (!gameActive) return;

    const key = e.key;
    if (key >= '1' && key <= '9') {
        const cellIndex = parseInt(key) - 1;
        const cell = cells[cellIndex];

        if (gameBoard[cellIndex] === '' && gameActive) {
            makeMove(cell, cellIndex);
        }
    } else if (key === 'r' || key === 'R') {
        restartGame();
    } else if (key === 'Escape') {
        if (modal.classList.contains('show')) {
            closeModalAndRestart();
        }
    }
}

// 페이지 로드 시 초기화
document.addEventListener('DOMContentLoaded', init);
