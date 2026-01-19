"""
Hey Claude - AI Voice Assistant
Windows 환경에서 동작하는 Python 기반 AI 음성 비서

동작 흐름:
1. Wake word "헤이 클로드" 감지
2. 사용자 음성을 STT로 텍스트 변환
3. Claude CLI로 응답 생성
4. TTS로 음성 응답
"""

# Hugging Face Hub 심볼릭 링크 경고 비활성화
import os
os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'

# 환경 변수 로드
from dotenv import load_dotenv
load_dotenv()  # .env 파일 로드

import asyncio
import numpy as np
import sounddevice as sd
import soundfile as sf
from faster_whisper import WhisperModel
import edge_tts
import subprocess
import threading
import signal
import sys
import time
from pathlib import Path
from pynput import keyboard
import json
from datetime import datetime
import pvporcupine
import struct
import requests


# =============================================================================
# Configuration
# =============================================================================

class Config:
    """전역 설정"""

    # 오디오 설정
    SAMPLE_RATE = 16000
    CHANNELS = 1
    CHUNK_SIZE = 1280  # 80ms @ 16kHz
    DTYPE = 'int16'

    # Wake Word 설정
    WAKE_WORD_THRESHOLD = 0.5  # 0.3~0.5 사이로 조정 가능

    # 디버그 설정
    DEBUG_WAKE_WORD = False  # Wake word 디버그 로그 출력 (문제 있을 때만 True)

    # Whisper STT 설정 (GTX 1650 Ti 4GB VRAM 최적화)
    WHISPER_MODEL = "small"  # small 모델 (한글 정확도 향상, base보다 정확)
    WHISPER_LANGUAGE = "ko"
    WHISPER_DEVICE = "cpu"  # GPU 가속 (GTX 1650 Ti) - cuBLAS 이슈로 임시 CPU
    WHISPER_COMPUTE_TYPE = "int8"  # GPU 최적화 (FP16) - CPU용 int8
    WHISPER_VAD_FILTER = True  # VAD 필터 활성화 (노이즈 제거)
    WHISPER_BEAM_SIZE = 5  # 빔 서치 크기
    WHISPER_BEST_OF = 3  # 여러 후보 중 최선 선택 (정확도 향상)
    WHISPER_TEMPERATURE = 0.0  # 결정적 출력 (hallucination 방지)

    # 대화 메모리 설정
    MEMORY_MAX_TURNS = 5  # 최근 N개 대화 기억
    MEMORY_ENABLED = True  # 메모리 기능 활성화

    # TTS 설정
    TTS_ENGINE = "edge"  # "supertonic" (GPU 가속), "edge" (온라인), "auto" (자동 선택)
    TTS_DEVICE = "cuda"  # GPU 사용 (Supertonic-2용)
    TTS_SPEAKER_ID = 0  # Supertonic-2 목소리 (0-4)
    TTS_SPEED = 1.2  # 속도 (1.0 = 보통, 1.2 = 빠르게)

    # Edge TTS 폴백 설정
    TTS_VOICE = "ko-KR-SunHiNeural"  # 한국어 여성 목소리 (자연스러움)
    TTS_RATE = "+30%"  # 속도 조절 (-50% ~ +50%)
    TTS_VOLUME = "+0%"
    TTS_PITCH = "+0Hz"  # 음높이 조절

    # 경로 설정
    MODELS_DIR = Path("./models")
    TEMP_DIR = Path("./temp")
    ASSETS_DIR = Path("./assets")
    LOGS_DIR = Path("./logs")
    ACTIVATION_SOUND = ASSETS_DIR / "activation.wav"
    USER_PROFILE = Path("./user_profile.md")

    # VAD 설정 (음성 활동 감지)
    SILENCE_THRESHOLD = 100  # 에너지 임계값
    SILENCE_CHUNKS = 30  # 약 2.4초 (30 * 80ms)

    # Claude 설정
    CLAUDE_TIMEOUT = 60  # 초
    CLAUDE_MODEL = "claude-haiku-4-5"  # Haiku 4.5 - 최신, Sonnet 4급 성능, 2배 빠름

    # Porcupine Wake Word 설정
    # API 키는 .env 파일에서 로드 (https://console.picovoice.ai/ 에서 발급)
    # 로컬: .env 파일에 PORCUPINE_ACCESS_KEY=your_key
    # GitHub Actions: Repository secrets에 PORCUPINE_ACCESS_KEY 설정
    PORCUPINE_ACCESS_KEY = os.getenv("PORCUPINE_ACCESS_KEY", "")
    PORCUPINE_KEYWORDS = ["jarvis"]  # alexa, computer, jarvis, hey google 등
    PORCUPINE_SENSITIVITIES = [0.3]  # 0.0~1.0, 낮을수록 민감 (기본값 0.5)


