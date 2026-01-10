"""
코드 생성 엔진 (Code Generator)

Claude CLI를 사용하여 앱 사양을 실제 코드로 변환합니다.
"""

import os
import json
import subprocess
from typing import Dict, List, Optional
from pathlib import Path

from .repo_config import RepoConfig


class CodeGenerator:
    """코드 생성 엔진 클래스"""

    def __init__(self,
                 claude_model: str = "claude-sonnet-4-5",
                 timeout: int = 120,
                 use_real_repos: bool = True):
        """
        초기화

        Args:
            claude_model: 사용할 Claude 모델 (코드 생성은 Sonnet 권장)
            timeout: Claude CLI 타임아웃 (초)
            use_real_repos: 실제 레포 경로 사용 여부 (False면 projects/ 사용)
        """
        self.claude_model = claude_model
        self.timeout = timeout
        self.use_real_repos = use_real_repos

    def generate_app(self, spec: Dict, repo_path: Optional[Path] = None) -> Dict:
        """
        앱 코드 생성

        Args:
            spec: 앱 사양 (command_parser의 출력)
            {
                "type": "CREATE_APP",
                "target_site": "tool.cocy.io",
                "app_name": "pomodoro-timer",
                "description": "포모도로 기법 타이머 앱",
                "requirements": ["25분 작업 타이머", "5분 휴식 타이머", ...]
            }
            repo_path: 레포지토리 경로 (None이면 자동 결정)

        Returns:
            생성 결과:
            {
                "success": bool,
                "project_path": "path/to/app",
                "files_created": ["index.html", "style.css", "app.js", "icon.svg"],
                "message": "성공/실패 메시지"
            }
        """
        try:
            # 프로젝트 경로 결정
            if repo_path:
                # 지정된 레포 경로 사용
                project_dir = repo_path / spec["app_name"]
            elif self.use_real_repos:
                # 실제 레포 경로 사용
                repo_path = RepoConfig.get_local_path(spec["target_site"])
                if not repo_path:
                    raise ValueError(f"알 수 없는 사이트: {spec['target_site']}")
                project_dir = repo_path / spec["app_name"]
            else:
                # 테스트용 projects/ 경로 사용
                projects_root = Path("projects")
                projects_root.mkdir(exist_ok=True)
                site_dir = projects_root / spec["target_site"]
                project_dir = site_dir / spec["app_name"]

            # 디렉토리 생성
            project_dir.mkdir(parents=True, exist_ok=True)

            # Claude에게 앱 생성 요청
            prompt = self._build_generation_prompt(spec)

            print(f"\n[코드 생성] {spec['app_name']} 생성 중...")
            print(f"  대상 사이트: {spec['target_site']}")
            print(f"  프로젝트 경로: {project_dir}")

            # Claude CLI 호출
            response = self._call_claude(prompt)

            # 파일 생성
            files_created = self._parse_and_create_files(response, project_dir)

            # README 생성
            self._create_readme(spec, project_dir)
            files_created.append("README.md")

            # 아이콘 생성
            if not (project_dir / "icon.svg").exists():
                self._create_icon(spec, project_dir)
                files_created.append("icon.svg")

            return {
                "success": True,
                "project_path": str(project_dir),
                "files_created": files_created,
                "message": f"✓ {spec['app_name']} 앱이 생성되었습니다!"
            }

        except Exception as e:
            return {
                "success": False,
                "project_path": None,
                "files_created": [],
                "message": f"✗ 앱 생성 실패: {str(e)}"
            }

    def _build_generation_prompt(self, spec: Dict) -> str:
        """
        코드 생성 프롬프트 구성

        Args:
            spec: 앱 사양

        Returns:
            Claude에게 전달할 프롬프트
        """
        requirements_text = "\n".join(f"- {req}" for req in spec["requirements"])

        prompt = f"""다음 사양에 맞는 웹 앱을 생성하세요.

## 앱 사양
- 사이트: {spec['target_site']}
- 앱 이름: {spec['app_name']}
- 설명: {spec['description']}

## 요구사항
{requirements_text}

## 기술 스택 선택 기준
1. 간단한 앱 (단일 페이지, 기본 기능):
   - Vanilla JavaScript + HTML + CSS
   - 빌드 도구 불필요

2. 복잡한 앱 (여러 컴포넌트, 상태 관리):
   - React + Vite
   - package.json 포함

## 디자인 요구사항
- 반응형 디자인 (모바일 대응)
- 다크모드 지원 (CSS 변수 사용)
- 현대적이고 깔끔한 UI
- 접근성 고려 (시맨틱 HTML, ARIA)

## 출력 형식
각 파일을 다음 형식으로 출력하세요:

```filename: index.html
<!DOCTYPE html>
<html>
...
</html>
```

```filename: style.css
/* 스타일 */
```

```filename: app.js
// JavaScript 코드
```

필요한 경우 package.json도 포함:

```filename: package.json
{{
  "name": "{spec['app_name']}",
  ...
}}
```

모든 파일의 완전한 코드를 작성하세요. 주석은 간결하게, 코드는 프로덕션 수준으로 작성하세요."""

        return prompt

    def _call_claude(self, prompt: str) -> str:
        """
        Claude CLI 호출

        Args:
            prompt: 프롬프트

        Returns:
            Claude 응답
        """
        # Windows용 문자열 명령
        escaped_prompt = prompt.replace('"', '\\"').replace('\n', ' ')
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
            raise Exception(f"Claude CLI 실행 실패: {result.stderr}")

        return result.stdout

    def _parse_and_create_files(self, response: str, project_dir: Path) -> List[str]:
        """
        Claude 응답을 파싱하여 파일 생성

        Args:
            response: Claude 응답
            project_dir: 프로젝트 디렉토리

        Returns:
            생성된 파일 목록
        """
        files_created = []

        # 코드 블록 추출 (```filename: xxx 형식)
        import re
        pattern = r'```filename:\s*([^\n]+)\n(.*?)```'
        matches = re.findall(pattern, response, re.DOTALL)

        for filename, content in matches:
            filename = filename.strip()
            file_path = project_dir / filename

            # 파일 쓰기
            file_path.write_text(content.strip(), encoding='utf-8')
            files_created.append(filename)
            print(f"  ✓ {filename} 생성됨")

        # 기본 파일이 없으면 폴백 생성
        if not files_created:
            files_created = self._create_fallback_files(project_dir)

        return files_created

    def _create_fallback_files(self, project_dir: Path) -> List[str]:
        """
        폴백: 기본 HTML 파일 생성

        Args:
            project_dir: 프로젝트 디렉토리

        Returns:
            생성된 파일 목록
        """
        app_name = project_dir.name

        # 기본 index.html
        html_content = f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{app_name}</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="container">
        <h1>{app_name}</h1>
        <p>앱이 생성되었습니다.</p>
    </div>
    <script src="app.js"></script>
