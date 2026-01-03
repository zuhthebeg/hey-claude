# Hey Claude - AI 음성 비서

Windows 환경에서 동작하는 Python 기반 AI 음성 비서입니다.

## 주요 기능

- **Wake Word Detection**: Picovoice Porcupine으로 음성 활성화 (또는 스페이스바)
- **음성 인식 (STT)**: 한국어 음성을 텍스트로 변환 (faster-whisper)
- **Claude AI 통합**: Claude CLI를 통해 지능적인 응답 생성
- **음성 합성 (TTS)**: 한국어 여성 목소리로 응답 재생 (edge-tts)
- **사용자 프로필**: 개인화된 응답을 위한 사용자 정보 관리
- **대화 로깅**: 날짜별 대화 내역 자동 저장
- **자동 권한**: MCP, 웹 검색 등 모든 권한 자동 승인
- **항상 대기**: 프로그램이 항상 실행되며 wake word를 기다림
- **간편한 종료**: Ctrl+C로 안전하게 종료

## 시스템 요구사항

- **운영체제**: Windows 10/11
- **Python**: 3.8 이상
- **Claude CLI**: 설치 및 로그인 필수
- **하드웨어**: 마이크 및 스피커
- **메모리**: 최소 4GB RAM (Whisper 모델용)
- **디스크 공간**: 최소 1GB (모델 다운로드용)
- **인터넷 연결**: 필수 (TTS, Claude API)

## 설치 방법

### 1. Claude CLI 설치 확인

먼저 Claude CLI가 설치되어 있고 로그인되어 있는지 확인하세요:

```bash
claude --version
claude auth status
```

Claude CLI가 설치되지 않았다면:
- 공식 문서: https://docs.anthropic.com/claude/docs/claude-cli
- 설치 후 `claude auth login`으로 로그인

### 2. Picovoice Porcupine API 키 발급 (선택사항)

Wake word 기능을 사용하려면:

1. https://console.picovoice.ai/ 방문
2. 무료 계정 생성 (이메일 인증)
3. Access Key 복사
4. `main.py` 열기
5. 74줄의 `PORCUPINE_ACCESS_KEY`에 키 입력:

```python
PORCUPINE_ACCESS_KEY = "여기에_API_키_입력"  # None → API 키
```

**참고**: API 키가 없으면 스페이스바 모드로 자동 전환됩니다.

### 3. 프로젝트 설치

`install.bat` 파일을 더블클릭하여 실행하거나, 터미널에서 다음 명령어를 실행하세요:

```bash
install.bat
```

설치 스크립트는 다음을 수행합니다:
1. Python 버전 확인
2. 가상 환경 생성
3. 필요한 모든 패키지 설치 (5-10분 소요)
4. 모델 다운로드 디렉토리 생성

**참고**: 첫 실행 시 Whisper 모델이 자동으로 다운로드됩니다 (~500MB).

## 사용 방법

### 실행

`run.bat` 파일을 더블클릭하여 실행하거나, 터미널에서:

```bash
run.bat
```

또는 수동으로:

```bash
venv\Scripts\activate.bat
python main.py
```

### 사용 흐름

1. 프로그램 시작 시 `[대기 중...]` 메시지가 표시됩니다
2. **"헤이 클로드"**라고 말하세요
3. 비프음이 들리면 비서가 활성화된 것입니다
4. 질문이나 요청을 말하세요 (예: "오늘 날씨 어때?")
5. 약 2.4초간 침묵하면 자동으로 녹음이 종료됩니다
6. 음성 인식 → Claude 응답 생성 → 음성으로 응답
7. 응답이 끝나면 자동으로 대기 상태로 돌아갑니다
8. 다시 "헤이 클로드"를 말해서 반복
9. **종료하려면 Ctrl+C**를 누르세요

### 예시 대화

```
[대기 중...]

사용자: "헤이 클로드"
[Wake word 감지!]
[듣는 중... 말씀해주세요]

사용자: "파이썬으로 리스트를 정렬하는 방법 알려줘"
[음성 종료 감지]
[음성 인식 중...]
[Claude 응답 생성 중...]
[음성 합성 중...]
[재생 중...]

Claude: "파이썬에서 리스트를 정렬하는 방법은..."

[대기 중...]
```

## 설정 커스터마이징

[main.py](main.py)의 `Config` 클래스에서 다양한 설정을 변경할 수 있습니다:

```python
class Config:
    # Wake word 민감도 (0.0 ~ 1.0)
    # 낮을수록 민감하게 감지, 높을수록 정확하게 감지
    WAKE_WORD_THRESHOLD = 0.5  # 기본값: 0.5

    # Whisper 모델 크기 (정확도 vs 속도)
    WHISPER_MODEL = "small"  # tiny, base, small, medium, large

    # TTS 목소리
    TTS_VOICE = "ko-KR-SunHiNeural"  # 여성
    # TTS_VOICE = "ko-KR-InJoonNeural"  # 남성

    # TTS 속도 (-50% ~ +50%)
    TTS_RATE = "+0%"  # 기본 속도
    # TTS_RATE = "+20%"  # 빠르게
    # TTS_RATE = "-20%"  # 느리게

    # 침묵 감지 (녹음 종료까지 대기 시간)
    SILENCE_CHUNKS = 30  # 30 청크 = 약 2.4초
```

## 트러블슈팅

### "헤이 클로드"가 인식되지 않을 때

**원인**: Wake word 임계값이 너무 높거나, 발음이 불명확함