# =============================================================================
# Audio Manager
# =============================================================================

class AudioManager:
    """오디오 입출력 관리 클래스"""

    def __init__(self, config):
        self.config = config
        self.stream = None
        self.is_playing = False

    def start_stream(self, callback):
        """마이크 스트림 시작"""
        try:
            self.stream = sd.InputStream(
                samplerate=self.config.SAMPLE_RATE,
                channels=self.config.CHANNELS,
                dtype=self.config.DTYPE,
                blocksize=self.config.CHUNK_SIZE,
                callback=callback
            )
            self.stream.start()
        except sd.PortAudioError as e:
            print(f"\n[오류] 마이크 접근 실패: {e}")
            print("\n해결 방법:")
            print("1. 마이크가 연결되어 있는지 확인하세요")
            print("2. Windows 설정 > 개인정보 > 마이크 권한을 확인하세요")
            print("3. 다른 프로그램이 마이크를 사용 중인지 확인하세요")
            sys.exit(1)
        except Exception as e:
            print(f"\n[오류] 오디오 스트림 시작 실패: {e}")
            sys.exit(1)

    def stop_stream(self):
        """스트림 종료"""
        if self.stream:
            self.stream.stop()
            self.stream.close()

    def play_file(self, file_path):
        """오디오 파일 재생"""
        if not Path(file_path).exists():
            return

        self.is_playing = True
        try:
            data, fs = sf.read(file_path)
            sd.play(data, fs)
            sd.wait()
        except Exception as e:
            print(f"[경고] 오디오 재생 오류: {e}")
        finally:
            self.is_playing = False

    def play_beep(self):
        """활성화 알림 비프음 재생 (딩동 효과)"""
        self.is_playing = True
        try:
            # 두 번 비프음 (딩-동 느낌으로 더 눈에 띄게)

            # 첫 번째 비프 (높은 음, 딩)
            duration1 = 0.15
            freq1 = 880  # A5
            t1 = np.linspace(0, duration1, int(self.config.SAMPLE_RATE * duration1))
            beep1 = np.sin(2 * np.pi * freq1 * t1) * 0.6  # 볼륨 높임

            # 짧은 간격
            gap = np.zeros(int(self.config.SAMPLE_RATE * 0.05))

            # 두 번째 비프 (더 높은 음, 동)
            duration2 = 0.2
            freq2 = 1100  # ~C#6
            t2 = np.linspace(0, duration2, int(self.config.SAMPLE_RATE * duration2))
            beep2 = np.sin(2 * np.pi * freq2 * t2) * 0.6

            # 페이드 인/아웃 적용
            fade1 = int(0.02 * self.config.SAMPLE_RATE)
            fade2 = int(0.03 * self.config.SAMPLE_RATE)
            beep1[:fade1] *= np.linspace(0, 1, fade1)
            beep1[-fade1:] *= np.linspace(1, 0, fade1)
            beep2[:fade2] *= np.linspace(0, 1, fade2)
            beep2[-fade2:] *= np.linspace(1, 0, fade2)

            # 합치기
            wave = np.concatenate([beep1, gap, beep2])

            sd.play(wave, self.config.SAMPLE_RATE)
            sd.wait()

            print("[*] 비프!")  # 콘솔에도 표시

        except Exception as e:
            print(f"[경고] 비프음 재생 오류: {e}")
            # 폴백: 시스템 비프
            try:
                import winsound
                winsound.Beep(880, 150)
                winsound.Beep(1100, 200)
            except:
                pass
        finally:
            self.is_playing = False


# =============================================================================
# Porcupine Wake Word Detector
# =============================================================================

