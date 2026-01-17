# CIDR 서브넷 계산기

CIDR 표기법으로 서브넷 정보를 계산하는 웹 애플리케이션

## 기능

- **CIDR 계산**: IP 주소와 프리픽스로 서브넷 정보 계산
- **네트워크 정보**: 네트워크 주소, 브로드캐스트 주소, 호스트 범위
- **바이너리 표현**: IP 주소의 바이너리 형식 표시
- **다크모드**: 라이트/다크 테마 지원
- **반응형 디자인**: 모바일, 태블릿, 데스크톱 대응
- **URL 공유**: 계산 결과를 URL로 공유 가능

## 사용 방법

1. CIDR 표기법 입력 (예: `192.168.1.0/24`)
2. "계산하기" 버튼 클릭 또는 Enter 키
3. 결과 확인:
   - 기본 정보 (IP, 클래스, 서브넷 마스크)
   - 네트워크 정보 (네트워크/브로드캐스트 주소)
   - 호스트 정보 (사용 가능한 호스트 수)
   - IP 범위 테이블 (바이너리 포함)

## 기술 스택

- **HTML5**: 시맨틱 마크업, ARIA 속성
- **CSS3**: CSS Variables, Grid, Flexbox, 애니메이션
- **Vanilla JavaScript**: ES6+ 클래스, LocalStorage

## 지원 CIDR

- 프리픽스: `/0` - `/32`
- IPv4 주소 전체 범위
- 특수 케이스: `/31` (Point-to-Point), `/32` (단일 호스트)

## 파일 구조

```
new-app/
├── index.html    # HTML 구조
├── style.css     # 스타일시트
├── app.js        # JavaScript 로직
└── README.md     # 문서
```

## 브라우저 지원

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- 모바일 브라우저 (iOS Safari, Chrome Mobile)

## 라이선스

MIT License
