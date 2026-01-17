// DOM Elements - Text Mode
const plainText = document.getElementById('plainText');
const base64Text = document.getElementById('base64Text');
const encodeBtn = document.getElementById('encodeBtn');
const decodeBtn = document.getElementById('decodeBtn');
const clearPlain = document.getElementById('clearPlain');
const clearBase64 = document.getElementById('clearBase64');
const copyPlain = document.getElementById('copyPlain');
const copyBase64 = document.getElementById('copyBase64');
const swapBtn = document.getElementById('swapBtn');
const themeToggle = document.getElementById('themeToggle');
const notification = document.getElementById('notification');
const plainCount = document.getElementById('plainCount');
const base64Count = document.getElementById('base64Count');

// DOM Elements - File Mode
const fileInput = document.getElementById('fileInput');
const dropZone = document.getElementById('dropZone');
const fileInfo = document.getElementById('fileInfo');
const removeFileBtn = document.getElementById('removeFileBtn');
const encodeFileBtn = document.getElementById('encodeFileBtn');
const decodeFileBtn = document.getElementById('decodeFileBtn');
const fileOutput = document.getElementById('fileOutput');
const fileOutputGroup = document.getElementById('fileOutputGroup');
const copyFileOutput = document.getElementById('copyFileOutput');
const downloadFileOutput = document.getElementById('downloadFileOutput');
const fileNotification = document.getElementById('fileNotification');
const fileOutputCount = document.getElementById('fileOutputCount');

// DOM Elements - Tabs
const tabs = document.querySelectorAll('.tab');
const tabContents = document.querySelectorAll('.tab-content');

// State
let currentFile = null;
const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB

// Theme Management
function initTheme() {
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);
}

function updateThemeIcon(theme) {
    themeToggle.querySelector('.icon').textContent = theme === 'dark' ? '☀️' : '🌙';
}

themeToggle.addEventListener('click', () => {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
});

// Tab Management
tabs.forEach(tab => {
    tab.addEventListener('click', () => {
        const targetTab = tab.dataset.tab;

        tabs.forEach(t => {
            t.classList.remove('active');
            t.setAttribute('aria-selected', 'false');
        });

        tab.classList.add('active');
        tab.setAttribute('aria-selected', 'true');

        tabContents.forEach(content => {
            content.classList.remove('active');
            content.hidden = true;
        });

        const targetContent = document.getElementById(`${targetTab}Mode`);
        targetContent.classList.add('active');
        targetContent.hidden = false;
    });
});

// Character Counter
function updateCharCount(textarea, countElement) {
    const count = textarea.value.length;
    countElement.textContent = `${count} character${count !== 1 ? 's' : ''}`;
}

plainText.addEventListener('input', () => {
    updateCharCount(plainText, plainCount);
    if (plainText.value) {
        autoEncode();
    }
});

base64Text.addEventListener('input', () => {
    updateCharCount(base64Text, base64Count);
    if (base64Text.value) {
        autoDecode();
    }
});

fileOutput.addEventListener('input', () => {
    updateCharCount(fileOutput, fileOutputCount);
});

// Notification System
function showNotification(message, isError = false, targetNotification = notification) {
    targetNotification.textContent = message;
    targetNotification.classList.toggle('error', isError);
    targetNotification.classList.add('show');

    setTimeout(() => {
        targetNotification.classList.remove('show');
    }, 3000);
}

// Base64 Encoding/Decoding for Text
function encode() {
    const text = plainText.value.trim();

    if (!text) {
        showNotification('텍스트를 입력해주세요', true);
        return;
    }

    try {
        const encoded = btoa(unescape(encodeURIComponent(text)));
        base64Text.value = encoded;
        updateCharCount(base64Text, base64Count);
        showNotification('인코딩 완료!');
    } catch (error) {
        showNotification('인코딩 중 오류가 발생했습니다', true);
        console.error(error);
    }
}

function decode() {
    const text = base64Text.value.trim();

    if (!text) {
        showNotification('Base64 텍스트를 입력해주세요', true);
        return;
    }

    try {
        const decoded = decodeURIComponent(escape(atob(text)));
        plainText.value = decoded;
        updateCharCount(plainText, plainCount);
        showNotification('디코딩 완료!');
    } catch (error) {
        showNotification('유효하지 않은 Base64 형식입니다', true);
        console.error(error);
    }
}

// Auto Encode/Decode
let encodeTimeout;
function autoEncode() {
    clearTimeout(encodeTimeout);
    encodeTimeout = setTimeout(() => {
        if (plainText.value.trim()) {
            try {
                const encoded = btoa(unescape(encodeURIComponent(plainText.value)));
                base64Text.value = encoded;
                updateCharCount(base64Text, base64Count);
            } catch (error) {
                console.error('Auto-encode error:', error);
            }
        }
    }, 300);
}

let decodeTimeout;
function autoDecode() {
    clearTimeout(decodeTimeout);
    decodeTimeout = setTimeout(() => {
        if (base64Text.value.trim()) {
            try {
                const decoded = decodeURIComponent(escape(atob(base64Text.value)));
                plainText.value = decoded;
                updateCharCount(plainText, plainCount);
            } catch (error) {
                // Silent fail for auto-decode
            }
        }
    }, 300);
}