class PorcupineWakeWord:
    """Porcupine를 사용한 wake word 감지"""

    def __init__(self, config):
        self.config = config
        self.porcupine = None
        self.audio_buffer = np.array([], dtype=np.int16)
        self.frame_length = 512  # 기본값
        self.last_debug_time = 0  # 마지막 디버그 로그 시간

        try:
            print("Porcupine Wake Word 엔진 초기화 중...")

            # API 키 확인
            if not self.config.PORCUPINE_ACCESS_KEY:
                print("\n[경고] Porcupine API 키가 설정되지 않았습니다.")
                print("무료 API 키를 발급받으세요: https://console.picovoice.ai/")
                print("발급 후 main.py의 Config.PORCUPINE_ACCESS_KEY에 입력하세요")
                print("\n임시로 스페이스바 활성화 모드로 전환합니다...")
                self.fallback_to_keyboard()
                return

            # Porcupine 초기화
            self.porcupine = pvporcupine.create(
                access_key=self.config.PORCUPINE_ACCESS_KEY,
                keywords=self.config.PORCUPINE_KEYWORDS,
                sensitivities=self.config.PORCUPINE_SENSITIVITIES
            )

            # Porcupine의 프레임 길이 가져오기
            self.frame_length = self.porcupine.frame_length
            print(f"Wake Word 감지 준비 완료: {', '.join(self.config.PORCUPINE_KEYWORDS)}")
            print(f"민감도: {self.config.PORCUPINE_SENSITIVITIES[0]} (낮을수록 쉽게 감지)")
            print(f"Porcupine 프레임 길이: {self.frame_length} 샘플")
            if self.config.DEBUG_WAKE_WORD:
                print(f"[디버그] Wake word 디버깅 활성화")

        except Exception as e:
            print(f"[오류] Porcupine 초기화 실패: {e}")
            print("스페이스바 활성화 모드로 전환합니다...")
            self.fallback_to_keyboard()

    def fallback_to_keyboard(self):
        """키보드 모드로 폴백"""
        self.keyboard_mode = True
        self.activated = False
        self.listener = keyboard.Listener(on_press=self._on_key_press)
        self.listener.start()
        print("스페이스바를 눌러서 비서를 활성화하세요")

    def _on_key_press(self, key):
        """키보드 입력 핸들러"""
        try:
            if key == keyboard.Key.space:
                self.activated = True
        except AttributeError:
            pass

    def detect(self, audio_chunk):
        """오디오 청크에서 wake word 감지

        Args:
            audio_chunk: int16 numpy array

        Returns:
            bool: wake word가 감지되었는지 여부
        """
        if not self.porcupine:
            # 키보드 모드
            if hasattr(self, 'activated') and self.activated:
                self.activated = False
                return True
            return False

        try:
            # 버퍼에 새 오디오 추가
            self.audio_buffer = np.append(self.audio_buffer, audio_chunk)

            # 프레임 길이만큼 데이터가 모일 때까지 대기
            while len(self.audio_buffer) >= self.frame_length:
                # 프레임 추출
                frame = self.audio_buffer[:self.frame_length]
                self.audio_buffer = self.audio_buffer[self.frame_length:]

                # 오디오 레벨 디버그 (1초에 1번)
                if self.config.DEBUG_WAKE_WORD:
                    current_time = time.time()
                    if current_time - self.last_debug_time >= 1.0:  # 1초마다
                        audio_level = np.abs(frame).mean()
                        if audio_level > 50:  # 의미있는 오디오만 로그
                            print(f"[디버그] 오디오 레벨: {audio_level:.1f}, 버퍼: {len(self.audio_buffer)}")
                        self.last_debug_time = current_time

                # Wake word 감지
                keyword_index = self.porcupine.process(frame)

                if self.config.DEBUG_WAKE_WORD and keyword_index >= 0:
                    print(f"[디버그] Wake word 감지! 키워드 인덱스: {keyword_index}")

                if keyword_index >= 0:
                    return True

            return False

        except Exception as e:
            print(f"[경고] Wake word 감지 오류: {e}")
            return False

    def stop(self):
        """리소스 정리"""
        if self.porcupine:
            self.porcupine.delete()
        if hasattr(self, 'listener'):
            self.listener.stop()


# =============================================================================
# Speech to Text
# =============================================================================

