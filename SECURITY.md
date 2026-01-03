# 보안 가이드

## ⚠️ API 키 관리

### 현재 상태
- `main.py`에 Porcupine API 키가 하드코딩되어 있습니다
- **공개 저장소에 푸시하면 API 키가 노출됩니다!**

### 권장 사항

#### 옵션 1: API 키 제거 후 커밋 (추천)

1. `main.py`에서 API 키를 빈 문자열로 변경:
```python
PORCUPINE_ACCESS_KEY = ""  # 또는 None
```

2. `.env` 파일 생성 (이미 .gitignore에 포함됨):
```bash
# .env
PORCUPINE_ACCESS_KEY=여기에_실제_키_입력
```

3. `main.py`에서 환경 변수 읽기:
```python
import os
from dotenv import load_dotenv  # pip install python-dotenv 필요

load_dotenv()
PORCUPINE_ACCESS_KEY = os.getenv("PORCUPINE_ACCESS_KEY", "")
```

#### 옵션 2: Private 저장소 사용

GitHub private repository를 사용하면 API 키가 포함되어도 안전합니다.

#### 옵션 3: 현재 키 무효화 후 재발급

1. https://console.picovoice.ai/ 접속
2. 현재 API 키 삭제
3. 새 키 발급
4. 새 키를 `.env` 파일에만 저장

## 📝 커밋 전 체크리스트

- [ ] `.gitignore`가 올바르게 설정되었는지 확인
- [ ] `git status`로 민감한 파일이 포함되지 않았는지 확인
- [ ] `logs/` 폴더에 개인 대화 내역이 없는지 확인
- [ ] `user_profile.md`에 개인정보가 없는지 확인

## 🔐 이미 커밋한 경우

API 키를 이미 공개 저장소에 푸시한 경우:

1. **즉시 API 키 무효화**: https://console.picovoice.ai/
2. **Git 히스토리에서 제거**:
```bash
# BFG Repo-Cleaner 사용 (권장)
# 또는 git filter-branch (복잡)
```

3. **새 키 발급 후 .env에 저장**

## 📞 문의

보안 이슈를 발견하신 경우 공개 이슈가 아닌 이메일로 제보해주세요.
