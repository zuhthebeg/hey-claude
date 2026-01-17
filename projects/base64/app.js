// Theme Management
class ThemeManager {
    constructor() {
        this.theme = localStorage.getItem('theme') || 'light';
        this.toggle = document.getElementById('theme-toggle');
        this.init();
    }

    init() {
        this.applyTheme();
        this.toggle.addEventListener('click', () => this.toggleTheme());
    }

    applyTheme() {
        document.documentElement.setAttribute('data-theme', this.theme);
        this.toggle.textContent = this.theme === 'dark' ? '☀️' : '🌙';
    }

    toggleTheme() {
        this.theme = this.theme === 'dark' ? 'light' : 'dark';
        localStorage.setItem('theme', this.theme);
        this.applyTheme();
    }
}

// Alert System
class AlertManager {
    constructor() {
        this.alert = document.getElementById('alert');
        this.timeout = null;
    }

    show(message, type = 'info', duration = 3000) {
        clearTimeout(this.timeout);

        this.alert.textContent = message;
        this.alert.className = `alert ${type} show`;

        if (duration > 0) {
            this.timeout = setTimeout(() => this.hide(), duration);
        }
    }

    hide() {
        this.alert.classList.remove('show');
    }
}

// Base64 Converter
class Base64Converter {
    static encode(text) {
        try {
            // UTF-8 인코딩을 위해 encodeURIComponent 사용
            const utf8Bytes = encodeURIComponent(text).replace(/%([0-9A-F]{2})/g, (match, p1) => {
                return String.fromCharCode(parseInt(p1, 16));
            });
            return btoa(utf8Bytes);
        } catch (error) {
            throw new Error('인코딩 실패: 유효하지 않은 입력');
        }
    }

    static decode(base64String) {
        try {
            // Base64 문자열 정리 (공백, 줄바꿈 제거)
            const cleaned = base64String.replace(/\s/g, '');
            const decoded = atob(cleaned);

            // UTF-8 디코딩
            const utf8Text = decoded.split('').map(char => {
                return '%' + ('00' + char.charCodeAt(0).toString(16)).slice(-2);
            }).join('');

            return decodeURIComponent(utf8Text);
        } catch (error) {
            throw new Error('디코딩 실패: 유효하지 않은 Base64 문자열');
        }
    }

    static encodeFile(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = () => {
                try {
                    const base64 = reader.result.split(',')[1];
                    resolve(base64);
                } catch (error) {
                    reject(new Error('파일 인코딩 실패'));
                }
            };
            reader.onerror = () => reject(new Error('파일 읽기 실패'));
            reader.readAsDataURL(file);
        });
    }

    static decodeToFile(base64String, filename = 'decoded_file') {
        try {
            // Base64 문자열 정리
            const cleaned = base64String.replace(/\s/g, '');

            // Base64를 바이너리로 변환
            const binaryString = atob(cleaned);
            const bytes = new Uint8Array(binaryString.length);

            for (let i = 0; i < binaryString.length; i++) {
                bytes[i] = binaryString.charCodeAt(i);
            }

            const blob = new Blob([bytes]);
            return { blob, filename };
        } catch (error) {
            throw new Error('파일 디코딩 실패: 유효하지 않은 Base64 문자열');
        }
    }
}

// Text Mode Handler
class TextModeHandler {
    constructor(alertManager) {
        this.alert = alertManager;
        this.inputText = document.getElementById('input-text');
        this.outputText = document.getElementById('output-text');
        this.encodeBtn = document.getElementById('encode-btn');
        this.decodeBtn = document.getElementById('decode-btn');
        this.clearBtn = document.getElementById('clear-btn');
        this.copyBtn = document.getElementById('copy-btn');

        this.init();
    }

    init() {
        this.encodeBtn.addEventListener('click', () => this.encode());
        this.decodeBtn.addEventListener('click', () => this.decode());
        this.clearBtn.addEventListener('click', () => this.clear());
        this.copyBtn.addEventListener('click', () => this.copy());

        // 키보드 단축키
        this.inputText.addEventListener('keydown', (e) => {
            if (e.ctrlKey && e.key === 'Enter') {
                e.preventDefault();
                if (e.shiftKey) {
                    this.decode();
                } else {
                    this.encode();
                }
            }
        });
    }