</body>
</html>
"""

        # 기본 CSS
        css_content = """* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    padding: 20px;
    background: #f5f5f5;
}

.container {
    max-width: 800px;
    margin: 0 auto;
    background: white;
    padding: 40px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

h1 {
    color: #333;
    margin-bottom: 20px;
}
"""

        # 기본 JS
        js_content = """console.log('App loaded');
"""

        (project_dir / "index.html").write_text(html_content, encoding='utf-8')
        (project_dir / "style.css").write_text(css_content, encoding='utf-8')
        (project_dir / "app.js").write_text(js_content, encoding='utf-8')

        print("  ⚠ Claude 응답 파싱 실패, 기본 파일 생성됨")

        return ["index.html", "style.css", "app.js"]

    def _create_readme(self, spec: Dict, project_dir: Path):
        """
        README 파일 생성

        Args:
            spec: 앱 사양
            project_dir: 프로젝트 디렉토리
        """
        requirements_text = "\n".join(f"- {req}" for req in spec["requirements"])

        readme_content = f"""# {spec['app_name']}

{spec['description']}

## 요구사항
{requirements_text}

## 배포
- 사이트: {spec['target_site']}
- URL: https://{spec['target_site']}/{spec['app_name']}

## 개발
로컬에서 실행:
```bash
python -m http.server 8000
```

## 자동 생성
이 앱은 Hey Claude AI 시스템에 의해 자동으로 생성되었습니다.
"""

        (project_dir / "README.md").write_text(readme_content, encoding='utf-8')

    def _create_icon(self, spec: Dict, project_dir: Path):
        """
        간단한 SVG 아이콘 생성

        Args:
            spec: 앱 사양
            project_dir: 프로젝트 디렉토리
        """
        category = RepoConfig.get_category(spec['target_site'])

        # 카테고리에 따라 다른 아이콘 색상
        if category == "game":
            color1 = "#667eea"
            color2 = "#764ba2"
            emoji = "🎮"
        else:
            color1 = "#f093fb"
            color2 = "#f5576c"
            emoji = "🛠️"

        icon_content = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
    <defs>
        <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" style="stop-color:{color1};stop-opacity:1" />
            <stop offset="100%" style="stop-color:{color2};stop-opacity:1" />
        </linearGradient>
    </defs>

    <!-- Background circle -->
    <circle cx="50" cy="50" r="45" fill="url(#grad)"/>

    <!-- App initial -->
    <text x="50" y="65" font-family="Arial, sans-serif" font-size="48" font-weight="bold"
          text-anchor="middle" fill="white">{spec['app_name'][0].upper()}</text>
</svg>"""

        (project_dir / "icon.svg").write_text(icon_content, encoding='utf-8')


# 테스트 코드
if __name__ == "__main__":
    generator = CodeGenerator()

    # 테스트 사양
    test_spec = {
        "type": "CREATE_APP",
        "target_site": "tool.cocy.io",
        "app_name": "hello-world",
        "description": "간단한 Hello World 앱",
        "requirements": ["Hello World 텍스트 표시", "버튼 클릭 시 알림"]
    }

    result = generator.generate_app(test_spec)
    print(json.dumps(result, indent=2, ensure_ascii=False))
