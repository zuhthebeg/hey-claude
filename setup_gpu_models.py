"""
GPU Models Setup Script
Downloads and configures Supertonic-2 TTS for GTX 1650 Ti

Run this after installing requirements:
    pip install -r requirements.txt
    python setup_gpu_models.py
"""

import os
import sys
import urllib.request
import zipfile
from pathlib import Path
import subprocess


def check_cuda():
    """Check if CUDA is available"""
    print("\n" + "="*60)
    print("CUDA 확인")
    print("="*60)

    try:
        import torch
        if torch.cuda.is_available():
            device_name = torch.cuda.get_device_name(0)
            vram = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            print(f"✓ CUDA 사용 가능!")
            print(f"  GPU: {device_name}")
            print(f"  VRAM: {vram:.1f} GB")
            return True
        else:
            print("✗ CUDA를 사용할 수 없습니다")
            print("  NVIDIA GPU 드라이버와 CUDA Toolkit을 설치하세요")
            print("  https://developer.nvidia.com/cuda-downloads")
            return False
    except ImportError:
        print("✗ PyTorch가 설치되지 않았습니다")
        print("  pip install torch --index-url https://download.pytorch.org/whl/cu121")
        return False


def download_supertonic2():
    """Download Supertonic-2 ONNX model"""
    print("\n" + "="*60)
    print("Supertonic-2 TTS 모델 다운로드")
    print("="*60)

    model_dir = Path("./models/supertonic-2")
    model_dir.mkdir(parents=True, exist_ok=True)

    onnx_dir = model_dir / "assets" / "onnx"

    # Check if already downloaded
    if onnx_dir.exists() and len(list(onnx_dir.glob("*.onnx"))) > 0:
        print("✓ Supertonic-2 모델이 이미 다운로드되어 있습니다")
        print(f"  위치: {onnx_dir}")
        return True

    print("Supertonic-2 모델 다운로드 중... (~268MB)")
    print("이 작업은 몇 분 정도 소요될 수 있습니다")

    try:
        # Using git clone is easier than manual download
        print("\nHugging Face에서 모델 클론 중...")
        result = subprocess.run([
            "git", "clone",
            "https://huggingface.co/Supertone/supertonic-2",
            str(model_dir)
        ], capture_output=True, text=True)

        if result.returncode != 0:
            print(f"✗ Git 클론 실패: {result.stderr}")
            print("\n수동 다운로드 방법:")
            print("1. https://huggingface.co/Supertone/supertonic-2 방문")
            print("2. 'Files and versions' 탭 클릭")
            print("3. assets/onnx/ 폴더의 모든 .onnx 파일 다운로드")
            print(f"4. {onnx_dir} 에 저장")
            return False

        print("✓ Supertonic-2 모델 다운로드 완료!")
        print(f"  위치: {model_dir}")
        return True

    except FileNotFoundError:
        print("✗ Git이 설치되지 않았습니다")
        print("\n대안:")
        print("1. Git 설치: https://git-scm.com/downloads")
        print("또는")
        print("2. 수동 다운로드:")
        print("   https://huggingface.co/Supertone/supertonic-2/tree/main/assets/onnx")
        print(f"   위 파일들을 {onnx_dir} 에 저장하세요")
        return False

    except Exception as e:
        print(f"✗ 다운로드 실패: {e}")
        return False


def test_faster_whisper():
    """Test Faster Whisper with GPU"""
    print("\n" + "="*60)
    print("Faster Whisper GPU 테스트")
    print("="*60)

    try:
        from faster_whisper import WhisperModel

        print("Faster Whisper 모델 로딩 중 (base, GPU)...")
        model = WhisperModel("base", device="cuda", compute_type="float16")

        print("✓ Faster Whisper GPU 모드 정상 작동!")
        print(f"  모델: base")
        print(f"  디바이스: CUDA")
        print(f"  정밀도: float16")

        return True

    except Exception as e:
        print(f"✗ Faster Whisper 테스트 실패: {e}")
        print("\n해결 방법:")
        print("pip install faster-whisper")
        return False


def test_onnxruntime_gpu():
    """Test ONNX Runtime GPU"""
    print("\n" + "="*60)
    print("ONNX Runtime GPU 테스트")
    print("="*60)

    try:
        import onnxruntime as ort

        providers = ort.get_available_providers()
        print(f"사용 가능한 Execution Providers: {providers}")

        if 'CUDAExecutionProvider' in providers:
            print("✓ ONNX Runtime GPU 지원 활성화!")
            return True
        else:
            print("✗ CUDA Execution Provider를 사용할 수 없습니다")
            print("\n해결 방법:")
            print("pip uninstall onnxruntime")
            print("pip install onnxruntime-gpu")
            return False

    except ImportError:
        print("✗ ONNX Runtime가 설치되지 않았습니다")
        print("pip install onnxruntime-gpu")
        return False


def create_config_file():
    """Create configuration file for GPU models"""
    print("\n" + "="*60)
    print("설정 파일 생성")
    print("="*60)

    config_content = """# GPU 음성 비서 설정
# GTX 1650 Ti 4GB VRAM 최적화

# STT (Speech-to-Text)
STT_MODEL=base  # tiny, base, small (base 권장)
STT_DEVICE=cuda  # GPU 사용
STT_COMPUTE_TYPE=float16  # FP16 (VRAM 절약)

# TTS (Text-to-Speech)
TTS_ENGINE=supertonic-2  # 또는 edge-tts (fallback)
TTS_DEVICE=cuda  # GPU 사용
TTS_SPEAKER_ID=0  # 0-4 (목소리 선택)
TTS_SPEED=1.0  # 0.5-2.0 (속도 조절)

# VRAM 사용량 예상:
# - Faster Whisper (base, FP16): ~1GB
# - Supertonic-2 (ONNX): ~0.5GB
# - 총 사용량: ~1.5GB / 4GB (여유 충분)
"""

    config_file = Path(".env.gpu")
    with open(config_file, 'w', encoding='utf-8') as f:
        f.write(config_content)

    print(f"✓ 설정 파일 생성 완료: {config_file}")


def main():
    """Main setup function"""
    print("="*60)
    print("GPU 음성 비서 모델 설치")
    print("GTX 1650 Ti 4GB VRAM 최적화")
    print("="*60)

    all_ok = True

    # 1. CUDA 확인
    if not check_cuda():
        all_ok = False
        print("\n⚠ GPU를 사용할 수 없습니다. CPU 모드로 실행됩니다.")

    # 2. Faster Whisper 테스트
    if not test_faster_whisper():
        all_ok = False

    # 3. ONNX Runtime GPU 테스트
    if not test_onnxruntime_gpu():
        all_ok = False

    # 4. Supertonic-2 다운로드
    if not download_supertonic2():
        all_ok = False
        print("\n⚠ Supertonic-2 다운로드 실패. edge-tts를 fallback으로 사용합니다.")

    # 5. 설정 파일 생성
    create_config_file()

    # 결과
    print("\n" + "="*60)
    if all_ok:
        print("✓ 모든 설정 완료!")
        print("\n다음 명령으로 음성 비서를 실행하세요:")
        print("  python main.py")
    else:
        print("⚠ 일부 설정에 문제가 있습니다")
        print("\n위 메시지를 확인하고 문제를 해결한 후 다시 실행하세요")
    print("="*60)


if __name__ == "__main__":
    main()
