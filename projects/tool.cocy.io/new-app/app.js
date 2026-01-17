// CIDR Subnet Calculator
// Main Application Logic

class CIDRCalculator {
    constructor() {
        this.initElements();
        this.initEventListeners();
        this.initTheme();
        this.loadFromURL();
    }

    initElements() {
        this.elements = {
            input: document.getElementById('cidr-input'),
            calculateBtn: document.getElementById('calculate-btn'),
            resultSection: document.getElementById('result-section'),
            errorMessage: document.getElementById('error-message'),
            themeToggle: document.getElementById('theme-toggle'),
            themeIcon: document.querySelector('.theme-icon'),

            // Result elements
            ipAddress: document.getElementById('ip-address'),
            networkClass: document.getElementById('network-class'),
            cidrNotation: document.getElementById('cidr-notation'),
            subnetMask: document.getElementById('subnet-mask'),
            networkAddress: document.getElementById('network-address'),
            broadcastAddress: document.getElementById('broadcast-address'),
            firstHost: document.getElementById('first-host'),
            lastHost: document.getElementById('last-host'),
            totalHosts: document.getElementById('total-hosts'),
            usableHosts: document.getElementById('usable-hosts'),
            wildcardMask: document.getElementById('wildcard-mask'),
            binaryMask: document.getElementById('binary-mask'),

            // Table elements
            tableNetwork: document.getElementById('table-network'),
            tableNetworkBinary: document.getElementById('table-network-binary'),
            tableFirst: document.getElementById('table-first'),
            tableFirstBinary: document.getElementById('table-first-binary'),
            tableLast: document.getElementById('table-last'),
            tableLastBinary: document.getElementById('table-last-binary'),
            tableBroadcast: document.getElementById('table-broadcast'),
            tableBroadcastBinary: document.getElementById('table-broadcast-binary')
        };
    }

