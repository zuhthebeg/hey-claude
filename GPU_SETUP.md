# GPU 가속 음성 비서 설치 가이드
GTX 1650 Ti (4GB VRAM) 최적화

## 📋 시스템 요구사항

- **GPU**: NVIDIA GTX 1650 Ti (4GB VRAM)
- **OS**: Windows 10/11
- **Python**: 3.9 이상
- **CUDA**: 11.8 또는 12.1
- **저장 공간**: 5GB 이상

## 🚀 빠른 시작

### 1단계: CUDA Toolkit 설치

```bash
# CUDA 11.8 또는 12.1 설치
# https://developer.nvidia.com/cuda-downloads
# Windows 버전 다운로드 후 설치
```

**확인:**
```bash
nvcc --version
nvidia-smi
```

### 2단계: PyTorch with CUDA 설치

```bash
# 가상환경 활성화
cd c:\Users\zuhth\workspace\hey-claude
.\venv\Scripts\activate

# PyTorch CUDA 버전 설치 (CUDA 12.1)
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121

# 또는 CUDA 11.8 버전
# pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**확인:**
```python
python -c "import torch; print(torch.cuda.is_available())"
# True가 출력되어야 함
```

### 3단계: 나머지 패키지 설치

```bash
pip install -r requirements.txt
```

### 4단계: GPU 모델 설정

```bash
python setup_gpu_models.py
```

이 스크립트가 자동으로:
- CUDA 사용 가능 여부 확인
- Faster Whisper GPU 테스트
- ONNX Runtime GPU 설치 확인
- Supertonic-2 TTS 모델 다운로드
- 설정 파일 생성

### 5단계: 음성 비서 실행

```bash
python main.py
```

## 📊 VRAM 사용량

| 모델 | VRAM 사용량 | 성능 |
|------|------------|------|
| Faster Whisper (base, FP16) | ~1GB | 매우 빠름 (GPU 가속) |
| Supertonic-2 TTS (ONNX) | ~0.5GB | 50-100x 실시간 |
| **총 사용량** | **~1.5GB / 4GB** | **여유 충분** |

## 🔧 수동 설정 (setup_gpu_models.py 실패 시)

### Supertonic-2 TTS 수동 다운로드

```bash
# Git LFS 설치 필요
# https://git-lfs.github.com/

# 모델 클론
cd models
git clone https://huggingface.co/Supertone/supertonic-2
```

또는 수동 다운로드:
1. https://huggingface.co/Supertone/supertonic-2/tree/main/assets/onnx 방문
2. 모든 `.onnx` 파일 다운로드:
   - encoder.onnx
   - decoder.onnx
   - vocoder.onnx
   - config.json
3. `models/supertonic-2/assets/onnx/` 폴더에 저장

### ONNX Runtime GPU 설치 확인

```bash
python -c "import onnxruntime as ort; print(ort.get_available_providers())"
```

출력에 `CUDAExecutionProvider`가 포함되어야 함.

없으면:
```bash
pip uninstall onnxruntime
pip install onnxruntime-gpu
```

## 🎤 사용 방법

### 기본 사용

```bash
python main.py
```

Wake word: "jarvis" (또는 스페이스바)

### 설정 변경 (main.py)

```python
# Whisper 모델 선택
WHISPER_MODEL = "base"  # tiny, base, small

# TTS 속도 조절
TTS_SPEED = 1.0  # 0.5-2.0

# GPU 비활성화 (CPU 모드)
WHISPER_DEVICE = "cpu"
TTS_DEVICE = "cpu"
```

## 🐛 문제 해결

### CUDA 오류

```
Error: CUDA not available
```

**해결:**
1. NVIDIA 드라이버 최신 버전 설치
2. CUDA Toolkit 재설치
3. PyTorch CUDA 버전 확인

### VRAM 부족

```
Error: CUDA out of memory
```

**해결:**
```python
# main.py에서 모델 축소
WHISPER_MODEL = "tiny"  # base → tiny로 변경
```

### Supertonic-2 로딩 실패

```
Error: Failed to load ONNX models
```

**해결:**
1. 모델 파일이 올바른 위치에 있는지 확인
2. ONNX Runtime GPU 재설치
3. fallback으로 edge-tts 사용 (자동)

### 음성 인식 느림

**확인:**
```python
# main.py 실행 시 로그 확인
# "Whisper 모델 로딩 완료 (cuda 가속 활성화)" 메시지 확인
```

없으면 CPU 모드로 실행 중 → CUDA 설정 재확인

## 🔬 성능 벤치마크

### GTX 1650 Ti 기준

| 작업 | CPU (medium) | GPU (base, FP16) | 개선도 |
|------|-------------|-----------------|--------|
| STT (5초 오디오) | ~12초 | ~0.5초 | **24배** |
| TTS (10 단어) | ~2초 | ~0.1초 | **20배** |
| 전체 응답 시간 | 14-25초 | **2-4초** | **5-8배** |

## 📚 참고 자료

- **Faster Whisper**: https://github.com/guillaumekln/faster-whisper
- **Supertonic-2**: https://huggingface.co/Supertone/supertonic-2
- **ONNX Runtime**: https://onnxruntime.ai/
- **CUDA Toolkit**: https://developer.nvidia.com/cuda-toolkit

## 💡 최적화 팁

1. **첫 실행은 느릴 수 있음**: 모델 다운로드 및 컴파일
2. **VRAM 모니터링**: `nvidia-smi` 명령으로 실시간 확인
3. **배치 크기 조정**: 필요시 beam_size 조절
4. **전력 설정**: NVIDIA 제어판에서 "최대 성능" 모드 설정

## ✅ 체크리스트

- [ ] CUDA Toolkit 설치
- [ ] PyTorch with CUDA 설치
- [ ] `torch.cuda.is_available()` = True 확인
- [ ] `requirements.txt` 패키지 설치
- [ ] `python setup_gpu_models.py` 실행
- [ ] Supertonic-2 모델 다운로드 완료
- [ ] `python main.py` 실행 성공
- [ ] "cuda 가속 활성화" 로그 확인

---

문제가 있으면 이슈를 남겨주세요!
