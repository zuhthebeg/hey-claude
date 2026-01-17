// Game state
class NumberGuessGame {
  constructor() {
    this.targetNumber = this.generateRandomNumber();
    this.attempts = 0;
    this.history = [];
    this.bestScore = this.loadBestScore();
    this.isGameOver = false;
  }

  generateRandomNumber() {
    return Math.floor(Math.random() * 100) + 1;
  }

  loadBestScore() {
    const saved = localStorage.getItem('number-guess-best-score');
    return saved ? parseInt(saved, 10) : null;
  }

  saveBestScore(score) {
    if (this.bestScore === null || score < this.bestScore) {
      this.bestScore = score;
      localStorage.setItem('number-guess-best-score', score.toString());
    }
  }

  makeGuess(number) {
    if (this.isGameOver) return null;

    this.attempts++;

    const result = {
      number,
      attempts: this.attempts,
      status: number === this.targetNumber ? 'correct' : number > this.targetNumber ? 'high' : 'low'
    };

    this.history.unshift(result);

    if (result.status === 'correct') {
      this.isGameOver = true;
      this.saveBestScore(this.attempts);
    }

    return result;
  }

  reset() {
    this.targetNumber = this.generateRandomNumber();
    this.attempts = 0;
    this.history = [];
    this.isGameOver = false;
  }
}

// UI Controller
class UIController {
  constructor() {
    this.elements = {
      guessInput: document.getElementById('guess-input'),
      submitBtn: document.getElementById('submit-btn'),
      restartBtn: document.getElementById('restart-btn'),
      attemptsDisplay: document.getElementById('attempts'),
      bestScoreDisplay: document.getElementById('best-score'),
      hintArea: document.getElementById('hint-area'),
      historyList: document.getElementById('history-list'),
      winModal: document.getElementById('win-modal'),
      modalMessage: document.getElementById('modal-message'),
      modalClose: document.getElementById('modal-close'),
      themeToggle: document.getElementById('theme-toggle')
    };
  }

  updateAttempts(attempts) {
    this.elements.attemptsDisplay.textContent = attempts;
  }

  updateBestScore(score) {
    this.elements.bestScoreDisplay.textContent = score !== null ? score : '-';
  }

  showHint(message, type = 'default') {
    const hintText = this.elements.hintArea.querySelector('.hint-text');
    hintText.textContent = message;

    this.elements.hintArea.className = 'hint-area';
    if (type !== 'default') {
      this.elements.hintArea.classList.add(type);
    }
  }

  addHistoryItem(result) {
    if (this.elements.historyList.querySelector('.empty-message')) {
      this.elements.historyList.innerHTML = '';
    }

    const item = document.createElement('div');
    item.className = 'history-item';

    const numberSpan = document.createElement('span');
    numberSpan.className = 'history-number';
    numberSpan.textContent = result.number;

    const resultSpan = document.createElement('span');
    resultSpan.className = `history-result ${result.status}`;
    resultSpan.textContent = result.status === 'high' ? '너무 높아요 ⬇️' : result.status === 'low' ? '너무 낮아요 ⬆️' : '정답! 🎉';

    item.appendChild(numberSpan);
    item.appendChild(resultSpan);

    this.elements.historyList.insertBefore(item, this.elements.historyList.firstChild);
  }

  clearHistory() {
    this.elements.historyList.innerHTML = '<p class="empty-message">아직 시도한 기록이 없습니다</p>';
  }

  showWinModal(attempts, isNewBest) {
    let message = `${attempts}번 만에 정답을 맞추셨습니다!`;
    if (isNewBest) {
      message += '\n🏆 새로운 최고 기록입니다!';
    }
    this.elements.modalMessage.textContent = message;
    this.elements.winModal.classList.add('active');
  }

  hideWinModal() {
    this.elements.winModal.classList.remove('active');
  }

  getInputValue() {
    return parseInt(this.elements.guessInput.value, 10);
  }

  clearInput() {
    this.elements.guessInput.value = '';
  }

  focusInput() {
    this.elements.guessInput.focus();
  }

  disableInput() {
    this.elements.guessInput.disabled = true;
    this.elements.submitBtn.disabled = true;
  }

  enableInput() {
    this.elements.guessInput.disabled = false;
    this.elements.submitBtn.disabled = false;
  }
}

