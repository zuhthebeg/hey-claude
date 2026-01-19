"""
명령 파서 (Command Parser)

사용자 명령을 분석하고 적절한 액션으로 변환합니다.
Claude CLI를 사용하여 자연어 명령을 구조화된 JSON으로 변환합니다.
"""

import json
import subprocess
from enum import Enum
from typing import Dict, List, Optional


class CommandType(Enum):
    """명령 타입"""
    CREATE_APP = "앱 생성"        # "타이머 앱 만들어줘"
    MODIFY_APP = "앱 수정"        # "타이머 앱에 소리 추가해줘"
    DEPLOY = "배포"               # "타이머 앱 배포해줘"
    QUERY = "일반 질문"           # "날씨 알려줘"
    DELETE_APP = "앱 삭제"        # "타이머 앱 삭제해줘"


class CommandParser:
    """명령 파서 클래스"""

    def __init__(self, claude_model: str = "claude-haiku-4-5", timeout: int = 30):
        """
        초기화

        Args:
            claude_model: 사용할 Claude 모델
            timeout: Claude CLI 타임아웃 (초)
        """
        self.claude_model = claude_model
        self.timeout = timeout

    def parse_command(self, text: str) -> Dict:
        """
        명령 파싱

        Args:
            text: 사용자 명령 텍스트

        Returns:
            파싱된 명령 정보:
            {
                "type": "CREATE_APP | MODIFY_APP | DEPLOY | QUERY | DELETE_APP",
                "target_site": "tool.cocy.io | game.cocy.io | null",
                "app_name": "string | null",
                "description": "string",
                "requirements": ["feature1", "feature2"]
            }
        """
        # Claude에게 명령 분석 요청
        prompt = f"""당신은 명령 분석 시스템입니다. 다음 사용자 명령을 분석하고 반드시 JSON 형식으로만 반환하세요. 다른 텍스트나 설명은 포함하지 마세요.

사용자 명령: "{text}"

분석 기준:
1. type: 명령의 종류 결정
   - "CREATE_APP": 새로운 앱/기능 생성 요청 (예: "만들어줘", "추가해줘", "생성해줘")
   - "MODIFY_APP": 기존 앱 수정 요청 (예: "수정해줘", "바꿔줘", "개선해줘")
   - "DEPLOY": 배포 요청 (예: "배포해줘", "올려줘")
   - "QUERY": 일반적인 질문 (예: "날씨 알려줘", "주가 알려줘")
   - "DELETE_APP": 앱 삭제 요청 (예: "삭제해줘", "지워줘")

2. target_site: 대상 사이트
   - "tool.cocy.io": 도구/유틸리티 앱
   - "game.cocy.io": 게임 앱
   - null: 사이트 지정 없음 (QUERY인 경우)

3. app_name: 앱 이름 (kebab-case로 변환)
   - 예: "포모도로 타이머" → "pomodoro-timer"
   - 예: "TODO 앱" → "todo-app"

4. description: 앱에 대한 간단한 설명

5. requirements: 앱의 주요 기능/요구사항 리스트

중요: 반드시 JSON만 출력하세요. 인사말이나 설명 없이 바로 JSON을 출력하세요.

응답 형식:
{{
  "type": "CREATE_APP",
  "target_site": "tool.cocy.io",
  "app_name": "app-name",
  "description": "앱 설명",
  "requirements": ["기능1", "기능2"]
}}

예시 1:
입력: "tool.cocy.io에 포모도로 타이머 만들어줘"
출력:
{{
  "type": "CREATE_APP",
  "target_site": "tool.cocy.io",
  "app_name": "pomodoro-timer",
  "description": "포모도로 기법 타이머 앱",
  "requirements": ["25분 작업 타이머", "5분 휴식 타이머", "알림 기능", "진행 상황 표시"]
}}

예시 2:
입력: "game.cocy.io에 2048 게임 추가해줘"
출력:
{{
  "type": "CREATE_APP",
  "target_site": "game.cocy.io",
  "app_name": "2048",
  "description": "2048 퍼즐 게임",
  "requirements": ["4x4 그리드", "타일 합치기", "점수 계산", "게임 오버 감지", "키보드 조작"]
}}

예시 3:
입력: "성남시 날씨 알려줘"
출력:
{{
  "type": "QUERY",
  "target_site": null,
  "app_name": null,
  "description": "성남시 날씨 정보 조회",
  "requirements": []
}}

이제 위의 명령 "{text}"를 분석하고 JSON만 반환하세요. 다른 텍스트는 출력하지 마세요."""

        try:
            # Claude CLI 호출 (Windows용 문자열 명령)
            escaped_prompt = prompt.replace('"', '\\"')
            cmd = f'claude -p "{escaped_prompt}" --dangerously-skip-permissions --model {self.claude_model}'

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding='utf-8',
                timeout=self.timeout,
                shell=True
            )

            if result.returncode != 0:
                print(f"[오류] Claude CLI 실행 실패: {result.stderr}")
                return self._fallback_parse(text)

            # JSON 파싱
            response = result.stdout.strip()

            # JSON 블록 추출 (마크다운 코드 블록이 있을 수 있음)
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].split("```")[0].strip()

            parsed = json.loads(response)

            # 결과 검증
            if not self._validate_parsed_command(parsed):
                print(f"[경고] 파싱 결과 검증 실패, 폴백 파서 사용")
                return self._fallback_parse(text)

            return parsed

        except subprocess.TimeoutExpired:
            print(f"[오류] Claude CLI 타임아웃")
            return self._fallback_parse(text)
        except json.JSONDecodeError as e:
            print(f"[오류] JSON 파싱 실패: {e}")
            print(f"응답: {response}")
            return self._fallback_parse(text)
        except Exception as e:
            print(f"[오류] 명령 파싱 중 예외 발생: {e}")
            return self._fallback_parse(text)

    def _validate_parsed_command(self, parsed: Dict) -> bool:
        """
        파싱 결과 검증

        Args:
            parsed: 파싱된 명령 정보

        Returns:
            검증 성공 여부
        """
        required_keys = ["type", "target_site", "app_name", "description", "requirements"]

        # 필수 키 확인
        if not all(key in parsed for key in required_keys):
            return False

        # type 검증
        valid_types = ["CREATE_APP", "MODIFY_APP", "DEPLOY", "QUERY", "DELETE_APP"]
        if parsed["type"] not in valid_types:
            return False

        # target_site 검증
        if parsed["target_site"] not in ["tool.cocy.io", "game.cocy.io", None]:
            return False

        # requirements는 리스트여야 함
        if not isinstance(parsed["requirements"], list):
            return False

        return True

    def _translate_to_kebab_case(self, korean_name: str) -> str:
        """
        한글 앱 이름을 영문 kebab-case로 변환

        Args:
            korean_name: 한글 앱 이름

        Returns:
            영문 kebab-case 이름
        """
        import re

        # 1단계: 불필요한 수식어 제거
        normalized = korean_name.lower().strip()
        modifiers_to_remove = [
            "간단한", "멋진", "재미있는", "쉬운", "어려운", "새로운",
            "게임", "앱", "프로그램", "도구", "툴"
        ]
        for modifier in modifiers_to_remove:
            normalized = normalized.replace(modifier, "").strip()

        # 2단계: 자주 사용되는 매핑
        keyword_mappings = {
            # 게임
            "숫자 맞추기": "number-guess",
            "숫자맞추기": "number-guess",
            "틱택토": "tic-tac-toe",
            "가위바위보": "rock-paper-scissors",
            "2048": "2048",
            "테트리스": "tetris",
            "뱀": "snake",
            "스네이크": "snake",
            "snake": "snake",
            "퐁": "pong",
            "핑퐁": "pong",
            "브레이크아웃": "breakout",
            "벽돌깨기": "breakout",
            "플래피": "flappy",
            "플래피버드": "flappy-bird",
            "숫자맞추기": "number-guess",
            "숫자 맞추기": "number-guess",
            "메모리": "memory",
            "짝맞추기": "memory",
            "카드": "card",

            # 도구
            "qr 코드": "qr",
            "qr코드": "qr",
            "qr": "qr",
            "색상": "color",
            "색상 코드": "color",
            "컬러": "color",
            "계산기": "calculator",
            "변환기": "converter",
            "인코더": "encoder",
            "디코더": "decoder",
            "base64": "base64",
            "메모": "memo",
            "타이머": "timer",
            "스톱워치": "stopwatch",
            "todo": "todo",
            "할일": "todo",
            "시계": "clock",
            "날씨": "weather"
        }

        # 정확한 매칭
        if normalized in keyword_mappings:
            result = keyword_mappings[normalized]
            print(f"[앱 이름 변환] {korean_name} → {result} (매핑)")
            return result

        # 3단계: 키워드 포함 검사
        for keyword, english in keyword_mappings.items():
            if keyword in normalized:
                print(f"[앱 이름 변환] {korean_name} → {english} (키워드: {keyword})")
                return english

        # 4단계: 영문/숫자만 추출 (폴백)
        name = re.sub(r'[^a-z0-9-]', '', normalized.replace(' ', '-'))
        name = name.strip('-')
        name = re.sub(r'-+', '-', name)

        result = name if name else "new-app"
        print(f"[앱 이름 변환] {korean_name} → {result} (폴백)")
        return result

    def _fallback_parse(self, text: str) -> Dict:
        """
        폴백 파서 (빠른 규칙 기반 + Claude 앱 이름 변환)

        메인 Claude CLI 실패 시 사용하는 간단한 파서
        - 사이트/타입 감지: 정규식 (빠름)
        - 앱 이름 변환: Claude (한글 → 영문)

        Args:
            text: 사용자 명령 텍스트

        Returns:
            파싱된 명령 정보
        """
        text_lower = text.lower()

        # 일반 질문 감지
        query_keywords = ["날씨", "주가", "뉴스", "시간", "알려줘", "어때"]
        if any(keyword in text_lower for keyword in query_keywords):
            if not any(site in text_lower for site in ["tool.cocy.io", "game.cocy.io"]):
                return {
                    "type": "QUERY",
                    "target_site": None,
                    "app_name": None,
                    "description": text,
                    "requirements": []
                }

        # 앱 생성 감지
        create_keywords = ["만들어", "추가", "생성", "작성"]
        if any(keyword in text_lower for keyword in create_keywords):
            target_site = None
            # 전체 사이트 이름 또는 한글 단축어 인식
            if "tool.cocy.io" in text_lower or "툴" in text_lower:
                target_site = "tool.cocy.io"
            elif "game.cocy.io" in text_lower or "게임" in text_lower:
                target_site = "game.cocy.io"

            # 앱 이름 추출 시도 (간단한 휴리스틱)
            import re
            import subprocess
            app_name = "new-app"
            description_text = text

            # 패턴: "사이트에 XXX 만들어줘" → XXX를 추출 (한글 단축어 포함)
            # 동사 활용형 고려: 만들어/만들, 추가해/추가, 생성해/생성
            patterns = [
                r'(?:tool\.cocy\.io|툴|game\.cocy\.io|게임)에\s+(.+?)\s+(?:만들|추가|생성)',
                r'(.+?)\s+(?:만들|추가|생성)',
            ]

            for pattern in patterns:
                match = re.search(pattern, text)
                if match:
                    extracted = match.group(1).strip()
                    description_text = extracted
                    print(f"[디버그] 추출된 앱 이름: '{extracted}'")

                    # 한글이 포함된 경우 Claude로 영문 변환
                    has_korean = re.search(r'[가-힣]', extracted)
                    print(f"[디버그] 한글 포함 여부: {bool(has_korean)}")

                    if has_korean:
                        app_name = self._translate_to_kebab_case(extracted)
                        print(f"[디버그] 변환된 앱 이름: '{app_name}'")
                    else:
                        # 영문인 경우 kebab-case로 변환
                        app_name = extracted.replace(' ', '-').lower()
                        app_name = re.sub(r'[^a-z0-9-]', '', app_name)
                        app_name = app_name.strip('-')
                        app_name = re.sub(r'-+', '-', app_name)
                        print(f"[디버그] kebab-case 변환: '{app_name}'")

                    break

            return {
                "type": "CREATE_APP",
                "target_site": target_site,
                "app_name": app_name if app_name and app_name != "new-app" else "new-app",
                "description": description_text,
                "requirements": ["기본 기능 구현"]
            }

        # 앱 수정 감지
        modify_keywords = ["수정", "바꿔", "변경", "개선"]
        if any(keyword in text_lower for keyword in modify_keywords):
            return {
                "type": "MODIFY_APP",
                "target_site": None,
                "app_name": None,
                "description": text,
                "requirements": [text]
            }

        # 배포 감지
        deploy_keywords = ["배포", "올려", "푸시"]
        if any(keyword in text_lower for keyword in deploy_keywords):
            return {
                "type": "DEPLOY",
                "target_site": None,
                "app_name": None,
                "description": text,
                "requirements": []
            }

        # 삭제 감지
        delete_keywords = ["삭제", "지워", "제거"]
        if any(keyword in text_lower for keyword in delete_keywords):
            return {
                "type": "DELETE_APP",
                "target_site": None,
                "app_name": None,
                "description": text,
                "requirements": []
            }

        # 기본값: 일반 질문으로 처리
        return {
            "type": "QUERY",
            "target_site": None,
            "app_name": None,
            "description": text,
            "requirements": []
        }


# 테스트 코드
if __name__ == "__main__":
    parser = CommandParser()

    # 테스트 명령들
    test_commands = [
        "tool.cocy.io에 포모도로 타이머 만들어줘",
        "game.cocy.io에 2048 게임 추가해줘",
        "성남시 날씨 알려줘",
        "타이머 앱에 소리 알림 추가해줘",
        "hello world 앱 배포해줘"
    ]

    for cmd in test_commands:
        print(f"\n{'='*60}")
        print(f"명령: {cmd}")
        print(f"{'='*60}")
        result = parser.parse_command(cmd)
        print(json.dumps(result, indent=2, ensure_ascii=False))
