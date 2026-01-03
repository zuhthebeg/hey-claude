# 디버그 노트: 시스템 프롬프트 문제 해결

## 문제

Claude CLI를 Python subprocess로 호출할 때 `--system-prompt` 플래그가 적용되지 않는 문제

### 증상
- Claude가 "I'll help you with software engineering tasks"처럼 기본 영어 응답
- 시스템 프롬프트로 지정한 "구어체로 2-3문장만 답변" 규칙 무시
- 길고 격식 있는 답변 ("~드립니다", "~하십시오") 생성

## 원인

Windows에서 `subprocess.run()`에 **리스트 형태의 인자**와 **shell=True**를 함께 사용할 경우, CMD가 인자를 올바르게 파싱하지 못함

### 문제가 있던 코드 (원래 방식)

```python
# ❌ 작동하지 않음
cmd_args = [
    "claude",
    "-p",
    prompt,
    "--dangerously-skip-permissions",
    "--system-prompt",
    system_prompt  # 긴 한글 멀티라인 텍스트
]

result = subprocess.run(
    cmd_args,
    capture_output=True,
    text=True,
    encoding='utf-8',
    shell=True  # ⚠️ 리스트와 shell=True 조합 문제
)
```

### 왜 shell=True가 필요한가?

Windows에서 `claude`는 `.cmd` 파일이므로 `shell=False`로는 실행 불가:
```python
# FileNotFoundError: The system cannot find the file specified
result = subprocess.run(['claude', ...], shell=False)  # ❌ 실패
```

## 해결책

명령어를 **문자열로 구성**하여 shell=True와 함께 사용

### 수정된 코드

```python
# ✅ 올바르게 작동
escaped_prompt = prompt.replace('"', '\\"')
escaped_system_prompt = system_prompt.replace('"', '\\"').replace('\n', ' ')

cmd = f'claude -p "{escaped_prompt}" --dangerously-skip-permissions --system-prompt "{escaped_system_prompt}"'

result = subprocess.run(
    cmd,  # 문자열로 전달
    capture_output=True,
    text=True,
    encoding='utf-8',
    timeout=CLAUDE_TIMEOUT,
    shell=True
)
```

### 핵심 변경사항

1. **인자를 리스트 → 문자열로 변경**
2. **특수 문자 이스케이프**:
   - 따옴표: `"` → `\"`
   - 개행: `\n` → ` ` (공백으로 대체)

## 검증

### 테스트 전

**입력**: "카카오뱅크 주가 알려줘"

**응답 (잘못됨)**:
```
죄송합니다. 저는 실시간 주가 정보를 조회할 수 없습니다. 카카오뱅크의 주식 주가를 확인하시려면 다음 방법을 추천드립니다:

1. **네이버 금융** - finance.naver.com
2. **카카오페이 증권** 앱
3. **증권사 앱** (키움, 미래에셋 등)
...

다른 도움이 필요하신가요?
```

**문제점**:
- 격식체 ("드립니다", "하시려면")
- 너무 김 (320자)
- 불필요한 링크와 리스트
- 추가 질문

### 테스트 후

**입력**: "카카오뱅크 주가 알려줘"

**응답 (올바름)**:
```
카카오뱅크 현재 주가는 제가 실시간으로 바로 확인할 수 없네요. 네이버 금융이나 증권 앱에서 '카카오뱅크'나 종목코드 '323410' 검색하면 실시간으로 확인 가능해요.
```

**개선점**:
- ✅ 구어체 ("없네요", "해요")
- ✅ 간결함 (93자)
- ✅ 핵심만 전달
- ✅ 추가 질문 없음

## 교훈

1. **Windows + subprocess + shell=True**:
   - 명령어를 **문자열**로 전달해야 함
   - 리스트는 shell=False에서만 권장

2. **Cross-platform 고려**:
   - Linux/Mac: shell=False + 리스트 선호
   - Windows (.cmd/.bat): shell=True + 문자열 필요

3. **특수 문자 처리**:
   - 사용자 입력에 따옴표가 있을 수 있으므로 항상 이스케이프
   - 멀티라인 텍스트는 개행을 공백으로 변환

## 관련 파일

- [main.py](main.py:445-463) - 수정된 subprocess 호출 코드
- [test_fix.py](test_fix.py) - 검증 테스트 스크립트

## 추가 개선 사항

디버그 로깅 추가 (main.py:452-454):
```python
print(f"\n[디버그] Claude CLI 호출:")
print(f"  프롬프트: {prompt}")
print(f"  시스템 프롬프트: {len(system_prompt)} 문자")
```

응답 디버깅 (main.py:486-491):
```python
print(f"\n[디버그] Claude 응답:")
print(f"  응답 길이: {len(response)} 문자")
print(f"  응답 첫 100자: {response[:100]}...")
```

## 날짜

2025-01-03 - 문제 발견 및 해결