// Theme Controller
class ThemeController {
  constructor() {
    this.themeToggle = document.getElementById('theme-toggle');
    this.currentTheme = this.loadTheme();
    this.applyTheme(this.currentTheme);
  }

  loadTheme() {
    const saved = localStorage.getItem('number-guess-theme');
    if (saved) return saved;

    // Check system preference
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    const icon = this.themeToggle.querySelector('.icon');
    icon.textContent = theme === 'dark' ? '☀️' : '🌙';
    localStorage.setItem('number-guess-theme', theme);
  }

  toggle() {
    this.currentTheme = this.currentTheme === 'dark' ? 'light' : 'dark';
    this.applyTheme(this.currentTheme);
  }
}

// Main App Controller
class App {
  constructor() {
    this.game = new NumberGuessGame();
    this.ui = new UIController();
    this.theme = new ThemeController();
    this.init();
  }

  init() {
    this.ui.updateBestScore(this.game.bestScore);
    this.bindEvents();
    this.ui.focusInput();
  }

  bindEvents() {
    // Submit guess
    this.ui.elements.submitBtn.addEventListener('click', () => this.handleGuess());
    this.ui.elements.guessInput.addEventListener('keypress', (e) => {
      if (e.key === 'Enter') this.handleGuess();
    });

    // Restart game
    this.ui.elements.restartBtn.addEventListener('click', () => this.restartGame());
    this.ui.elements.modalClose.addEventListener('click', () => {
      this.ui.hideWinModal();
      this.restartGame();
    });

    // Theme toggle
    this.ui.elements.themeToggle.addEventListener('click', () => this.theme.toggle());

    // Close modal on outside click
    this.ui.elements.winModal.addEventListener('click', (e) => {
      if (e.target === this.ui.elements.winModal) {
        this.ui.hideWinModal();
        this.restartGame();
      }
    });
  }

  handleGuess() {
    const guess = this.ui.getInputValue();

    // Validation
    if (isNaN(guess)) {
      this.ui.showHint('숫자를 입력해주세요', 'warning');
      this.ui.focusInput();
      return;
    }

    if (guess < 1 || guess > 100) {
      this.ui.showHint('1부터 100 사이의 숫자를 입력해주세요', 'warning');
      this.ui.focusInput();
      return;
    }

    // Check if already guessed
    if (this.game.history.some(item => item.number === guess)) {
      this.ui.showHint('이미 시도한 숫자입니다', 'warning');
      this.ui.focusInput();
      return;
    }

    // Make guess
    const result = this.game.makeGuess(guess);
    this.ui.updateAttempts(this.game.attempts);
    this.ui.addHistoryItem(result);
    this.ui.clearInput();

    // Show feedback
    if (result.status === 'correct') {
      this.ui.showHint('🎉 정답입니다!', 'success');
      this.ui.disableInput();

      const isNewBest = this.game.bestScore === this.game.attempts;
      this.ui.updateBestScore(this.game.bestScore);

      setTimeout(() => {
        this.ui.showWinModal(this.game.attempts, isNewBest);
      }, 500);
    } else if (result.status === 'high') {
      const diff = guess - this.game.targetNumber;
      if (diff <= 5) {
        this.ui.showHint('너무 높아요! 조금만 더 낮춰보세요 🔥', 'danger');
      } else if (diff <= 10) {
        this.ui.showHint('높아요! 좀 더 낮춰보세요', 'danger');
      } else {
        this.ui.showHint('많이 높아요! 더 낮춰보세요', 'danger');
      }
      this.ui.focusInput();
    } else {
      const diff = this.game.targetNumber - guess;
      if (diff <= 5) {
        this.ui.showHint('너무 낮아요! 조금만 더 높여보세요 🔥', 'danger');
      } else if (diff <= 10) {
        this.ui.showHint('낮아요! 좀 더 높여보세요', 'danger');
      } else {
        this.ui.showHint('많이 낮아요! 더 높여보세요', 'danger');
      }
      this.ui.focusInput();
    }
  }

  restartGame() {
    this.game.reset();
    this.ui.updateAttempts(0);
    this.ui.clearHistory();
    this.ui.showHint('숫자를 입력하고 확인 버튼을 눌러주세요', 'default');
    this.ui.enableInput();
    this.ui.clearInput();
    this.ui.focusInput();
  }
}

// Initialize app when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => new App());
} else {
  new App();
}
