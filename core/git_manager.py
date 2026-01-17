"""
Git 관리자

레포지토리 클론, 파일 수정, 커밋, 푸시를 자동화합니다.
"""

import os
import sys
import subprocess
from pathlib import Path
from typing import Optional, List, Callable
from datetime import datetime

from .repo_config import RepoConfig

# Windows 콘솔 UTF-8 설정
if sys.platform == 'win32':
    import io
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if isinstance(sys.stderr, io.TextIOWrapper):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')


class GitManager:
    """Git 자동화 관리 클래스"""

    def __init__(self, progress_callback: Optional[Callable[[str, int], None]] = None):
        """
        초기화

        Args:
            progress_callback: 진행 상황 콜백 함수 (message, progress)
        """
        self.progress_callback = progress_callback

    def _log(self, message: str, progress: int = 0):
        """진행 상황 로그"""
        print(f"[Git] {message}")
        if self.progress_callback:
            self.progress_callback(message, progress)

    def ensure_repo_ready(self, target_site: str) -> Path:
        """
        레포지토리가 준비되어 있는지 확인하고, 없으면 클론

        Args:
            target_site: "game.cocy.io" 또는 "tool.cocy.io"

        Returns:
            레포지토리 로컬 경로

        Raises:
            ValueError: 잘못된 target_site
            subprocess.CalledProcessError: Git 명령 실패
        """
        repo_info = RepoConfig.get_repo_info(target_site)
        if not repo_info:
            raise ValueError(f"알 수 없는 사이트: {target_site}")

        local_path = repo_info["local_path"]
        github_url = repo_info["github_url"]

        # 이미 존재하면 pull
        if local_path.exists() and (local_path / ".git").exists():
            self._log(f"기존 레포 업데이트 중: {local_path}", 10)
            self._git_pull(local_path)
        else:
            # 클론
            self._log(f"레포 클론 중: {github_url}", 10)
            self._git_clone(github_url, local_path)

        return local_path

    def _git_clone(self, url: str, path: Path):
        """Git 클론"""
        path.parent.mkdir(parents=True, exist_ok=True)

        result = subprocess.run(
            ["git", "clone", url, str(path)],
            capture_output=True,
            text=True,
            encoding='utf-8'
        )

        if result.returncode != 0:
            raise subprocess.CalledProcessError(
                result.returncode,
                result.args,
                result.stdout,
                result.stderr
            )

        self._log(f"✓ 클론 완료: {path}", 20)

    def _git_pull(self, repo_path: Path):
        """Git pull"""
        result = subprocess.run(
            ["git", "pull"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            encoding='utf-8'
        )

        if result.returncode != 0:
            # pull 실패는 경고만 (이미 최신일 수 있음)
            self._log(f"⚠ Pull 경고: {result.stderr}", 20)
        else:
            self._log(f"✓ Pull 완료", 20)

    def commit_and_push(
        self,
        repo_path: Path,
        files: List[str],
        commit_message: str
    ) -> bool:
        """
        파일을 커밋하고 푸시

        Args:
            repo_path: 레포지토리 경로
            files: 커밋할 파일 목록 (상대 경로)
            commit_message: 커밋 메시지

        Returns:
            성공 여부
        """
        try:
            # 파일 추가
            self._log(f"파일 스테이징 중: {len(files)}개", 60)
            for file in files:
                result = subprocess.run(
                    ["git", "add", file],
                    cwd=repo_path,
                    capture_output=True,
                    text=True,
                    encoding='utf-8'
                )

                if result.returncode != 0:
                    self._log(f"✗ 파일 추가 실패: {file}", 60)
                    return False

            # 커밋
            self._log("커밋 생성 중...", 70)
            result = subprocess.run(
                ["git", "commit", "-m", commit_message],
                cwd=repo_path,
                capture_output=True,
                text=True,
                encoding='utf-8'
            )

            if result.returncode != 0:
                # 커밋할 변경사항이 없을 수 있음
                if "nothing to commit" in result.stdout.lower():
                    self._log("변경사항 없음 (이미 커밋됨)", 80)
                    return True
                else:
                    self._log(f"✗ 커밋 실패: {result.stderr}", 70)
                    return False

            self._log(f"✓ 커밋 완료", 80)

            # 푸시
            self._log("GitHub에 푸시 중...", 85)
            result = subprocess.run(
                ["git", "push"],
                cwd=repo_path,
                capture_output=True,
                text=True,
                encoding='utf-8',
                timeout=30
            )

            if result.returncode != 0:
                self._log(f"✗ 푸시 실패: {result.stderr}", 85)
                return False

            self._log(f"✓ 푸시 완료!", 95)
            return True

        except subprocess.TimeoutExpired:
            self._log("✗ 푸시 타임아웃", 85)
            return False
        except Exception as e:
            self._log(f"✗ Git 오류: {str(e)}", 70)
            return False

    def get_status(self, repo_path: Path) -> str:
        """
        Git 상태 확인

        Args:
            repo_path: 레포지토리 경로

        Returns:
            Git 상태 출력
        """
        result = subprocess.run(
            ["git", "status", "--short"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            encoding='utf-8'
        )

        return result.stdout

    def generate_commit_message(
        self,
        app_name: str,
        description: str,
        category: str
    ) -> str:
        """
        커밋 메시지 자동 생성

        Args:
            app_name: 앱 이름
            description: 앱 설명
            category: 카테고리 ("game" 또는 "tool")

        Returns:
            커밋 메시지
        """
        emoji = "🎮" if category == "game" else "🛠️"
        type_name = "게임" if category == "game" else "도구"

        message = f"""feat: {app_name} {type_name} 추가

{emoji} {description}

- 자동 생성된 {type_name}
- URL: https://{category}.cocy.io/{app_name}

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
"""
        return message


# 테스트 코드
if __name__ == "__main__":
    import sys

    def progress_callback(message, progress):
        print(f"[{progress}%] {message}")

    manager = GitManager(progress_callback=progress_callback)

    # 테스트: 레포 확인
    print("\n=== Git 관리자 테스트 ===\n")

    for site in ["game.cocy.io", "tool.cocy.io"]:
        print(f"\n[{site}]")
        try:
            repo_path = manager.ensure_repo_ready(site)
            print(f"✓ 레포 경로: {repo_path}")

            # 상태 확인
            status = manager.get_status(repo_path)
            print(f"Git 상태:\n{status if status else '(변경사항 없음)'}")

        except Exception as e:
            print(f"✗ 오류: {e}")

    # 커밋 메시지 생성 테스트
    print("\n=== 커밋 메시지 생성 ===\n")
    msg = manager.generate_commit_message(
        "test-app",
        "테스트 앱입니다",
        "game"
    )
    print(msg)