    initEventListeners() {
        this.elements.calculateBtn.addEventListener('click', () => this.calculate());
        this.elements.input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.calculate();
        });
        this.elements.themeToggle.addEventListener('click', () => this.toggleTheme());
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
        this.elements.themeIcon.textContent = theme === 'light' ? '🌙' : '☀️';
    }

    loadFromURL() {
        const params = new URLSearchParams(window.location.search);
        const cidr = params.get('cidr');
        if (cidr) {
            this.elements.input.value = decodeURIComponent(cidr);
            this.calculate();
        }
    }

    calculate() {
        const input = this.elements.input.value.trim();
        this.hideError();

        if (!input) {
            this.showError('CIDR 표기법을 입력해주세요.');
            return;
        }

        try {
            const result = this.parseCIDR(input);
            this.displayResult(result);
            this.updateURL(input);
        } catch (error) {
            this.showError(error.message);
        }
    }

    parseCIDR(cidr) {
        const match = cidr.match(/^(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\/(\d{1,2})$/);

        if (!match) {
            throw new Error('올바른 CIDR 형식이 아닙니다. (예: 192.168.1.0/24)');
        }

        const [, ipStr, prefixStr] = match;
        const prefix = parseInt(prefixStr);

        if (prefix < 0 || prefix > 32) {
            throw new Error('프리픽스는 0-32 사이여야 합니다.');
        }

        const ip = this.parseIP(ipStr);
        const subnetMask = this.calculateSubnetMask(prefix);
        const wildcardMask = this.calculateWildcardMask(subnetMask);
        const networkAddress = this.calculateNetworkAddress(ip, subnetMask);
        const broadcastAddress = this.calculateBroadcastAddress(networkAddress, wildcardMask);
        const firstHost = this.incrementIP(networkAddress);
        const lastHost = this.decrementIP(broadcastAddress);
        const totalHosts = Math.pow(2, 32 - prefix);
        const usableHosts = prefix === 32 ? 1 : (prefix === 31 ? 2 : totalHosts - 2);
        const networkClass = this.getNetworkClass(ip);

        return {
            ip,
            ipStr,
            prefix,
            subnetMask,
            wildcardMask,
            networkAddress,
            broadcastAddress,
            firstHost,
            lastHost,
            totalHosts,
            usableHosts,
            networkClass
        };
    }

    parseIP(ipStr) {
        const octets = ipStr.split('.').map(Number);

        if (octets.length !== 4 || octets.some(o => o < 0 || o > 255 || isNaN(o))) {
            throw new Error('올바른 IP 주소가 아닙니다.');
        }

        return (octets[0] << 24) | (octets[1] << 16) | (octets[2] << 8) | octets[3];
    }

    ipToString(ip) {
        return [
            (ip >>> 24) & 0xFF,
            (ip >>> 16) & 0xFF,
            (ip >>> 8) & 0xFF,
            ip & 0xFF
        ].join('.');
    }

    ipToBinary(ip) {
        const binary = [
            (ip >>> 24) & 0xFF,
            (ip >>> 16) & 0xFF,
            (ip >>> 8) & 0xFF,
            ip & 0xFF
        ].map(octet => octet.toString(2).padStart(8, '0'));

        return binary.join('.');
    }

    calculateSubnetMask(prefix) {
        return prefix === 0 ? 0 : (0xFFFFFFFF << (32 - prefix)) >>> 0;
    }

    calculateWildcardMask(subnetMask) {
        return (~subnetMask) >>> 0;
    }

    calculateNetworkAddress(ip, subnetMask) {
        return (ip & subnetMask) >>> 0;
    }

    calculateBroadcastAddress(networkAddress, wildcardMask) {
        return (networkAddress | wildcardMask) >>> 0;
    }

    incrementIP(ip) {
        return (ip + 1) >>> 0;
    }

    decrementIP(ip) {
        return (ip - 1) >>> 0;
    }

    getNetworkClass(ip) {
        const firstOctet = (ip >>> 24) & 0xFF;

        if (firstOctet >= 1 && firstOctet <= 126) return 'A';
        if (firstOctet >= 128 && firstOctet <= 191) return 'B';
        if (firstOctet >= 192 && firstOctet <= 223) return 'C';
        if (firstOctet >= 224 && firstOctet <= 239) return 'D (멀티캐스트)';
        if (firstOctet >= 240 && firstOctet <= 255) return 'E (예약됨)';

        return '알 수 없음';
    }

    formatNumber(num) {
        return num.toLocaleString('ko-KR');
    }

    displayResult(result) {
        // Basic Info
        this.elements.ipAddress.textContent = result.ipStr;
        this.elements.networkClass.textContent = `Class ${result.networkClass}`;
        this.elements.cidrNotation.textContent = `${result.ipStr}/${result.prefix}`;
        this.elements.subnetMask.textContent = this.ipToString(result.subnetMask);

        // Network Info
        this.elements.networkAddress.textContent = this.ipToString(result.networkAddress);
        this.elements.broadcastAddress.textContent = this.ipToString(result.broadcastAddress);

        if (result.prefix === 32) {
            this.elements.firstHost.textContent = this.ipToString(result.networkAddress);
            this.elements.lastHost.textContent = this.ipToString(result.networkAddress);
        } else if (result.prefix === 31) {
            this.elements.firstHost.textContent = this.ipToString(result.networkAddress);
            this.elements.lastHost.textContent = this.ipToString(result.broadcastAddress);
        } else {
            this.elements.firstHost.textContent = this.ipToString(result.firstHost);
            this.elements.lastHost.textContent = this.ipToString(result.lastHost);
        }

        // Host Info
        this.elements.totalHosts.textContent = this.formatNumber(result.totalHosts);
        this.elements.usableHosts.textContent = this.formatNumber(result.usableHosts);
        this.elements.wildcardMask.textContent = this.ipToString(result.wildcardMask);
        this.elements.binaryMask.textContent = this.ipToBinary(result.subnetMask);

        // Table
        this.elements.tableNetwork.textContent = this.ipToString(result.networkAddress);
        this.elements.tableNetworkBinary.textContent = this.ipToBinary(result.networkAddress);

        if (result.prefix === 32) {
            this.elements.tableFirst.textContent = 'N/A';
            this.elements.tableFirstBinary.textContent = 'N/A';
            this.elements.tableLast.textContent = 'N/A';
            this.elements.tableLastBinary.textContent = 'N/A';
        } else if (result.prefix === 31) {
            this.elements.tableFirst.textContent = this.ipToString(result.networkAddress);
            this.elements.tableFirstBinary.textContent = this.ipToBinary(result.networkAddress);
            this.elements.tableLast.textContent = this.ipToString(result.broadcastAddress);
            this.elements.tableLastBinary.textContent = this.ipToBinary(result.broadcastAddress);
        } else {
            this.elements.tableFirst.textContent = this.ipToString(result.firstHost);
            this.elements.tableFirstBinary.textContent = this.ipToBinary(result.firstHost);
            this.elements.tableLast.textContent = this.ipToString(result.lastHost);
            this.elements.tableLastBinary.textContent = this.ipToBinary(result.lastHost);
        }

        this.elements.tableBroadcast.textContent = this.ipToString(result.broadcastAddress);
        this.elements.tableBroadcastBinary.textContent = this.ipToBinary(result.broadcastAddress);

        // Show results
        this.elements.resultSection.classList.add('show');
    }

    showError(message) {
        this.elements.errorMessage.textContent = message;
        this.elements.errorMessage.classList.add('show');
        this.elements.resultSection.classList.remove('show');
    }

    hideError() {
        this.elements.errorMessage.classList.remove('show');
    }

    updateURL(cidr) {
        const url = new URL(window.location);
        url.searchParams.set('cidr', encodeURIComponent(cidr));
        window.history.pushState({}, '', url);
    }
}

// Initialize app when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => new CIDRCalculator());
} else {
    new CIDRCalculator();
}
