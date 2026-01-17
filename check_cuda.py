import torch
import onnxruntime as ort

print("="*60)
print("CUDA 확인")
print("="*60)
print(f"PyTorch 버전: {torch.__version__}")
print(f"CUDA 사용 가능: {torch.cuda.is_available()}")

if torch.cuda.is_available():
    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"CUDA 버전: {torch.version.cuda}")
    vram = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    print(f"VRAM: {vram:.1f} GB")
else:
    print("CUDA를 사용할 수 없습니다!")

print("\n" + "="*60)
print("ONNX Runtime 확인")
print("="*60)
print(f"ONNX Runtime 버전: {ort.__version__}")
providers = ort.get_available_providers()
print(f"Providers: {', '.join(providers)}")

if 'CUDAExecutionProvider' in providers:
    print("✓ CUDA Execution Provider 사용 가능!")
else:
    print("✗ CUDA Execution Provider 없음")
