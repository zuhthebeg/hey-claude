class NumberGuessGame {
  constructor() {
    this.targetNumber = 0;
    this.attempts = 10;
    this.maxAttempts = 10;
    this.guessHistory = [];
    this.bestScore = this.loadBestScore();

    this.initElements();
    this.initEventListeners();
    this.initTheme();
    this.startNewGame();
  }

  initElements() {
    this.elements = {
      guessInput: document.getElementById('guess-input'),
      guessBtn: document.getElementById('guess-btn'),
      newGameBtn: document.getElementById('new-game-btn'),
      themeToggle: document.getElementById('theme-toggle'),
      hintBox: document.getElementById('hint-box'),
      attemptsDisplay: document.getElementById('attempts'),
      bestScoreDisplay: document.getElementById('best-score'),
      historyList: document.getElementById('history-list'),
      modal: document.getElementById('win-modal'),
      modalMessage: document.getElementById('modal-message'),
      modalCloseBtn: document.getElementById('modal-close-btn')
    };
  }

  initEventListeners() {
    this.elements.guessBtn.addEventListener('click', () => this.handleGuess());
    this.elements.guessInput.addEventListener('keypress', (e) => {
      if (e.key === 'Enter') this.handleGuess();
    });
    this.elements.newGameBtn.addEventListener('click', () => this.startNewGame());
    this.elements.themeToggle.addEventListener('click', () => this.toggleTheme());
    this.elements.modalCloseBtn.addEventListener('click', () => this.closeModal());

    // Input validation
    this.elements.guessInput.addEventListener('input', (e) => {
      const value = parseInt(e.target.value);
      if (value < 1) e.target.value = 1;
      if (value > 100) e.target.value = 100;
    });
  }

  initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    this.updateThemeIcon(savedTheme);
  }

  toggleTheme() {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'light' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    this.updateThemeIcon(newTheme);
  }

  updateThemeIcon(theme) {
    this.elements.themeToggle.textContent = theme === 'light' ? '🌙' : '☀️';
  }

  startNewGame() {
    this.targetNumber = Math.floor(Math.random() * 100) + 1;
    this.attempts = this.maxAttempts;
    this.guessHistory = [];

    this.updateDisplay();
    this.elements.guessInput.value = '';
    this.elements.guessInput.disabled = false;
    this.elements.guessBtn.disabled = false;
    this.elements.guessInput.focus();
    this.elements.historyList.innerHTML = '';

    this.updateHint('게임을 시작하세요!', 'default');
    this.closeModal();
  }

  handleGuess() {
    const guess = parseInt(this.elements.guessInput.value);

    if (isNaN(guess) || guess < 1 || guess > 100) {
      this.updateHint('1부터 100까지의 숫자를 입력하세요!', 'warning');
      return;
    }

    if (this.guessHistory.includes(guess)) {
      this.updateHint('이미 시도한 숫자입니다!', 'warning');
      return;
    }

    this.attempts--;
    this.guessHistory.push(guess);
    this.addHistoryItem(guess);

    if (guess === this.targetNumber) {
      this.handleWin();
    } else if (this.attempts === 0) {
      this.handleLose();
    } else {
      this.provideHint(guess);
    }

    this.updateDisplay();
    this.elements.guessInput.value = '';
    this.elements.guessInput.focus();
  }

  provideHint(guess) {
    const difference = Math.abs(guess - this.targetNumber);
    let hint = '';
    let hintType = 'default';

    if (difference <= 5) {
      hint = '🔥 매우 가까워요!';
      hintType = 'warning';
    } else if (difference <= 10) {
      hint = '😊 가까워요!';
      hintType = 'warning';
    } else if (guess > this.targetNumber) {
      hint = '⬇️ 너무 높아요!';
      hintType = 'danger';
    } else {
      hint = '⬆️ 너무 낮아요!';
      hintType = 'danger';
    }

    if (this.attempts <= 3) {
      hint += ` (남은 시도: ${this.attempts}번)`;
    }

    this.updateHint(hint, hintType);
  }

  handleWin() {
    const usedAttempts = this.maxAttempts - this.attempts;
    this.updateHint(`🎉 정답입니다! (${usedAttempts}번 만에 성공)`, 'success');
    this.updateBestScore(usedAttempts);
    this.disableInput();

    setTimeout(() => {
      this.elements.modalMessage.textContent =
        `${usedAttempts}번 만에 숫자 ${this.targetNumber}를 맞추셨습니다!`;
      this.showModal();
    }, 1000);
  }

  handleLose() {
    this.updateHint(`😢 실패! 정답은 ${this.targetNumber}였습니다.`, 'danger');
    this.disableInput();

    setTimeout(() => {
      this.elements.modalMessage.textContent =
        `아쉽네요! 정답은 ${this.targetNumber}였습니다. 다시 도전해보세요!`;
      this.showModal();
    }, 1000);
  }

  addHistoryItem(guess) {
    const item = document.createElement('div');
    item.className = 'history-item';
    item.textContent = guess;

    if (guess > this.targetNumber) {
      item.classList.add('high');
      item.textContent += ' ⬇️';
    } else {
      item.classList.add('low');
      item.textContent += ' ⬆️';
    }

    this.elements.historyList.insertBefore(item, this.elements.historyList.firstChild);
  }

  updateDisplay() {
    this.elements.attemptsDisplay.textContent = this.attempts;
    this.elements.bestScoreDisplay.textContent = this.bestScore || '-';
  }

  updateHint(message, type = 'default') {
    this.elements.hintBox.textContent = message;
    this.elements.hintBox.className = 'hint-box';
    if (type !== 'default') {
      this.elements.hintBox.classList.add(type);
    }
  }

  disableInput() {
    this.elements.guessInput.disabled = true;
    this.elements.guessBtn.disabled = true;
  }

  updateBestScore(score) {
    if (!this.bestScore || score < this.bestScore) {
      this.bestScore = score;
      localStorage.setItem('numberGuessBestScore', score);
      this.updateDisplay();
    }
  }

  loadBestScore() {
    return parseInt(localStorage.getItem('numberGuessBestScore')) || null;
  }

  showModal() {
    this.elements.modal.classList.add('show');
    this.elements.modal.setAttribute('aria-hidden', 'false');
    this.elements.modalCloseBtn.focus();
  }

  closeModal() {
    this.elements.modal.classList.remove('show');
    this.elements.modal.setAttribute('aria-hidden', 'true');
  }
}

// Initialize game when DOM is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => new NumberGuessGame());
} else {
  new NumberGuessGame();
}
