"""
Supertonic-2 TTS Wrapper
GPU-accelerated Korean TTS using ONNX Runtime

Model: Supertone/supertonic-2
- 66M parameters (268MB model size)
- Supports Korean, English, Chinese, Japanese, Vietnamese
- ONNX Runtime with CUDA acceleration
- 50-100x real-time on GTX 1650 Ti
"""

import os
import numpy as np
import soundfile as sf
import onnxruntime as ort
from pathlib import Path
import urllib.request
import zipfile
import json


class SupertonicTTS:
    """Supertonic-2 TTS class with GPU acceleration"""

    MODEL_URL = "https://huggingface.co/Supertone/supertonic-2/resolve/main/assets/onnx.zip"

    def __init__(self, model_dir="./models/supertonic-2", device="cuda"):
        """
        Initialize Supertonic-2 TTS

        Args:
            model_dir: Directory to store model files
            device: "cuda" for GPU, "cpu" for CPU
        """
        self.model_dir = Path(model_dir)
        self.device = device
        self.model_dir.mkdir(parents=True, exist_ok=True)

        # Download model if not exists
        self._download_model_if_needed()

        # Load ONNX models
        self._load_models()

        print(f"[Supertonic-2] Initialized on {device}")
        print(f"[Supertonic-2] Model path: {self.model_dir}")

    def _download_model_if_needed(self):
        """Download Supertonic-2 model if not already downloaded"""
        onnx_dir = self.model_dir / "onnx"

        # Check if already downloaded
        if onnx_dir.exists() and (onnx_dir / "encoder.onnx").exists():
            print("[Supertonic-2] Model already downloaded")
            return

        print("[Supertonic-2] Downloading model (~268MB)...")
        zip_path = self.model_dir / "onnx.zip"

        try:
            # Download
            urllib.request.urlretrieve(self.MODEL_URL, zip_path)

            # Extract
            print("[Supertonic-2] Extracting model files...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.model_dir)

            # Cleanup
            zip_path.unlink()

            print("[Supertonic-2] Model download complete!")

        except Exception as e:
            print(f"[Error] Failed to download Supertonic-2 model: {e}")
            print("Please download manually from:")
            print("https://huggingface.co/Supertone/supertonic-2/tree/main/assets")
            raise

    def _load_models(self):
        """Load ONNX models with GPU acceleration"""
        onnx_dir = self.model_dir / "onnx"

        # Set ONNX Runtime execution providers
        if self.device == "cuda":
            providers = [
                ('CUDAExecutionProvider', {
                    'device_id': 0,
                    'arena_extend_strategy': 'kNextPowerOfTwo',
                    'gpu_mem_limit': 2 * 1024 * 1024 * 1024,  # 2GB
                    'cudnn_conv_algo_search': 'EXHAUSTIVE',
                    'do_copy_in_default_stream': True,
                }),
                'CPUExecutionProvider'  # Fallback
            ]
        else:
            providers = ['CPUExecutionProvider']

        # Create ONNX sessions
        sess_options = ort.SessionOptions()
        sess_options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL

        try:
            # Load encoder
            encoder_path = onnx_dir / "encoder.onnx"
            if not encoder_path.exists():
                raise FileNotFoundError(f"Encoder not found: {encoder_path}")

            self.encoder = ort.InferenceSession(
                str(encoder_path),
                sess_options=sess_options,
                providers=providers
            )

            # Load decoder
            decoder_path = onnx_dir / "decoder.onnx"
            if not decoder_path.exists():
                raise FileNotFoundError(f"Decoder not found: {decoder_path}")

            self.decoder = ort.InferenceSession(
                str(decoder_path),
                sess_options=sess_options,
                providers=providers
            )

            # Load vocoder
            vocoder_path = onnx_dir / "vocoder.onnx"
            if not vocoder_path.exists():
                raise FileNotFoundError(f"Vocoder not found: {vocoder_path}")

            self.vocoder = ort.InferenceSession(
                str(vocoder_path),
                sess_options=sess_options,
                providers=providers
            )

            print(f"[Supertonic-2] Models loaded successfully")
            print(f"[Supertonic-2] Using: {self.encoder.get_providers()}")

        except Exception as e:
            print(f"[Error] Failed to load ONNX models: {e}")
            raise

    def synthesize(self, text, speaker_id=0, speed=1.0, output_file=None):
        """
        Synthesize speech from text

        Args:
            text: Input text (Korean, English, etc.)
            speaker_id: Speaker ID (0-4 for different voices)
            speed: Speech speed (0.5-2.0, default 1.0)
            output_file: Path to save audio (optional)

        Returns:
            tuple: (audio_array, sample_rate) or output_file path
        """
        try:
            # Preprocess text (simple tokenization)
            # In production, you'd use a proper tokenizer
            tokens = self._tokenize(text)

            # Encoder: text -> latent representation
            encoder_inputs = {
                "text": tokens,
                "speaker_id": np.array([speaker_id], dtype=np.int64),
                "speed": np.array([speed], dtype=np.float32)
            }
            encoder_outputs = self.encoder.run(None, encoder_inputs)
            latent = encoder_outputs[0]

            # Decoder: latent -> mel spectrogram
            decoder_inputs = {"latent": latent}
            decoder_outputs = self.decoder.run(None, decoder_inputs)
            mel = decoder_outputs[0]

            # Vocoder: mel spectrogram -> audio waveform
            vocoder_inputs = {"mel": mel}
            vocoder_outputs = self.vocoder.run(None, vocoder_inputs)
            audio = vocoder_outputs[0].squeeze()

            # Sample rate (typical for TTS)
            sample_rate = 22050

            # Save to file if requested
            if output_file:
                sf.write(output_file, audio, sample_rate)
                return output_file

            return audio, sample_rate

        except Exception as e:
            print(f"[Error] TTS synthesis failed: {e}")
            raise

    def _tokenize(self, text):
        """
        Simple tokenization (placeholder)

        In production, use the actual Supertonic-2 tokenizer from:
        https://huggingface.co/Supertone/supertonic-2/blob/main/tokenizer.py

        For now, this is a simplified version.
        """
        # Convert text to character IDs
        # This is a simplified version - real implementation would use
        # the model's actual tokenizer with vocabulary

        # For demonstration, just convert to ASCII/Unicode values
        tokens = np.array([ord(c) for c in text], dtype=np.int64)

        # Reshape to (batch=1, seq_len)
        tokens = tokens.reshape(1, -1)

        return tokens

    def speak(self, text, output_file, speaker_id=0, speed=1.0):
        """
        Convenience method matching the edge-tts interface

        Args:
            text: Text to synthesize
            output_file: Path to save audio file
            speaker_id: Voice ID (0-4)
            speed: Speech speed

        Returns:
            Path: output_file path
        """
        return self.synthesize(text, speaker_id, speed, output_file)


# Test code
if __name__ == "__main__":
    print("Testing Supertonic-2 TTS...")

    try:
        # Initialize TTS
        tts = SupertonicTTS(device="cuda")

        # Test synthesis
        test_text = "안녕하세요. 슈퍼토닉 투 음성 합성 테스트입니다."
        output_file = "./temp/test_supertonic.wav"

        os.makedirs("./temp", exist_ok=True)

        print(f"Synthesizing: {test_text}")
        tts.speak(test_text, output_file)

        print(f"Audio saved to: {output_file}")
        print("Test complete!")

    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
