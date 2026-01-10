"""
레포지토리 설정 관리

게임/도구 레포지토리의 경로와 설정을 관리합니다.
"""

import os
from pathlib import Path
from typing import Dict, Optional


class RepoConfig:
    """레포지토리 설정 클래스"""

    # 작업 디렉토리 (레포들이 클론되는 위치)
    WORKSPACE_ROOT = Path(os.getenv("WORKSPACE_ROOT", "c:/Users/zuhth/workspace"))

    # 레포지토리 정보
    REPOS = {
        "game.cocy.io": {
            "name": "games",
            "github_url": "https://github.com/zuhthebeg/games.git",
            "local_path": WORKSPACE_ROOT / "games",
            "deploy_url": "https://game.cocy.io",
            "category": "game"
        },
        "tool.cocy.io": {
            "name": "tools",
            "github_url": "https://github.com/zuhthebeg/tools.git",
            "local_path": WORKSPACE_ROOT / "tools",
            "deploy_url": "https://tool.cocy.io",
            "category": "tool"
        }
    }

    @classmethod
    def get_repo_info(cls, target_site: str) -> Optional[Dict]:
        """
        사이트 이름으로 레포 정보 가져오기

        Args:
            target_site: "game.cocy.io" 또는 "tool.cocy.io"

        Returns:
            레포 정보 딕셔너리 또는 None
        """
        return cls.REPOS.get(target_site)

    @classmethod
    def get_local_path(cls, target_site: str) -> Optional[Path]:
        """
        사이트 이름으로 로컬 경로 가져오기

        Args:
            target_site: "game.cocy.io" 또는 "tool.cocy.io"

        Returns:
            로컬 경로 또는 None
        """
        repo_info = cls.get_repo_info(target_site)
        return repo_info["local_path"] if repo_info else None

    @classmethod
    def get_github_url(cls, target_site: str) -> Optional[str]:
        """
        사이트 이름으로 GitHub URL 가져오기

        Args:
            target_site: "game.cocy.io" 또는 "tool.cocy.io"

        Returns:
            GitHub URL 또는 None
        """
        repo_info = cls.get_repo_info(target_site)
        return repo_info["github_url"] if repo_info else None

    @classmethod
    def get_deploy_url(cls, target_site: str, app_name: str) -> Optional[str]:
        """
        앱의 배포 URL 생성

        Args:
            target_site: "game.cocy.io" 또는 "tool.cocy.io"
            app_name: 앱 이름 (kebab-case)

        Returns:
            배포 URL (예: "https://game.cocy.io/rps")
        """
        repo_info = cls.get_repo_info(target_site)
        if not repo_info:
            return None

        return f"{repo_info['deploy_url']}/{app_name}"

    @classmethod
    def get_category(cls, target_site: str) -> Optional[str]:
        """
        사이트의 카테고리 가져오기

        Args:
            target_site: "game.cocy.io" 또는 "tool.cocy.io"

        Returns:
            카테고리 ("game" 또는 "tool")
        """
        repo_info = cls.get_repo_info(target_site)
        return repo_info["category"] if repo_info else None


# 테스트 코드
if __name__ == "__main__":
    print("\n=== 레포 설정 테스트 ===\n")

    for site in ["game.cocy.io", "tool.cocy.io"]:
        print(f"[{site}]")
        info = RepoConfig.get_repo_info(site)
        print(f"  이름: {info['name']}")
        print(f"  GitHub: {info['github_url']}")
        print(f"  로컬: {info['local_path']}")
        print(f"  배포: {info['deploy_url']}")
        print(f"  카테고리: {info['category']}")
        print(f"  앱 URL 예시: {RepoConfig.get_deploy_url(site, 'example-app')}")
        print()