class SpeechToText:
    """음성을 텍스트로 변환하는 클래스"""

    def __init__(self, config):
        self.config = config
        try:
            print(f"Whisper 모델 로딩 중 (모델: {self.config.WHISPER_MODEL}, 디바이스: {self.config.WHISPER_DEVICE})...")
            self.model = WhisperModel(
                self.config.WHISPER_MODEL,
                device=self.config.WHISPER_DEVICE,
                compute_type=self.config.WHISPER_COMPUTE_TYPE,
                download_root=str(self.config.MODELS_DIR)
            )
            print(f"Whisper 모델 로딩 완료 ({self.config.WHISPER_DEVICE} 가속 활성화)")
        except Exception as e:
            print(f"\n[오류] Whisper 모델 로딩 실패: {e}")
            print("\n해결 방법:")
            print("1. 인터넷 연결을 확인하세요 (첫 실행 시 모델 다운로드, ~500MB)")
            print("2. models/ 디렉토리에 쓰기 권한이 있는지 확인하세요")
            print("3. 디스크 공간이 충분한지 확인하세요 (최소 1GB)")
            raise

    def transcribe(self, audio_data):
        """오디오 데이터를 텍스트로 변환

        Args:
            audio_data: int16 numpy array

        Returns:
            str: 인식된 텍스트
        """
        try:
            # int16 -> float32 변환
            audio_float = audio_data.astype(np.float32) / 32768.0

            # 한국어 컨텍스트 힌트 (자주 사용되는 단어와 문장 패턴)
            initial_prompt = """안녕하세요. 오늘 날씨 어때요? 현재 시간 알려줘.
            주식 시세, 삼성전자, 카카오, 네이버, 코나아이, LG에너지솔루션.
            tool.cocy.io, game.cocy.io에 앱 만들어줘.
            타이머, 스톱워치, 계산기, 메모장, 할일 목록, QR코드, 테트리스.
            오늘 뉴스, 일정, 알람, 미리 알림, 검색해줘.
            프로그래밍, 코딩, 파이썬, 자바스크립트, 리액트.
            성남시, 분당구, 서울, 강남, 판교."""

            # Whisper로 변환 (정확도 최대화 설정)
            segments, info = self.model.transcribe(
                audio_float,
                language=self.config.WHISPER_LANGUAGE,
                beam_size=self.config.WHISPER_BEAM_SIZE,
                best_of=self.config.WHISPER_BEST_OF,  # 여러 후보 중 최선 선택
                temperature=self.config.WHISPER_TEMPERATURE,  # 결정론적 결과
                initial_prompt=initial_prompt,  # 한국어 컨텍스트 힌트
                vad_filter=self.config.WHISPER_VAD_FILTER,
                vad_parameters={
                    "threshold": 0.3,  # 더 민감하게 (0.35 → 0.3)
                    "min_speech_duration_ms": 100,  # 짧은 발화도 인식 (150 → 100)
                    "max_speech_duration_s": float('inf'),
                    "speech_pad_ms": 200  # 발화 전후 여유 (끊김 방지)
                },
                condition_on_previous_text=False,  # hallucination 방지
                compression_ratio_threshold=2.4,
                log_prob_threshold=-1.0,
                no_speech_threshold=0.5  # 무음 감지 더 관대하게 (0.6 → 0.5)
            )

            # 모든 세그먼트를 합쳐서 텍스트 생성
            text = " ".join([segment.text for segment in segments])
            return text.strip()

        except Exception as e:
            print(f"[오류] 음성 인식 실패: {e}")
            return ""


# =============================================================================
# Claude Interface
# =============================================================================

class ConversationLogger:
    """대화 로깅 클래스"""

    def __init__(self, config):
        self.config = config
        self.config.LOGS_DIR.mkdir(exist_ok=True)

    def log_conversation(self, user_input, assistant_response):
        """대화 내용을 날짜별 로그 파일에 기록"""
        today = datetime.now().strftime("%Y-%m-%d")
        log_file = self.config.LOGS_DIR / f"{today}.json"

        # 로그 엔트리
        entry = {
            "timestamp": datetime.now().isoformat(),
            "user": user_input,
            "assistant": assistant_response
        }

        # 기존 로그 읽기 또는 새로 생성
        if log_file.exists():
            with open(log_file, 'r', encoding='utf-8') as f:
                logs = json.load(f)
        else:
            logs = []

        # 새 엔트리 추가
        logs.append(entry)

        # 저장
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(logs, f, ensure_ascii=False, indent=2)


