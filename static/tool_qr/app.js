// Theme Management
const themeToggle = document.getElementById('themeToggle');
const prefersDark = window.matchMedia('(prefers-color-scheme: dark)');

function initTheme() {
    const savedTheme = localStorage.getItem('theme');
    const theme = savedTheme || (prefersDark.matches ? 'dark' : 'light');
    document.documentElement.setAttribute('data-theme', theme);
}

themeToggle.addEventListener('click', () => {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
});

// Tab Management
const tabBtns = document.querySelectorAll('.tab-btn');
const generateTab = document.getElementById('generateTab');
const scanTab = document.getElementById('scanTab');

tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        const tab = btn.getAttribute('data-tab');

        tabBtns.forEach(b => {
            b.classList.remove('active');
            b.setAttribute('aria-selected', 'false');
        });
        btn.classList.add('active');
        btn.setAttribute('aria-selected', 'true');

        if (tab === 'generate') {
            generateTab.style.display = 'block';
            scanTab.style.display = 'none';
            stopScanning();
        } else {
            generateTab.style.display = 'none';
            scanTab.style.display = 'block';
        }
    });
});

// QR Code Generation
const textInput = document.getElementById('textInput');
const sizeSelect = document.getElementById('sizeSelect');
const colorPicker = document.getElementById('colorPicker');
const bgColorPicker = document.getElementById('bgColorPicker');
const generateBtn = document.getElementById('generateBtn');
const qrResult = document.getElementById('qrResult');
const qrCanvas = document.getElementById('qrCanvas');
const downloadBtn = document.getElementById('downloadBtn');
const copySvgBtn = document.getElementById('copySvgBtn');

let currentQRData = null;

generateBtn.addEventListener('click', generateQRCode);

async function generateQRCode() {
    const text = textInput.value.trim();

    if (!text) {
        alert('텍스트를 입력해주세요');
        textInput.focus();
        return;
    }

    const size = parseInt(sizeSelect.value);
    const color = colorPicker.value;
    const bgColor = bgColorPicker.value;

    try {
        await QRCode.toCanvas(qrCanvas, text, {
            width: size,
            margin: 2,
            color: {
                dark: color,
                light: bgColor
            },
            errorCorrectionLevel: 'M'
        });

        currentQRData = { text, size, color, bgColor };
        qrResult.style.display = 'block';
        qrResult.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    } catch (err) {
        console.error('QR 생성 실패:', err);
        alert('QR 코드 생성에 실패했습니다');
    }
}

downloadBtn.addEventListener('click', () => {
    if (!currentQRData) return;

    const link = document.createElement('a');
    link.download = `qrcode-${Date.now()}.png`;
    link.href = qrCanvas.toDataURL();
    link.click();
});

copySvgBtn.addEventListener('click', async () => {
    if (!currentQRData) return;

    try {
        const svgString = await QRCode.toString(currentQRData.text, {
            type: 'svg',
            width: currentQRData.size,
            margin: 2,
            color: {
                dark: currentQRData.color,
                light: currentQRData.bgColor
            }
        });

        await navigator.clipboard.writeText(svgString);

        const originalText = copySvgBtn.textContent;
        copySvgBtn.textContent = '✓ 복사됨!';
        setTimeout(() => {
            copySvgBtn.textContent = originalText;
        }, 2000);
    } catch (err) {
        console.error('SVG 복사 실패:', err);
        alert('SVG 복사에 실패했습니다');
    }
});

// QR Code Scanning
const video = document.getElementById('video');
const scanCanvas = document.getElementById('scanCanvas');
const startScanBtn = document.getElementById('startScanBtn');
const stopScanBtn = document.getElementById('stopScanBtn');
const fileInput = document.getElementById('fileInput');
const uploadArea = document.getElementById('uploadArea');
const scanResult = document.getElementById('scanResult');
const scanText = document.getElementById('scanText');
const copyResultBtn = document.getElementById('copyResultBtn');
const openLinkBtn = document.getElementById('openLinkBtn');

let stream = null;
let scanningInterval = null;

startScanBtn.addEventListener('click', startScanning);
stopScanBtn.addEventListener('click', stopScanning);
fileInput.addEventListener('change', handleFileUpload);

async function startScanning() {
    try {
        stream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'environment' }
        });

        video.srcObject = stream;
        video.style.display = 'block';
        startScanBtn.style.display = 'none';
        stopScanBtn.style.display = 'inline-block';

        scanningInterval = setInterval(scanFrame, 300);
    } catch (err) {
        console.error('카메라 접근 실패:', err);
        alert('카메라에 접근할 수 없습니다. 권한을 확인해주세요.');
    }
}

function stopScanning() {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
    }

    if (scanningInterval) {
        clearInterval(scanningInterval);
        scanningInterval = null;
    }

    video.style.display = 'block';
    startScanBtn.style.display = 'inline-block';
    stopScanBtn.style.display = 'none';
}

function scanFrame() {
    if (video.readyState === video.HAVE_ENOUGH_DATA) {
        const canvas = scanCanvas;
        const ctx = canvas.getContext('2d');

        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

        const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
        const code = jsQR(imageData.data, imageData.width, imageData.height);

        if (code) {
            displayScanResult(code.data);
            stopScanning();
        }
    }
}

async function handleFileUpload(e) {
    const file = e.target.files[0];
    if (!file) return;

    const img = new Image();
    const reader = new FileReader();

    reader.onload = (event) => {
        img.onload = () => {
            const canvas = scanCanvas;
            const ctx = canvas.getContext('2d');

            canvas.width = img.width;
            canvas.height = img.height;
            ctx.drawImage(img, 0, 0);

            const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
            const code = jsQR(imageData.data, imageData.width, imageData.height);

            if (code) {
                displayScanResult(code.data);
            } else {
                alert('QR 코드를 찾을 수 없습니다');
            }

            fileInput.value = '';
        };

        img.src = event.target.result;
    };

    reader.readAsDataURL(file);
}

function displayScanResult(data) {
    scanText.textContent = data;
    scanResult.style.display = 'block';

    const urlPattern = /^(https?:\/\/|www\.)/i;
    if (urlPattern.test(data)) {
        openLinkBtn.style.display = 'inline-block';
        openLinkBtn.href = data.startsWith('www.') ? `https://${data}` : data;
    } else {
        openLinkBtn.style.display = 'none';
    }

    scanResult.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

copyResultBtn.addEventListener('click', async () => {
    const text = scanText.textContent;

    try {
        await navigator.clipboard.writeText(text);

        const originalText = copyResultBtn.textContent;
        copyResultBtn.textContent = '✓ 복사됨!';
        setTimeout(() => {
            copyResultBtn.textContent = originalText;
        }, 2000);
    } catch (err) {
        console.error('복사 실패:', err);
        alert('복사에 실패했습니다');
    }
});

// Drag & Drop for file upload
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.style.borderColor = 'var(--accent)';
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.style.borderColor = 'var(--border-color)';
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.style.borderColor = 'var(--border-color)';

    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
        const dataTransfer = new DataTransfer();
        dataTransfer.items.add(file);
        fileInput.files = dataTransfer.files;

        const event = new Event('change', { bubbles: true });
        fileInput.dispatchEvent(event);
    }
});

// Initialize
initTheme();
