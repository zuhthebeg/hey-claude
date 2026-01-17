// Game state
let targetNumber = 0;
let attemptsLeft = 10;
let maxAttempts = 10;
let gameActive = false;
let guessHistory = [];

// DOM elements
const guessInput = document.getElementById('guess-input');
const submitBtn = document.getElementById('submit-btn');
const resetBtn = document.getElementById('reset-btn');
const attemptsDisplay = document.getElementById('attempts');
const bestScoreDisplay = document.getElementById('best-score');
const hintDisplay = document.getElementById('hint');
const historyList = document.getElementById('history');
const modal = document.getElementById('modal');
const modalTitle = document.getElementById('modal-title');
const modalMessage = document.getElementById('modal-message');
const modalClose = document.getElementById('modal-close');
const themeToggle = document.getElementById('theme-toggle');

// Initialize game
function initGame() {
    targetNumber = Math.floor(Math.random() * 100) + 1;
    attemptsLeft = maxAttempts;
    gameActive = true;
    guessHistory = [];

    updateDisplay();
    clearHint();
    clearHistory();
    guessInput.value = '';
    guessInput.disabled = false;
    submitBtn.disabled = false;
    guessInput.focus();

    console.log('New game started! Target:', targetNumber); // Debug only
}

// Update display
function updateDisplay() {
    attemptsDisplay.textContent = attemptsLeft;
    updateBestScore();
}

// Handle guess submission
function handleGuess() {
    if (!gameActive) return;

    const guess = parseInt(guessInput.value);

    // Validation
    if (isNaN(guess) || guess < 1 || guess > 100) {
        showHint('1부터 100 사이의 숫자를 입력하세요', 'neutral');
        return;
    }

    // Check for duplicate guess
    if (guessHistory.includes(guess)) {
        showHint('이미 시도한 숫자입니다', 'neutral');
        return;
    }

    // Process guess
    attemptsLeft--;
    guessHistory.push(guess);
    addToHistory(guess);

    if (guess === targetNumber) {
        handleWin();
    } else if (attemptsLeft === 0) {
        handleLose();
    } else {
        if (guess > targetNumber) {
            showHint('너무 높아요! ⬇️', 'too-high');
        } else {
            showHint('너무 낮아요! ⬆️', 'too-low');
        }
    }

    updateDisplay();
    guessInput.value = '';
    guessInput.focus();
}

// Handle win
function handleWin() {
    gameActive = false;
    guessInput.disabled = true;
    submitBtn.disabled = true;

    showHint('정답입니다! 🎉', 'correct');

    const score = maxAttempts - attemptsLeft;
    updateBestScoreIfNeeded(score);

    setTimeout(() => {
        showModal(
            '🎉 축하합니다!',
            `${score}번 만에 숫자 ${targetNumber}을(를) 맞췄어요!`
        );
    }, 500);
}

// Handle lose
function handleLose() {
    gameActive = false;
    guessInput.disabled = true;
    submitBtn.disabled = true;

    showHint(`정답은 ${targetNumber}이었습니다`, 'neutral');

    setTimeout(() => {
        showModal(
            '😢 아쉽네요',
            `정답은 ${targetNumber}이었습니다. 다시 도전해보세요!`
        );
    }, 500);
}

// Show hint
function showHint(message, type = 'neutral') {
    hintDisplay.textContent = message;
    hintDisplay.className = 'hint';

    if (type !== 'neutral') {
        hintDisplay.classList.add(type);
    }
}

// Clear hint
function clearHint() {
    showHint('숫자를 입력하세요', 'neutral');
}

// Add to history
function addToHistory(guess) {
    const li = document.createElement('li');
    li.textContent = guess;
    li.style.animation = 'slideUp 0.3s ease';
    historyList.appendChild(li);
}

// Clear history
function clearHistory() {
    historyList.innerHTML = '';
}

// Show modal
function showModal(title, message) {
    modalTitle.textContent = title;
    modalMessage.textContent = message;
    modal.classList.add('show');
    modalClose.focus();
}

// Hide modal
function hideModal() {
    modal.classList.remove('show');
}

// Best score management
function getBestScore() {
    const score = localStorage.getItem('numberGuess_bestScore');
    return score ? parseInt(score) : null;
}

function updateBestScoreIfNeeded(score) {
    const bestScore = getBestScore();

    if (bestScore === null || score < bestScore) {
        localStorage.setItem('numberGuess_bestScore', score.toString());
        updateBestScore();
    }
}

function updateBestScore() {
    const bestScore = getBestScore();
    bestScoreDisplay.textContent = bestScore !== null ? bestScore : '-';
}

// Theme management
function initTheme() {
    const savedTheme = localStorage.getItem('numberGuess_theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
}

function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'light' ? 'dark' : 'light';

    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('numberGuess_theme', newTheme);
}

// Event listeners
submitBtn.addEventListener('click', handleGuess);

guessInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        handleGuess();
    }
});

resetBtn.addEventListener('click', initGame);

modalClose.addEventListener('click', () => {
    hideModal();
    initGame();
});

modal.addEventListener('click', (e) => {
    if (e.target === modal) {
        hideModal();
        initGame();
    }
});

themeToggle.addEventListener('click', toggleTheme);

// Keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // ESC to close modal
    if (e.key === 'Escape' && modal.classList.contains('show')) {
        hideModal();
        initGame();
    }

    // R to reset game (when modal is not open)
    if (e.key === 'r' && !modal.classList.contains('show') && e.target !== guessInput) {
        initGame();
    }
});

// Initialize on load
initTheme();
initGame();