class ClaudeInterface:
    """Claude CLI 인터페이스 클래스 (대화 메모리 지원)"""

    def __init__(self, config):
        self.config = config
        self.logger = ConversationLogger(config)
        self.user_profile = self._load_user_profile()
        self.conversation_history = []  # 대화 히스토리 저장

    def _format_history(self):
        """대화 히스토리를 문자열로 포맷"""
        if not self.conversation_history or not self.config.MEMORY_ENABLED:
            return ""

        history_str = "\n\n[이전 대화 기록]\n"
        for i, turn in enumerate(self.conversation_history[-self.config.MEMORY_MAX_TURNS:], 1):
            history_str += f"사용자: {turn['user']}\n"
            history_str += f"AI: {turn['assistant']}\n"
            if i < len(self.conversation_history):
                history_str += "---\n"
        return history_str

    def _add_to_history(self, user_input, assistant_response):
        """대화를 히스토리에 추가"""
        if not self.config.MEMORY_ENABLED:
            return

        self.conversation_history.append({
            'user': user_input,
            'assistant': assistant_response
        })

        # 최대 개수 유지
        if len(self.conversation_history) > self.config.MEMORY_MAX_TURNS:
            self.conversation_history = self.conversation_history[-self.config.MEMORY_MAX_TURNS:]

    def clear_history(self):
        """대화 히스토리 초기화"""
        self.conversation_history = []
        print("[메모리] 대화 히스토리가 초기화되었습니다.")

    def _load_user_profile(self):
        """사용자 프로필 로드"""
        try:
            if self.config.USER_PROFILE.exists():
                with open(self.config.USER_PROFILE, 'r', encoding='utf-8') as f:
                    return f.read()
        except Exception as e:
            print(f"[경고] 사용자 프로필 로드 실패: {e}")
        return ""

    def _send_to_central_server(self, command):
        """중앙 서버로 명령 전달

        Args:
            command: 사용자 명령

        Returns:
            str: 음성 응답 텍스트
        """
        try:
            print(f"\n[중앙 서버] 명령 전송: {command}")

            # 중앙 서버로 POST 요청
            response = requests.post(
                "http://localhost:5000/api/command",
                json={
                    "command": command,
                    "source": "voice"
                },
                timeout=10
            )

            if response.status_code != 200:
                return "서버에 연결할 수 없어요. 서버가 실행 중인지 확인해주세요."

            result = response.json()

            if not result.get('success'):
                error = result.get('error', '알 수 없는 오류')
                return f"명령 처리 중 오류가 발생했어요. {error}"

            task_id = result.get('task_id')
            command_type = result.get('command_type')
            app_name = result.get('parsed_command', {}).get('app_name', '')

            print(f"[중앙 서버] 작업 ID: {task_id}")
            print(f"[중앙 서버] 명령 타입: {command_type}")

            # 명령 타입에 따른 응답
            if command_type == "CREATE_APP":
                return f"{app_name} 앱 생성을 시작했어요. 백그라운드에서 자동으로 처리됩니다. 완료되면 tool.cocy.io나 game.cocy.io에서 확인할 수 있어요."

            elif command_type == "MODIFY_APP":
                return f"{app_name} 앱 수정을 시작했어요. 잠시만 기다려주세요."

            elif command_type == "QUERY":
                # 일반 질문은 Claude CLI로 처리하도록 반환
                return None  # None을 반환하면 기존 로직으로 처리

            else:
                return "명령을 이해했어요. 처리 중입니다."

        except requests.exceptions.ConnectionError:
            return "중앙 서버에 연결할 수 없어요. 서버를 먼저 실행해주세요."
        except requests.exceptions.Timeout:
            return "서버 응답 시간이 초과되었어요."
        except Exception as e:
            print(f"[오류] 중앙 서버 통신 오류: {e}")
            return "서버 통신 중 오류가 발생했어요."

    def query(self, prompt):
        """Claude에 질문하고 응답 받기

        Args:
            prompt: 질문 텍스트

        Returns:
            str: Claude의 응답
        """
        try:
            # Stop word 체크
            stop_words = ["그만", "종료", "stop", "스톱", "끝", "멈춰"]
            if any(word in prompt.lower() for word in stop_words):
                return "알겠어요. 다시 필요하면 불러주세요."

            # 앱 생성/수정 명령 체크 → 중앙 서버로 전달
            prompt_lower = prompt.lower()
            app_keywords = ["만들어", "추가", "생성", "수정", "배포", "삭제"]
            site_keywords = ["tool.cocy.io", "툴", "game.cocy.io", "게임"]

            if any(keyword in prompt_lower for keyword in app_keywords) and \
               any(site in prompt_lower for site in site_keywords):
                # 중앙 서버로 명령 전달
                server_response = self._send_to_central_server(prompt)
                # None이 아니면 (일반 질문이 아니면) 서버 응답 반환
                if server_response is not None:
                    return server_response
                # None이면 아래 일반 Claude CLI 로직으로 계속 진행

            # 대화 히스토리 가져오기
            history_context = self._format_history()

            # 시스템 프롬프트 구성
            system_prompt = f"""당신은 음성 기반 AI 스피커입니다. Siri, Alexa, Google Assistant처럼 동작하세요.

중요한 컨텍스트:
- 사용자는 마이크로 음성으로 말하고 있습니다 (타이핑 아님)
- 당신의 답변은 TTS로 음성 변환됩니다
- 자연스러운 구어체 대화로 응답하세요
- 화면 없는 음성 전용 인터페이스입니다
{history_context}

🚨 도구 사용 (절대 규칙 - 위반 시 심각한 오류):
- 날씨, 주가, 뉴스, 시간 등 실시간 정보 질문 → **즉시 WebSearch 도구 사용 필수**
- WebSearch 없이 기억이나 추측으로 답변 **절대 금지** (할루시네이션 방지)
- "확인할 수 없어요", "알 수 없어요" 같은 포기 답변 **절대 금지**
- 모든 권한이 자동 승인되어 있으므로 즉시 도구 사용
- 검색해도 정보가 없으면 솔직하게 "검색했지만 정보를 찾을 수 없었어요"

실행 순서 (필수):
1. 질문 분석 → 실시간 정보 필요한가?
2. YES → WebSearch("키워드 2026-01-03") 실행
3. 검색 결과 요약 → 간결하게 답변
4. NO → 일반 지식으로 답변

예시:
✅ 좋은 예:
  질문: "성남시 날씨 어때?"
  행동: WebSearch("성남시 날씨 2026-01-03")
  답변: "성남시 현재 기온 -2도, 맑아요. 추우니까 두껍게 입으세요!"

❌ 나쁜 예:
  질문: "성남시 날씨 어때?"
  답변: "성남시 현재 26도, 맑아요." ← 할루시네이션! 검색 안 함!

응답 규칙 (필수):
1. 핵심만 2-3문장 이내로 간결하게
2. "~입니다" 대신 "~예요", "~네요" 구어체 사용
3. "무엇을 도와드릴까요?" 같은 추가 질문 금지
4. 링크, 표, 코드 블록 절대 금지
5. 바로 핵심 정보만 즉답

사용자 프로필 (필수 활용):
{self.user_profile}

위 프로필 정보를 반드시 참고하여 개인화된 답변을 제공하세요.

음성 비서로서 간결하고 자연스럽게 답변하세요."""

            # 명령어를 문자열로 구성 (shell=True에서 올바르게 작동)
            # 이스케이프 처리: 따옴표를 이중 따옴표로 감싸기
            escaped_prompt = prompt.replace('"', '\\"')
            escaped_system_prompt = system_prompt.replace('"', '\\"').replace('\n', ' ')

            cmd = f'claude -p "{escaped_prompt}" --dangerously-skip-permissions --model {self.config.CLAUDE_MODEL} --system-prompt "{escaped_system_prompt}"'

            print(f"\n[디버그] Claude CLI 호출:")
            print(f"  모델: {self.config.CLAUDE_MODEL}")
            print(f"  프롬프트: {prompt}")
            print(f"  시스템 프롬프트: {len(system_prompt)} 문자")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding='utf-8',
                timeout=self.config.CLAUDE_TIMEOUT,
                shell=True
            )

            if result.returncode != 0:
                stderr = result.stderr.strip()

                # 인증 오류 체크
                if "not authenticated" in stderr.lower() or "auth" in stderr.lower():
                    return "Claude CLI 인증이 필요합니다. 터미널에서 'claude auth login'을 실행해주세요."

                # API 오류 체크
                elif "api error" in stderr.lower():
                    return "Claude API 오류가 발생했습니다. 잠시 후 다시 시도해주세요."

                # 기타 오류
                else:
                    print(f"[경고] Claude 오류: {stderr}")
                    return "응답을 생성하는 중 오류가 발생했습니다."

            response = result.stdout.strip()

            # 디버그: 응답 출력
            print(f"\n[디버그] Claude 응답:")
            print(f"  응답 길이: {len(response)} 문자")
            print(f"  응답 첫 100자: {response[:100]}...")
            if result.stderr:
                print(f"  stderr: {result.stderr}")

            # 빈 응답 체크
            if not response:
                response = "죄송합니다. 응답을 받지 못했습니다."

            # 대화 로깅
            self.logger.log_conversation(prompt, response)

            # 대화 히스토리에 추가 (메모리 기능)
            self._add_to_history(prompt, response)

            return response

        except FileNotFoundError:
            response = "Claude CLI를 찾을 수 없습니다. Claude CLI가 설치되어 있고 PATH에 등록되어 있는지 확인해주세요."
            self.logger.log_conversation(prompt, response)
            return response
        except subprocess.TimeoutExpired:
            response = "응답 시간이 초과되었습니다. 다시 시도해주세요."
            self.logger.log_conversation(prompt, response)
            return response
        except Exception as e:
            print(f"[오류] Claude 호출 중 예외 발생: {e}")
            response = "오류가 발생했습니다."
            self.logger.log_conversation(prompt, response)
            return response


