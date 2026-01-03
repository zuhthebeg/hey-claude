# Hey Claude - 미래 기능 개발 플랜

## 1. 메모리 기능 (Memory System)

### 목표
사용자의 과거 대화 내역을 학습하여 개인화된 응답을 제공하는 지능형 메모리 시스템 구축

### 현재 상태
- ✅ 날짜별 대화 로그 저장 (`logs/YYYY-MM-DD.json`)
- ✅ 사용자 프로필 기본 정보 (`user_profile.md`)

### Phase 1: 자동 요약 및 패턴 분석 (1-2주)

**구현 사항:**
1. **일일 배치 작업**
   - 매일 자정에 전날 대화 요약
   - Claude API를 사용하여 중요 정보 추출
   - `logs/summaries/YYYY-MM-DD_summary.md` 생성

2. **패턴 감지**
   - 자주 묻는 질문 패턴 감지
   - 사용자 관심사 자동 업데이트
   - 반복되는 작업 일정 학습

3. **구조**
   ```python
   class MemoryManager:
       def daily_summarize(self, date):
           """전날 대화를 요약하고 중요 정보 추출"""
           conversations = load_conversations(date)
           summary = claude_api_summarize(conversations)
           extract_patterns(summary)
           update_user_profile(summary)

       def extract_important_info(self, conversations):
           """중요 정보 추출: 일정, 선호도, 습관 등"""
           pass
   ```

**배치 작업 스크립트:**
- `scripts/daily_summary.py` - 매일 자정 실행
- Windows Task Scheduler로 자동 실행 설정

### Phase 2: 컨텍스트 기반 응답 (2-3주)

**구현 사항:**
1. **대화 컨텍스트 검색**
   - 현재 질문과 관련된 과거 대화 검색
   - Vector DB (Chroma/FAISS) 사용 고려
   - 유사도 기반 관련 대화 추출

2. **프롬프트 증강**
   ```python
   system_prompt = f"""
   # 사용자 정보
   {user_profile}

   # 최근 대화 요약 (최근 7일)
   {recent_summaries}

   # 관련 과거 대화
   {relevant_conversations}

   위 정보를 참고하여 개인화된 답변을 제공하세요.
   """
   ```

3. **메모리 관리**
   - 중요도 기반 메모리 우선순위
   - 오래된 정보는 요약으로만 유지
   - 최근 30일 대화는 원본 유지

### Phase 3: 예측 및 능동적 제안 (4-6주)

**구현 사항:**
1. **패턴 기반 예측**
   - "매주 월요일 오전 주식 확인" 패턴 감지
   - 해당 시간에 자동 알림/제안

2. **컨텍스트 인식 대화**
   ```python
   # 예시
   사용자: "그거 어떻게 됐어?"
   시스템: [최근 대화 검색] → "어제 문의하신 카카오뱅크 주가는..."
   ```

3. **능동적 정보 제공**
   - "오늘 관심 종목이 5% 상승했습니다"
   - "평소 이 시간에 날씨를 확인하셨는데요"

### Phase 4: 롱텀 메모리 (8-12주)

**구현 사항:**
1. **지식 그래프 구축**
   - 사용자 관계도 (인물, 회사, 관심사)
   - Neo4j 또는 간단한 JSON 그래프

2. **시간 기반 메모리**
   - 특정 날짜/기간 관련 정보 저장
   - "작년 이맘때는..." 참조 가능

3. **에피소딕 메모리**
   - 중요한 대화/이벤트 별도 저장
   - 사용자가 "기억해줘" 명령 시 저장

## 2. 커스텀 Wake Word

### 목표
"헤이 클로드" 한국어 wake word 정확도 향상

### Phase 1: Porcupine 커스텀 모델 (1주)

**구현 사항:**
1. Picovoice Console에서 커스텀 wake word 생성
   - https://console.picovoice.ai/
   - "헤이 클로드" 한국어 발음 학습
   - 무료 tier: 월 3개 커스텀 wake word

2. 모델 파일 다운로드 및 통합
   ```python
   PORCUPINE_KEYWORD_PATHS = ["./models/hey-claude_ko.ppn"]
   ```

### Phase 2: 다중 Wake Word (2주)

**구현 사항:**
- "헤이 클로드", "클로드야", "여보세요" 등 다중 wake word
- 상황별 다른 wake word 사용

## 3. 멀티모달 기능

### Phase 1: 화면 캡처 및 이미지 분석 (2-3주)

**구현 사항:**
1. 스크린샷 자동 캡처
2. Claude Vision API로 이미지 분석
3. "지금 화면 봐줘" 명령 지원

### Phase 2: 웹캠 통합 (4-6주)

**구현 사항:**
- 제스처 인식
- 표정 기반 감정 분석

## 4. 고급 기능

### 자동화 통합
- Zapier/IFTTT 연동
- 캘린더 동기화 (Google Calendar)
- 이메일 읽기/쓰기

### 멀티 디바이스 동기화
- 클라우드 기반 설정 동기화
- 모바일 앱 버전

### 음성 클로닝
- 사용자 선호 TTS 음성
- 감정 표현 (기쁨, 걱정 등)

## 5. 성능 최적화

### Phase 1: 응답 속도 개선
- Whisper base 모델로 전환 (정확도 95% 이상 유지)
- 스트리밍 응답 (TTS 부분 재생 시작)

### Phase 2: 리소스 최적화
- 백그라운드 프로세스 메모리 최적화
- GPU 가속 (선택사항)

## 구현 우선순위

### 즉시 (1-2주)
1. ✅ Porcupine Wake Word 통합
2. ✅ 사용자 프로필 시스템
3. ✅ 대화 로깅
4. [ ] 일일 요약 배치 작업

### 단기 (1-2개월)
1. [ ] 컨텍스트 기반 응답
2. [ ] 커스텀 "헤이 클로드" wake word
3. [ ] 패턴 분석 및 자동 학습

### 중기 (3-6개월)
1. [ ] 롱텀 메모리 시스템
2. [ ] 멀티모달 기능
3. [ ] 자동화 통합

### 장기 (6-12개월)
1. [ ] AI 에이전트 기능 (작업 자동 수행)
2. [ ] 멀티 디바이스 동기화
3. [ ] 음성 클로닝

## 기술 스택

### 현재
- Python 3.12
- faster-whisper (STT)
- edge-tts (TTS)
- pvporcupine (Wake Word)
- Claude CLI

### 추가 예정
- **Vector DB**: Chroma or FAISS (유사도 검색)
- **작업 스케줄러**: APScheduler (배치 작업)
- **데이터베이스**: SQLite or PostgreSQL (메타데이터)
- **클라우드**: AWS S3/Google Drive (동기화)

## 다음 단계

1. **사용자 프로필 작성**
   - `user_profile.md` 파일 편집
   - 개인 정보, 관심사, 자주 묻는 질문 추가

2. **Porcupine API 키 발급**
   - https://console.picovoice.ai/ 방문
   - 무료 계정 생성 (이메일 인증)
   - Access Key 복사
   - `main.py`의 `Config.PORCUPINE_ACCESS_KEY`에 입력

3. **테스트**
   - Wake word 감지 테스트
   - 대화 로그 확인 (`logs/` 폴더)
   - 사용자 프로필 기반 응답 테스트

4. **일일 요약 스크립트 작성**
   - `scripts/daily_summary.py` 구현
   - Windows Task Scheduler 설정