    encode() {
        const input = this.inputText.value.trim();

        if (!input) {
            this.alert.show('입력 텍스트를 입력하세요', 'error');
            return;
        }

        try {
            const encoded = Base64Converter.encode(input);
            this.outputText.value = encoded;
            this.alert.show('✅ 인코딩 완료!', 'success');
        } catch (error) {
            this.alert.show(error.message, 'error');
        }
    }

    decode() {
        const input = this.inputText.value.trim();

        if (!input) {
            this.alert.show('Base64 문자열을 입력하세요', 'error');
            return;
        }

        try {
            const decoded = Base64Converter.decode(input);
            this.outputText.value = decoded;
            this.alert.show('✅ 디코딩 완료!', 'success');
        } catch (error) {
            this.alert.show(error.message, 'error');
        }
    }

    clear() {
        this.inputText.value = '';
        this.outputText.value = '';
        this.alert.show('🗑️ 초기화 완료', 'info', 2000);
    }

    async copy() {
        const text = this.outputText.value;

        if (!text) {
            this.alert.show('복사할 내용이 없습니다', 'error');
            return;
        }

        try {
            await navigator.clipboard.writeText(text);
            this.alert.show('📋 클립보드에 복사됨!', 'success', 2000);
        } catch (error) {
            this.alert.show('복사 실패', 'error');
        }
    }
}

// File Mode Handler
class FileModeHandler {
    constructor(alertManager) {
        this.alert = alertManager;
        this.fileInput = document.getElementById('file-input');
        this.fileLabel = document.querySelector('.file-label');
        this.fileName = document.getElementById('file-name');
        this.fileOutput = document.getElementById('file-output');
        this.encodeFileBtn = document.getElementById('encode-file-btn');
        this.decodeFileBtn = document.getElementById('decode-file-btn');
        this.copyFileBtn = document.getElementById('copy-file-btn');
        this.downloadBtn = document.getElementById('download-btn');
        this.wrapper = document.querySelector('.file-input-wrapper');

        this.currentFile = null;
        this.decodedBlob = null;

        this.init();
    }