# =============================================================================
# Text to Speech
# =============================================================================

class TextToSpeech:
    """텍스트를 음성으로 변환하는 클래스 (Supertonic-2 GPU 가속 + edge-tts 폴백)"""

    def __init__(self, config):
        self.config = config
        self.config.TEMP_DIR.mkdir(exist_ok=True)
        self.engine = None
        self.supertonic_tts = None

        # TTS 엔진 초기화
        self._initialize_engine()

    def _initialize_engine(self):
        """TTS 엔진 초기화 (Supertonic-2 우선, edge-tts 폴백)"""
        if self.config.TTS_ENGINE in ["supertonic", "auto"]:
            try:
                # Supertonic-2 TTS 시도
                from supertonic_tts import SupertonicTTS
                print("Supertonic-2 TTS 로딩 중...")
                self.supertonic_tts = SupertonicTTS(
                    model_dir="./models/supertonic-2",
                    device=self.config.TTS_DEVICE
                )
                self.engine = "supertonic"
                print(f"✓ Supertonic-2 TTS 사용 ({self.config.TTS_DEVICE} 가속)")
                return
            except Exception as e:
                print(f"[경고] Supertonic-2 로딩 실패: {e}")
                if self.config.TTS_ENGINE == "supertonic":
                    print("edge-tts로 폴백합니다...")

        # Edge TTS 폴백
        print("Edge TTS 사용 (온라인)")
        self.engine = "edge"

    async def _synthesize_edge(self, text, output_file):
        """Edge TTS로 음성 합성"""
        try:
            communicate = edge_tts.Communicate(
                text,
                voice=self.config.TTS_VOICE,
                rate=self.config.TTS_RATE,
                volume=self.config.TTS_VOLUME,
                pitch=self.config.TTS_PITCH
            )
            await communicate.save(str(output_file))
        except Exception as e:
            print(f"[오류] Edge TTS 합성 실패: {e}")
            raise

    def _synthesize_supertonic(self, text, output_file):
        """Supertonic-2로 음성 합성"""
        try:
            self.supertonic_tts.speak(
                text,
                output_file=str(output_file),
                speaker_id=self.config.TTS_SPEAKER_ID,
                speed=self.config.TTS_SPEED
            )
        except Exception as e:
            print(f"[오류] Supertonic-2 합성 실패: {e}")
            raise

    def speak(self, text):
        """텍스트를 음성으로 변환하여 파일 경로 반환

        Args:
            text: 변환할 텍스트

        Returns:
            Path or None: 생성된 오디오 파일 경로 (실패 시 None)
        """
        try:
            # 파일 확장자: Supertonic은 .wav, Edge는 .mp3
            if self.engine == "supertonic":
                output_file = self.config.TEMP_DIR / "response.wav"
                self._synthesize_supertonic(text, output_file)
            else:
                output_file = self.config.TEMP_DIR / "response.mp3"
                asyncio.run(self._synthesize_edge(text, output_file))

            return output_file

        except Exception as e:
            print("[경고] TTS 실패. 텍스트로 표시합니다.")
            print(f"Claude: {text}")
            return None