// Copy to Clipboard
async function copyToClipboard(text, targetNotification = notification) {
    if (!text) {
        showNotification('복사할 내용이 없습니다', true, targetNotification);
        return;
    }

    try {
        await navigator.clipboard.writeText(text);
        showNotification('클립보드에 복사되었습니다!', false, targetNotification);
    } catch (error) {
        // Fallback for older browsers
        const textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.select();

        try {
            document.execCommand('copy');
            showNotification('클립보드에 복사되었습니다!', false, targetNotification);
        } catch (err) {
            showNotification('복사에 실패했습니다', true, targetNotification);
        }

        document.body.removeChild(textarea);
    }
}

// Swap Text Areas
function swap() {
    const temp = plainText.value;
    plainText.value = base64Text.value;
    base64Text.value = temp;

    updateCharCount(plainText, plainCount);
    updateCharCount(base64Text, base64Count);

    showNotification('입력이 교환되었습니다');
}

// Clear Functions
function clearPlainText() {
    plainText.value = '';
    updateCharCount(plainText, plainCount);
    showNotification('일반 텍스트가 삭제되었습니다');
}

function clearBase64Text() {
    base64Text.value = '';
    updateCharCount(base64Text, base64Count);
    showNotification('Base64 텍스트가 삭제되었습니다');
}

// File Upload Handling
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function handleFileSelect(file) {
    if (!file) return;

    if (file.size > MAX_FILE_SIZE) {
        showNotification('파일 크기가 10MB를 초과합니다', true, fileNotification);
        return;
    }

    currentFile = file;

    // Show file info
    fileInfo.querySelector('.file-name').textContent = file.name;
    fileInfo.querySelector('.file-size').textContent = formatFileSize(file.size);
    fileInfo.hidden = false;

    // Enable encode button
    encodeFileBtn.disabled = false;

    // Hide output
    fileOutputGroup.hidden = true;
    fileOutput.value = '';

    showNotification('파일이 선택되었습니다', false, fileNotification);
}

fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    handleFileSelect(file);
});

// Drag and Drop
dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('drag-over');
});

dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('drag-over');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('drag-over');

    const file = e.dataTransfer.files[0];
    if (file) {
        fileInput.files = e.dataTransfer.files;
        handleFileSelect(file);
    }
});

// Remove File
removeFileBtn.addEventListener('click', () => {
    currentFile = null;
    fileInput.value = '';
    fileInfo.hidden = true;
    encodeFileBtn.disabled = true;
    fileOutputGroup.hidden = true;
    fileOutput.value = '';
    showNotification('파일이 제거되었습니다', false, fileNotification);
});

// Encode File to Base64
encodeFileBtn.addEventListener('click', () => {
    if (!currentFile) return;

    const reader = new FileReader();

    reader.onload = (e) => {
        try {
            const base64 = e.target.result.split(',')[1];
            fileOutput.value = base64;
            updateCharCount(fileOutput, fileOutputCount);
            fileOutputGroup.hidden = false;
            showNotification('파일이 Base64로 인코딩되었습니다!', false, fileNotification);
        } catch (error) {
            showNotification('파일 인코딩 중 오류가 발생했습니다', true, fileNotification);
            console.error(error);
        }
    };

    reader.onerror = () => {
        showNotification('파일을 읽을 수 없습니다', true, fileNotification);
    };

    reader.readAsDataURL(currentFile);
});

// Decode Base64 to File
decodeFileBtn.addEventListener('click', () => {
    const base64Input = prompt('Base64 인코딩된 텍스트를 붙여넣으세요:');

    if (!base64Input || !base64Input.trim()) {
        showNotification('Base64 텍스트를 입력해주세요', true, fileNotification);
        return;
    }

    try {
        // Remove whitespace and newlines
        const base64Clean = base64Input.replace(/\s/g, '');

        // Try to decode
        const binaryString = atob(base64Clean);
        const bytes = new Uint8Array(binaryString.length);

        for (let i = 0; i < binaryString.length; i++) {
            bytes[i] = binaryString.charCodeAt(i);
        }

        // Create blob and download
        const blob = new Blob([bytes]);
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'decoded_file';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        showNotification('Base64가 디코딩되어 다운로드되었습니다!', false, fileNotification);
    } catch (error) {
        showNotification('유효하지 않은 Base64 형식입니다', true, fileNotification);
        console.error(error);
    }
});

// Copy File Output
copyFileOutput.addEventListener('click', () => {
    copyToClipboard(fileOutput.value, fileNotification);
});

// Download File Output as Text
downloadFileOutput.addEventListener('click', () => {
    if (!fileOutput.value) {
        showNotification('다운로드할 내용이 없습니다', true, fileNotification);
        return;
    }

    const blob = new Blob([fileOutput.value], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${currentFile ? currentFile.name : 'file'}_base64.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);

    showNotification('Base64 텍스트가 다운로드되었습니다!', false, fileNotification);
});

// Event Listeners - Text Mode
encodeBtn.addEventListener('click', encode);
decodeBtn.addEventListener('click', decode);
clearPlain.addEventListener('click', clearPlainText);
clearBase64.addEventListener('click', clearBase64Text);
copyPlain.addEventListener('click', () => copyToClipboard(plainText.value));
copyBase64.addEventListener('click', () => copyToClipboard(base64Text.value));
swapBtn.addEventListener('click', swap);

// Keyboard Shortcuts
plainText.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        e.preventDefault();
        encode();
    }
});

base64Text.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        e.preventDefault();
        decode();
    }
});

// Initialize
initTheme();
updateCharCount(plainText, plainCount);
updateCharCount(base64Text, base64Count);
updateCharCount(fileOutput, fileOutputCount);
