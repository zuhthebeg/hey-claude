// Theme Management
const themeToggle = document.getElementById('theme-toggle');
const themeIcon = document.querySelector('.theme-icon');
const prefersDark = window.matchMedia('(prefers-color-scheme: dark)');

function setTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    themeIcon.textContent = theme === 'dark' ? '☀️' : '🌙';
    localStorage.setItem('theme', theme);
}

function initTheme() {
    const savedTheme = localStorage.getItem('theme');
    const initialTheme = savedTheme || (prefersDark.matches ? 'dark' : 'light');
    setTheme(initialTheme);
}

themeToggle.addEventListener('click', () => {
    const currentTheme = document.documentElement.getAttribute('data-theme');
    setTheme(currentTheme === 'dark' ? 'light' : 'dark');
});

// CIDR Calculator Logic
class CIDRCalculator {
    constructor(cidr) {
        const [ip, prefix] = cidr.split('/');
        this.ip = ip;
        this.prefix = parseInt(prefix, 10);

        if (!this.isValidIP(ip) || !this.isValidPrefix(this.prefix)) {
            throw new Error('유효하지 않은 CIDR 표기법입니다.');
        }

        this.ipBinary = this.ipToBinary(ip);
        this.calculate();
    }

    isValidIP(ip) {
        const parts = ip.split('.');
        if (parts.length !== 4) return false;

        return parts.every(part => {
            const num = parseInt(part, 10);
            return num >= 0 && num <= 255 && part === num.toString();
        });
    }

    isValidPrefix(prefix) {
        return prefix >= 0 && prefix <= 32;
    }

    ipToBinary(ip) {
        return ip.split('.').map(octet => {
            return parseInt(octet, 10).toString(2).padStart(8, '0');
        }).join('');
    }

    binaryToIP(binary) {
        const octets = [];
        for (let i = 0; i < 32; i += 8) {
            octets.push(parseInt(binary.substr(i, 8), 2));
        }
        return octets.join('.');
    }

    calculate() {
        // Subnet Mask
        const maskBinary = '1'.repeat(this.prefix) + '0'.repeat(32 - this.prefix);
        this.subnetMask = this.binaryToIP(maskBinary);

        // Wildcard Mask
        const wildcardBinary = '0'.repeat(this.prefix) + '1'.repeat(32 - this.prefix);
        this.wildcardMask = this.binaryToIP(wildcardBinary);

        // Network Address
        const networkBinary = this.ipBinary.substr(0, this.prefix) + '0'.repeat(32 - this.prefix);
        this.networkAddress = this.binaryToIP(networkBinary);

        // Broadcast Address
        const broadcastBinary = this.ipBinary.substr(0, this.prefix) + '1'.repeat(32 - this.prefix);
        this.broadcastAddress = this.binaryToIP(broadcastBinary);

        // Host Counts
        this.totalHosts = Math.pow(2, 32 - this.prefix);
        this.usableHosts = this.prefix === 32 ? 1 : (this.prefix === 31 ? 2 : this.totalHosts - 2);

        // First and Last Host
        if (this.prefix === 32) {
            this.firstHost = this.networkAddress;
            this.lastHost = this.networkAddress;
        } else if (this.prefix === 31) {
            this.firstHost = this.networkAddress;
            this.lastHost = this.broadcastAddress;
        } else {
            const firstHostBinary = this.ipBinary.substr(0, this.prefix) + '0'.repeat(31 - this.prefix) + '1';
            this.firstHost = this.binaryToIP(firstHostBinary);

            const lastHostBinary = this.ipBinary.substr(0, this.prefix) + '1'.repeat(31 - this.prefix) + '0';
            this.lastHost = this.binaryToIP(lastHostBinary);
        }

        // IP Class
        const firstOctet = parseInt(this.ip.split('.')[0], 10);
        if (firstOctet >= 1 && firstOctet <= 126) {
            this.ipClass = 'Class A';
        } else if (firstOctet >= 128 && firstOctet <= 191) {
            this.ipClass = 'Class B';
        } else if (firstOctet >= 192 && firstOctet <= 223) {
            this.ipClass = 'Class C';
        } else if (firstOctet >= 224 && firstOctet <= 239) {
            this.ipClass = 'Class D (Multicast)';
        } else {
            this.ipClass = 'Class E (Reserved)';
        }

        // IP Type (Private/Public)
        this.ipType = this.isPrivateIP(this.ip) ? '프라이빗 IP' : '퍼블릭 IP';

        // Binary Notation
        this.binaryNotation = this.formatBinaryNotation();
    }