# =============================================================================
# Voice Assistant Main Class
# =============================================================================

class VoiceAssistant:
    """메인 음성 비서 클래스"""

    class State:
        """상태 정의"""
        LISTENING = "listening"      # wake word 대기
        ACTIVATED = "activated"      # 활성화됨 (응답음 재생)
        RECORDING = "recording"      # 사용자 음성 녹음
        PROCESSING = "processing"    # STT + Claude 처리
        RESPONDING = "responding"    # TTS 응답 재생

    def __init__(self):
        self.config = Config()
        self.state = self.State.LISTENING

        # 디렉토리 생성
        self.config.MODELS_DIR.mkdir(exist_ok=True)
        self.config.TEMP_DIR.mkdir(exist_ok=True)
        self.config.ASSETS_DIR.mkdir(exist_ok=True)

        # 컴포넌트 초기화
        print("\n" + "="*50)
        print("Hey Claude 음성 비서 초기화 중...")
        print("="*50 + "\n")

        self.audio_manager = AudioManager(self.config)
        self.wake_word_detector = PorcupineWakeWord(self.config)
        self.stt = SpeechToText(self.config)
        self.claude = ClaudeInterface(self.config)
        self.tts = TextToSpeech(self.config)

        # 녹음 버퍼
        self.recording_buffer = []
        self.silence_counter = 0

        # 실행 플래그
        self.running = False

        # 시그널 핸들러 (Ctrl+C)
        signal.signal(signal.SIGINT, self.signal_handler)

        print("\n초기화 완료!\n")

    def signal_handler(self, sig, frame):
        """Ctrl+C 핸들러"""
        print("\n\n종료 중...")
        self.running = False
        self.audio_manager.stop_stream()
        self.wake_word_detector.stop()
        sys.exit(0)

    def audio_callback(self, indata, frames, time_info, status):
        """오디오 스트림 콜백 함수"""
        if status:
            print(f"[경고] 오디오 상태: {status}")

        # 재생 중이면 마이크 입력 무시
        if self.audio_manager.is_playing:
            return

        # 오디오 청크 추출
        audio_chunk = indata.copy().flatten()

        if self.state == self.State.LISTENING:
            # Wake word 감지
            if self.wake_word_detector.detect(audio_chunk):
                print("\n[Wake word 감지 - 비서 활성화!]")
                self.state = self.State.ACTIVATED
                threading.Thread(target=self.handle_activation, daemon=True).start()

        elif self.state == self.State.RECORDING:
            # 녹음 중
            self.recording_buffer.append(audio_chunk)

            # VAD: 음성 종료 감지 (에너지 기반)
            energy = np.abs(audio_chunk).mean()
            if energy < self.config.SILENCE_THRESHOLD:
                self.silence_counter += 1
            else:
                self.silence_counter = 0

            # 충분한 침묵 감지 시 녹음 종료
            if self.silence_counter >= self.config.SILENCE_CHUNKS:
                print("\n[음성 종료 감지]")
                self.state = self.State.PROCESSING
                threading.Thread(target=self.handle_processing, daemon=True).start()

    def handle_activation(self):
        """활성화 처리"""
        try:
            # 활성화 사운드 재생
            if self.config.ACTIVATION_SOUND.exists():
                self.audio_manager.play_file(self.config.ACTIVATION_SOUND)
            else:
                # 활성화 사운드 파일이 없으면 비프음 재생
                self.audio_manager.play_beep()

            # 녹음 준비
            self.recording_buffer = []
            self.silence_counter = 0
            self.state = self.State.RECORDING
            print("[듣는 중... 말씀해주세요]")

        except Exception as e:
            print(f"[오류] 활성화 처리 실패: {e}")
            self.state = self.State.LISTENING

    def handle_processing(self):
        """처리 단계: STT → Claude → TTS"""
        try:
            # 녹음된 오디오가 충분한지 확인
            if len(self.recording_buffer) < 10:  # 최소 10개 청크 (~0.8초)
                print("[경고] 녹음된 음성이 너무 짧습니다")
                self.state = self.State.LISTENING
                print("\n[대기 중...]")
                return

            # STT: 음성 → 텍스트
            print("[음성 인식 중...]")
            audio_data = np.concatenate(self.recording_buffer)
            user_text = self.stt.transcribe(audio_data)

            # 버퍼 정리
            self.recording_buffer = []

            if not user_text:
                print("[경고] 음성을 인식하지 못했습니다")
                self.state = self.State.LISTENING
                print("\n[대기 중...]")
                return

            print(f"\n사용자: {user_text}")

            # Claude 호출
            print("[Claude 응답 생성 중...]")
            response = self.claude.query(user_text)
            print(f"\nClaude: {response}\n")

            # TTS: 텍스트 → 음성
            print("[음성 합성 중...]")
            audio_file = self.tts.speak(response)

            # 음성 재생
            if audio_file:
                self.state = self.State.RESPONDING
                print("[재생 중...]")
                self.audio_manager.play_file(audio_file)

        except Exception as e:
            print(f"[오류] 처리 중 예외 발생: {e}")
            import traceback
            traceback.print_exc()

        finally:
            # 다시 대기 상태로
            self.state = self.State.LISTENING
            print("\n[대기 중...]")

    def run(self):
        """메인 실행 루프"""
        self.running = True

        print("=" * 50)
        print("Hey Claude 음성 비서")
        print("=" * 50)
        print(f"\nWake word: {', '.join(self.config.PORCUPINE_KEYWORDS) if self.config.PORCUPINE_ACCESS_KEY else 'Space key'}")
        print("종료하려면 Ctrl+C를 누르세요.\n")
        print("[대기 중...]\n")

        # 오디오 스트림 시작
        self.audio_manager.start_stream(self.audio_callback)

        try:
            # 메인 루프 (스트림은 백그라운드 콜백으로 동작)
            while self.running:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n\n종료 중...")
        finally:
            self.audio_manager.stop_stream()
            self.wake_word_detector.stop()
            print("종료되었습니다.")


# =============================================================================
# Main Entry Point
# =============================================================================

def main():
    """프로그램 시작점"""
    try:
        assistant = VoiceAssistant()
        assistant.run()
    except Exception as e:
        print(f"\n[치명적 오류] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