    init() {
        this.fileInput.addEventListener('change', (e) => this.handleFileSelect(e));
        this.encodeFileBtn.addEventListener('click', () => this.encodeFile());
        this.decodeFileBtn.addEventListener('click', () => this.decodeFile());
        this.copyFileBtn.addEventListener('click', () => this.copy());
        this.downloadBtn.addEventListener('click', () => this.download());

        // 드래그 앤 드롭
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            this.wrapper.addEventListener(eventName, this.preventDefaults, false);
        });

        ['dragenter', 'dragover'].forEach(eventName => {
            this.wrapper.addEventListener(eventName, () => {
                this.wrapper.classList.add('drag-over');
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            this.wrapper.addEventListener(eventName, () => {
                this.wrapper.classList.remove('drag-over');
            }, false);
        });

        this.wrapper.addEventListener('drop', (e) => this.handleDrop(e), false);
    }

    preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;

        if (files.length > 0) {
            this.fileInput.files = files;
            this.handleFileSelect({ target: this.fileInput });
        }
    }

    handleFileSelect(e) {
        const file = e.target.files[0];

        if (!file) return;

        this.currentFile = file;
        this.fileName.textContent = `📄 ${file.name} (${this.formatFileSize(file.size)})`;
        this.encodeFileBtn.disabled = false;
        this.decodeFileBtn.disabled = false;
        this.fileOutput.value = '';
        this.downloadBtn.style.display = 'none';
        this.decodedBlob = null;
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
    }

    async encodeFile() {
        if (!this.currentFile) {
            this.alert.show('파일을 선택하세요', 'error');
            return;
        }

        try {
            this.encodeFileBtn.disabled = true;
            this.encodeFileBtn.textContent = '⏳ 인코딩 중...';

            const base64 = await Base64Converter.encodeFile(this.currentFile);
            this.fileOutput.value = base64;
            this.downloadBtn.style.display = 'none';
            this.decodedBlob = null;

            this.alert.show('✅ 파일 인코딩 완료!', 'success');
        } catch (error) {
            this.alert.show(error.message, 'error');
        } finally {
            this.encodeFileBtn.disabled = false;
            this.encodeFileBtn.textContent = '⬇️ 인코딩';
        }
    }

    async decodeFile() {
        const base64String = this.fileOutput.value.trim();

        if (!base64String) {
            this.alert.show('Base64 문자열을 출력 영역에 붙여넣으세요', 'error');
            return;
        }

        try {
            this.decodeFileBtn.disabled = true;
            this.decodeFileBtn.textContent = '⏳ 디코딩 중...';

            const originalFilename = this.currentFile ? this.currentFile.name : 'decoded_file';
            const { blob, filename } = Base64Converter.decodeToFile(base64String, originalFilename);

            this.decodedBlob = blob;
            this.fileOutput.value = `✅ 디코딩 완료!\n파일 크기: ${this.formatFileSize(blob.size)}\n\n다운로드 버튼을 클릭하여 파일을 저장하세요.`;
            this.downloadBtn.style.display = 'inline-block';

            this.alert.show('✅ 파일 디코딩 완료! 다운로드 버튼을 클릭하세요', 'success');
        } catch (error) {
            this.alert.show(error.message, 'error');
        } finally {
            this.decodeFileBtn.disabled = false;
            this.decodeFileBtn.textContent = '⬆️ 디코딩';
        }
    }

    async copy() {
        const text = this.fileOutput.value;

        if (!text || text.startsWith('✅')) {
            this.alert.show('복사할 Base64 문자열이 없습니다', 'error');
            return;
        }

        try {
            await navigator.clipboard.writeText(text);
            this.alert.show('📋 클립보드에 복사됨!', 'success', 2000);
        } catch (error) {
            this.alert.show('복사 실패', 'error');
        }
    }

    download() {
        if (!this.decodedBlob) {
            this.alert.show('다운로드할 파일이 없습니다', 'error');
            return;
        }

        const url = URL.createObjectURL(this.decodedBlob);
        const a = document.createElement('a');
        a.href = url;
        a.download = this.currentFile ? this.currentFile.name : 'decoded_file';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        this.alert.show('💾 파일 다운로드 시작!', 'success', 2000);
    }
}

// Mode Switcher
class ModeSwitcher {
    constructor() {
        this.modeBtns = document.querySelectorAll('.mode-btn');
        this.panels = document.querySelectorAll('.panel');

        this.init();
    }

    init() {
        this.modeBtns.forEach(btn => {
            btn.addEventListener('click', () => this.switchMode(btn));
        });
    }

    switchMode(selectedBtn) {
        const mode = selectedBtn.dataset.mode;

        // 버튼 상태 업데이트
        this.modeBtns.forEach(btn => {
            btn.classList.remove('active');
            btn.setAttribute('aria-selected', 'false');
        });
        selectedBtn.classList.add('active');
        selectedBtn.setAttribute('aria-selected', 'true');

        // 패널 전환
        this.panels.forEach(panel => {
            panel.classList.remove('active');
            panel.hidden = true;
        });

        const targetPanel = document.getElementById(`${mode}-panel`);
        targetPanel.classList.add('active');
        targetPanel.hidden = false;
    }
}

// Application Initialization
document.addEventListener('DOMContentLoaded', () => {
    const alertManager = new AlertManager();
    const themeManager = new ThemeManager();
    const modeSwitcher = new ModeSwitcher();
    const textModeHandler = new TextModeHandler(alertManager);
    const fileModeHandler = new FileModeHandler(alertManager);

    // 환영 메시지
    console.log('%c🔐 Base64 인코더/디코더', 'font-size: 20px; font-weight: bold; color: #0d6efd;');
    console.log('%ctool.cocy.io', 'font-size: 14px; color: #6c757d;');
});
