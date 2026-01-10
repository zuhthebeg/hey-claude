"""
apps.json 관리자

게임/도구 목록(apps.json)에 새 앱을 자동으로 추가합니다.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional

from .repo_config import RepoConfig


class AppsManager:
    """apps.json 관리 클래스"""

    @staticmethod
    def load_apps_json(repo_path: Path) -> List[Dict]:
        """
        apps.json 파일 로드

        Args:
            repo_path: 레포지토리 경로

        Returns:
            앱 목록
        """
        apps_json_path = repo_path / "apps.json"

        if not apps_json_path.exists():
            return []

        try:
            with open(apps_json_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            print(f"[경고] apps.json 파싱 실패: {apps_json_path}")
            return []

    @staticmethod
    def save_apps_json(repo_path: Path, apps: List[Dict]):
        """
        apps.json 파일 저장

        Args:
            repo_path: 레포지토리 경로
            apps: 앱 목록
        """
        apps_json_path = repo_path / "apps.json"

        with open(apps_json_path, 'w', encoding='utf-8') as f:
            json.dump(apps, f, indent=4, ensure_ascii=False)

    @staticmethod
    def add_app_to_list(
        repo_path: Path,
        app_name: str,
        description: str,
        target_site: str,
        badge: str = "NEW"
    ) -> bool:
        """
        apps.json에 새 앱 추가

        Args:
            repo_path: 레포지토리 경로
            app_name: 앱 이름 (kebab-case)
            description: 앱 설명
            target_site: "game.cocy.io" 또는 "tool.cocy.io"
            badge: 뱃지 (NEW, HOT, TOOL, Dev 등)

        Returns:
            성공 여부
        """
        try:
            # 기존 앱 목록 로드
            apps = AppsManager.load_apps_json(repo_path)

            # 중복 체크
            for app in apps:
                if app.get('url', '').endswith(f"/{app_name}/"):
                    print(f"[경고] 이미 존재하는 앱: {app_name}")
                    return False

            # 새 앱 엔트리 생성
            category = RepoConfig.get_category(target_site)
            deploy_url = RepoConfig.get_deploy_url(target_site, app_name)

            new_app = {
                "title": AppsManager._generate_title(app_name, description),
                "icon": f"{deploy_url}/icon.svg",
                "url": f"{deploy_url}/",
                "desc": description,
                "badge": badge,
                "platforms": ["WEB"],
                "languages": ["🌍"],
                "category": category
            }

            # 맨 앞에 추가 (최신 앱이 먼저 보이도록)
            apps.insert(0, new_app)

            # 저장
            AppsManager.save_apps_json(repo_path, apps)

            print(f"[앱 목록] {app_name} 추가 완료")
            return True

        except Exception as e:
            print(f"[오류] apps.json 업데이트 실패: {e}")
            return False

    @staticmethod
    def _generate_title(app_name: str, description: str) -> str:
        """
        앱 제목 생성

        kebab-case 이름을 읽기 쉬운 제목으로 변환
        설명에서 힌트를 가져올 수도 있음

        Args:
            app_name: kebab-case 이름
            description: 앱 설명

        Returns:
            제목
        """
        # 간단한 변환: 하이픈을 공백으로, 첫 글자 대문자
        title = app_name.replace('-', ' ').title()

        # 한글이 포함된 경우 설명 앞부분 사용
        if any('\uac00' <= c <= '\ud7a3' for c in description):
            # 설명의 첫 단어 또는 짧은 구절 사용
            words = description.split()
            if words:
                # 10자 이하로 제한
                title = ' '.join(words[:2])
                if len(title) > 15:
                    title = words[0]

        return title

    @staticmethod
    def remove_app_from_list(repo_path: Path, app_name: str) -> bool:
        """
        apps.json에서 앱 제거

        Args:
            repo_path: 레포지토리 경로
            app_name: 앱 이름 (kebab-case)

        Returns:
            성공 여부
        """
        try:
            apps = AppsManager.load_apps_json(repo_path)

            # 앱 찾아서 제거
            original_count = len(apps)
            apps = [app for app in apps if not app.get('url', '').endswith(f"/{app_name}/")]

            if len(apps) == original_count:
                print(f"[경고] 앱을 찾을 수 없음: {app_name}")
                return False

            AppsManager.save_apps_json(repo_path, apps)
            print(f"[앱 목록] {app_name} 제거 완료")
            return True

        except Exception as e:
            print(f"[오류] apps.json 업데이트 실패: {e}")
            return False


# 테스트 코드
if __name__ == "__main__":
    from .repo_config import RepoConfig

    print("\n=== apps.json 관리자 테스트 ===\n")

    # 테스트: 제목 생성
    print("[제목 생성 테스트]")
    test_cases = [
        ("rock-paper-scissors", "가위바위보 게임"),
        ("color-palette", "색상 팔레트 생성기"),
        ("todo-app", "Simple TODO application"),
    ]

    for app_name, desc in test_cases:
        title = AppsManager._generate_title(app_name, desc)
        print(f"  {app_name} → {title}")

    print()

    # 테스트: apps.json 로드 (실제 레포에서)
    print("[apps.json 로드 테스트]")
    for site in ["game.cocy.io", "tool.cocy.io"]:
        repo_path = RepoConfig.get_local_path(site)
        if repo_path and repo_path.exists():
            apps = AppsManager.load_apps_json(repo_path)
            print(f"  {site}: {len(apps)}개 앱")
            if apps:
                print(f"    예시: {apps[0].get('title', 'N/A')}")
        else:
            print(f"  {site}: 레포 없음")

    print()