**해결책**:
1. [main.py](main.py) 파일의 `Config` 클래스에서 `WAKE_WORD_THRESHOLD`를 낮춰보세요:
   ```python
   WAKE_WORD_THRESHOLD = 0.3  # 기본값 0.5에서 0.3으로 변경
   ```
2. 더 또렷하게 발음해보세요
3. 영어로 "hey claude"라고 시도해보세요 (영어 모델 기반)

### 음성 인식이 느릴 때

**원인**: Whisper 모델이 CPU 모드에서 실행되어 느림

**해결책**:
- 더 빠른 모델 사용 (정확도는 감소):
  ```python
  WHISPER_MODEL = "base"  # small → base
  ```
- 더 정확한 모델 (느려짐):
  ```python
  WHISPER_MODEL = "medium"  # GPU 권장
  ```

### 마이크가 인식되지 않을 때

**원인**: 마이크 권한 또는 장치 설정 문제

**해결책**:
1. Windows 설정 → 개인정보 → 마이크 → 앱의 마이크 접근 허용
2. 사용 가능한 오디오 장치 확인:
   ```python
   import sounddevice as sd
   print(sd.query_devices())
   ```
3. [main.py](main.py)에서 특정 장치 지정:
   ```python
   # AudioManager.start_stream 메서드에서
   self.stream = sd.InputStream(
       device=1,  # 장치 번호 지정
       # ... 나머지 설정
   )
   ```

### Claude CLI 오류

**문제 1**: "Claude CLI를 찾을 수 없습니다"

```bash
# 해결: Claude CLI 설치 확인
claude --version
```

**문제 2**: "Claude CLI 인증이 필요합니다"

```bash
# 해결: 재로그인
claude auth login
```

**문제 3**: "응답 시간이 초과되었습니다"

- 인터넷 연결 확인
- [main.py](main.py)에서 타임아웃 증가:
  ```python
  CLAUDE_TIMEOUT = 120  # 60초 → 120초
  ```

### 음성이 너무 일찍 끊길 때

**원인**: 침묵 감지가 너무 빨리 작동

**해결책**:
```python
# main.py의 Config 클래스
SILENCE_CHUNKS = 50  # 30 → 50 (약 4초)
```

### TTS 네트워크 오류

**원인**: 인터넷 연결 문제

**해결책**:
- 인터넷 연결 확인
- 방화벽에서 Python 허용
- 텍스트로만 응답 보기 (음성 재생 실패 시 자동으로 텍스트 출력)

## 프로젝트 구조

```
hey-claude/
├── main.py              # 메인 프로그램 (모든 로직)
├── requirements.txt     # Python 패키지 목록
├── install.bat          # 설치 스크립트
├── run.bat             # 실행 스크립트
├── README.md           # 이 문서
├── venv/               # 가상 환경 (설치 후 생성)
├── models/             # Whisper 모델 캐시
├── temp/               # 임시 오디오 파일
└── assets/             # 리소스 파일
    └── activation.wav  # 활성화 사운드 (선택사항)
```

## 고급 설정

### 활성화 사운드 추가

기본적으로 비프음이 재생됩니다. 커스텀 사운드를 사용하려면:

1. WAV 파일을 준비 (짧은 사운드 권장, 예: "네?" 녹음)
2. `assets/activation.wav`로 저장
3. 프로그램이 자동으로 감지하여 사용

### 오디오 장치 선택

특정 마이크/스피커 사용:

```python
# main.py에서
import sounddevice as sd

# 사용 가능한 장치 목록 확인
print(sd.query_devices())

# AudioManager 클래스의 start_stream 메서드에서
self.stream = sd.InputStream(
    device=1,  # 원하는 장치 번호
    samplerate=self.config.SAMPLE_RATE,
    # ...
)
```

## 알려진 제한사항

1. **Wake word 인식**: 영어 "hey claude" 모델 기반으로 한국어 발음을 근사 인식합니다 (인식률 70-80%)
2. **첫 실행 시간**: Whisper 모델 다운로드로 인해 첫 실행 시 5-10분 소요
3. **STT 처리 속도**: CPU 모드에서 2-5초 소요 (GPU 사용 시 더 빠름)
4. **인터넷 필수**: TTS와 Claude API가 인터넷 연결을 필요로 함
5. **Windows 전용**: 현재 버전은 Windows 전용 (Linux/Mac은 배치 파일 수정 필요)

## 성능 개선 팁

### CPU 사용률이 높을 때

- 더 작은 Whisper 모델 사용:
  ```python
  WHISPER_MODEL = "base"  # 또는 "tiny"
  ```

### 응답 속도가 느릴 때

- Claude 프롬프트를 짧게 유지
- 네트워크 속도 확인
- Whisper 모델 크기 조정

### 메모리 사용량이 높을 때

- 작은 Whisper 모델 사용
- 프로그램 재시작 (장시간 실행 시 메모리 누적 가능)

## 기술 스택

- **Wake Word Detection**: openwakeword (ONNX 기반)
- **STT**: faster-whisper (OpenAI Whisper 최적화 버전)
- **TTS**: edge-tts (Microsoft Edge TTS API)
- **오디오**: sounddevice, soundfile
- **AI**: Claude CLI (Anthropic)

## 라이선스

개인 사용 목적

## 기여

이슈나 개선 사항이 있다면 자유롭게 제안해주세요!

## 문의

- 버그 리포트: GitHub Issues
- 기능 제안: GitHub Discussions

## 버전

- **v1.0.0** (2025-01-02)
  - 초기 릴리스
  - Windows 환경 지원
  - 한국어 STT/TTS 지원
  - Claude CLI 통합