    isPrivateIP(ip) {
        const parts = ip.split('.').map(Number);
        const firstOctet = parts[0];
        const secondOctet = parts[1];

        if (firstOctet === 10) return true;
        if (firstOctet === 172 && secondOctet >= 16 && secondOctet <= 31) return true;
        if (firstOctet === 192 && secondOctet === 168) return true;
        if (firstOctet === 127) return true; // Loopback
        if (firstOctet === 169 && secondOctet === 254) return true; // Link-local

        return false;
    }

    formatBinaryNotation() {
        const ipOctets = this.ip.split('.');
        const maskOctets = this.subnetMask.split('.');

        let result = 'IP:   ';
        ipOctets.forEach((octet, i) => {
            const binary = parseInt(octet, 10).toString(2).padStart(8, '0');
            result += binary + (i < 3 ? '.' : '');
        });

        result += '\nMask: ';
        maskOctets.forEach((octet, i) => {
            const binary = parseInt(octet, 10).toString(2).padStart(8, '0');
            result += binary + (i < 3 ? '.' : '');
        });

        return result;
    }

    formatNumber(num) {
        return num.toLocaleString('ko-KR');
    }
}

// UI Management
const cidrInput = document.getElementById('cidr-input');
const calculateBtn = document.getElementById('calculate-btn');
const errorMessage = document.getElementById('error-message');
const resultsSection = document.getElementById('results-section');

const resultElements = {
    networkAddress: document.getElementById('network-address'),
    broadcastAddress: document.getElementById('broadcast-address'),
    subnetMask: document.getElementById('subnet-mask'),
    wildcardMask: document.getElementById('wildcard-mask'),
    usableHosts: document.getElementById('usable-hosts'),
    totalHosts: document.getElementById('total-hosts'),
    firstHost: document.getElementById('first-host'),
    lastHost: document.getElementById('last-host'),
    ipRange: document.getElementById('ip-range'),
    ipClass: document.getElementById('ip-class'),
    ipType: document.getElementById('ip-type'),
    binaryNotation: document.getElementById('binary-notation')
};

function showError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.add('show');
    resultsSection.classList.add('hidden');
}

function hideError() {
    errorMessage.classList.remove('show');
}

function displayResults(calculator) {
    hideError();

    resultElements.networkAddress.textContent = calculator.networkAddress;
    resultElements.broadcastAddress.textContent = calculator.broadcastAddress;
    resultElements.subnetMask.textContent = calculator.subnetMask;
    resultElements.wildcardMask.textContent = calculator.wildcardMask;
    resultElements.usableHosts.textContent = calculator.formatNumber(calculator.usableHosts);
    resultElements.totalHosts.textContent = calculator.formatNumber(calculator.totalHosts);
    resultElements.firstHost.textContent = calculator.firstHost;
    resultElements.lastHost.textContent = calculator.lastHost;
    resultElements.ipRange.textContent = `${calculator.networkAddress} - ${calculator.broadcastAddress}`;
    resultElements.ipClass.textContent = calculator.ipClass;
    resultElements.ipType.textContent = calculator.ipType;
    resultElements.binaryNotation.textContent = calculator.binaryNotation;

    resultsSection.classList.remove('hidden');

    // Smooth scroll to results
    setTimeout(() => {
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }, 100);
}

function calculate() {
    const cidr = cidrInput.value.trim();

    if (!cidr) {
        showError('CIDR 표기법을 입력해주세요.');
        return;
    }

    try {
        const calculator = new CIDRCalculator(cidr);
        displayResults(calculator);
    } catch (error) {
        showError(error.message);
    }
}

calculateBtn.addEventListener('click', calculate);

cidrInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        calculate();
    }
});

cidrInput.addEventListener('input', hideError);

// Example buttons
const exampleButtons = document.querySelectorAll('.example-btn');
exampleButtons.forEach(btn => {
    btn.addEventListener('click', () => {
        const cidr = btn.getAttribute('data-cidr');
        cidrInput.value = cidr;
        calculate();
    });
});

// Initialize theme on load
initTheme();

// Listen for system theme changes
prefersDark.addEventListener('change', (e) => {
    if (!localStorage.getItem('theme')) {
        setTheme(e.matches ? 'dark' : 'light');
    }
});
