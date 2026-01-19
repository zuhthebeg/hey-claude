"""
Hey Claude - 중앙 처리 서버

음성/웹/API 명령을 받아서 코드를 생성하고 배포하는 중앙 서버
"""

import os
import sys
import io
import json
import asyncio
import threading
from datetime import datetime
from typing import Dict, Optional
from pathlib import Path

# Windows 콘솔 UTF-8 설정
if sys.platform == 'win32':
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if isinstance(sys.stderr, io.TextIOWrapper):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit

from core.command_parser import CommandParser, CommandType
from core.code_generator import CodeGenerator
from core.git_manager import GitManager
from core.apps_manager import AppsManager
from core.repo_config import RepoConfig


# Flask 앱 초기화
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'hey-claude-secret-key')
CORS(app)  # CORS 활성화
socketio = SocketIO(app, cors_allowed_origins="*")  # WebSocket

# 코어 컴포넌트 초기화
command_parser = CommandParser()
code_generator = CodeGenerator()

# 진행 상황 추적
task_status = {}


def update_task_status(task_id: str, status: str, progress: int = 0, message: str = ""):
    """
    작업 상태 업데이트 및 WebSocket 브로드캐스트

    Args:
        task_id: 작업 ID
        status: 상태 (pending, parsing, generating, committing, deploying, completed, failed)
        progress: 진행률 (0-100)
        message: 상태 메시지
    """
    task_status[task_id] = {
        "status": status,
        "progress": progress,
        "message": message,
        "timestamp": datetime.now().isoformat()
    }

    # WebSocket으로 실시간 업데이트
    socketio.emit('task_update', {
        'task_id': task_id,
        **task_status[task_id]
    })

    print(f"[{task_id}] {status}: {message} ({progress}%)")


@app.route('/')
def index():
    """헬스체크"""
    return jsonify({
        "service": "Hey Claude - AI Prototyping Server",
        "status": "running",
        "endpoints": {
            "command": "/api/command",
            "status": "/api/status/<task_id>",
            "apps": "/api/apps"
        }
    })


@app.route('/api/command', methods=['POST'])
def handle_command():
    """
    명령 처리 엔드포인트

    Request Body:
    {
        "command": "tool.cocy.io에 타이머 앱 만들어줘",
        "source": "voice | web | api",
        "user_id": "optional"
    }

    Response:
    {
        "success": true,
        "task_id": "task-20260110-123456",
        "message": "명령을 접수했습니다",
        "parsed_command": { ... }
    }
    """
    try:
        data = request.get_json()

        if not data or 'command' not in data:
            return jsonify({
                "success": False,
                "error": "명령이 필요합니다"
            }), 400

        command_text = data['command']
        source = data.get('source', 'unknown')
        user_id = data.get('user_id', 'anonymous')

        # 작업 ID 생성
        task_id = f"task-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

        print(f"\n{'='*60}")
        print(f"[새 명령] {command_text}")
        print(f"  출처: {source}")
        print(f"  작업 ID: {task_id}")
        print(f"{'='*60}")

        # 1단계: 명령 파싱
        update_task_status(task_id, "parsing", 10, "명령 분석 중...")
        parsed = command_parser.parse_command(command_text)

        print(f"\n[파싱 결과]")
        print(json.dumps(parsed, indent=2, ensure_ascii=False))

        # 명령 타입에 따라 처리
        command_type = parsed['type']

        if command_type == "QUERY":
            # 일반 질문 → AI 스피커의 Claude CLI로 처리 (서버에서는 응답만 반환)
            update_task_status(task_id, "completed", 100, "일반 질문입니다. AI 스피커에서 처리하세요.")
            return jsonify({
                "success": True,
                "task_id": task_id,
                "command_type": "QUERY",
                "message": "일반 질문입니다",
                "parsed_command": parsed
            })

        elif command_type == "CREATE_APP":
            # 앱 생성 → 비동기 처리 (threading 사용)
            thread = threading.Thread(
                target=process_create_app,
                args=(task_id, parsed),
                daemon=True
            )
            thread.start()

            return jsonify({
                "success": True,
                "task_id": task_id,
                "command_type": "CREATE_APP",
                "message": f"{parsed['app_name']} 앱 생성을 시작했습니다",
                "parsed_command": parsed
            })

        elif command_type == "MODIFY_APP":
            update_task_status(task_id, "completed", 100, "앱 수정은 아직 구현되지 않았습니다")
            return jsonify({
                "success": False,
                "task_id": task_id,
                "command_type": "MODIFY_APP",
                "message": "앱 수정 기능은 Phase 2에서 구현 예정입니다",
                "parsed_command": parsed
            })

        elif command_type == "DEPLOY":
            update_task_status(task_id, "completed", 100, "배포는 아직 구현되지 않았습니다")
            return jsonify({
                "success": False,
                "task_id": task_id,
                "command_type": "DEPLOY",
                "message": "배포 기능은 Phase 2에서 구현 예정입니다",
                "parsed_command": parsed
            })

        elif command_type == "DELETE_APP":
            update_task_status(task_id, "completed", 100, "앱 삭제는 아직 구현되지 않았습니다")
            return jsonify({
                "success": False,
                "task_id": task_id,
                "command_type": "DELETE_APP",
                "message": "앱 삭제 기능은 Phase 2에서 구현 예정입니다",
                "parsed_command": parsed
            })

        else:
            return jsonify({
                "success": False,
                "error": f"알 수 없는 명령 타입: {command_type}"
            }), 400

    except Exception as e:
        print(f"[오류] 명령 처리 중 예외: {e}")
        import traceback
        traceback.print_exc()

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


def process_create_app(task_id: str, parsed: Dict):
    """
    앱 생성 프로세스 (비동기) - Phase 2 완전 자동화

    Args:
        task_id: 작업 ID
        parsed: 파싱된 명령
    """
    try:
        target_site = parsed['target_site']
        app_name = parsed['app_name']
        description = parsed['description']

        # 진행 상황 콜백
        def progress_callback(message, progress):
            update_task_status(task_id, "processing", progress, message)

        # Git 관리자 초기화
        git_manager = GitManager(progress_callback=progress_callback)

        # 1단계: 레포 준비 (클론 or pull)
        update_task_status(task_id, "preparing", 10, f"{target_site} 레포 준비 중...")
        repo_path = git_manager.ensure_repo_ready(target_site)

        # 2단계: 코드 생성
        update_task_status(task_id, "generating", 30, f"{app_name} 코드 생성 중...")
        result = code_generator.generate_app(parsed, repo_path=repo_path)

        if not result['success']:
            update_task_status(task_id, "failed", 0, result['message'])
            return

        # 3단계: apps.json 업데이트
        update_task_status(task_id, "updating", 50, "앱 목록 업데이트 중...")
        apps_success = AppsManager.add_app_to_list(
            repo_path,
            app_name,
            description,
            target_site,
            badge="NEW"
        )

        if not apps_success:
            update_task_status(task_id, "failed", 0, "✗ apps.json 업데이트 실패")
            return

        # 4단계: Git 커밋 및 푸시
        update_task_status(task_id, "committing", 60, "Git 커밋 중...")

        # 커밋할 파일 목록
        files_to_commit = [
            f"{app_name}/" + file for file in result['files_created']
        ] + ["apps.json"]

        # 커밋 메시지 생성
        category = RepoConfig.get_category(target_site)
        commit_message = git_manager.generate_commit_message(
            app_name,
            description,
            category
        )

        # Git 커밋 및 푸시
        git_success = git_manager.commit_and_push(
            repo_path,
            files_to_commit,
            commit_message
        )

        if not git_success:
            update_task_status(task_id, "failed", 0, "✗ Git 푸시 실패")
            return

        # 5단계: 완료! (Cloudflare Pages 자동 배포 시작)
        deploy_url = RepoConfig.get_deploy_url(target_site, app_name)
        update_task_status(
            task_id,
            "completed",
            100,
            f"✓ 완료! 배포 URL: {deploy_url} (1-2분 후 접속 가능)"
        )

    except Exception as e:
        print(f"[오류] 앱 생성 중 예외: {e}")
        import traceback
        traceback.print_exc()

        update_task_status(task_id, "failed", 0, f"✗ 오류: {str(e)}")


@app.route('/api/status/<task_id>', methods=['GET'])
def get_task_status(task_id: str):
    """
    작업 상태 조회

    Response:
    {
        "task_id": "task-20260110-123456",
        "status": "generating",
        "progress": 30,
        "message": "코드 생성 중...",
        "timestamp": "2026-01-10T12:34:56"
    }
    """
    if task_id not in task_status:
        return jsonify({
            "error": "작업을 찾을 수 없습니다"
        }), 404

    return jsonify({
        "task_id": task_id,
        **task_status[task_id]
    })


@app.route('/api/apps', methods=['GET'])
def list_apps():
    """
    생성된 앱 목록 조회

    Response:
    {
        "apps": [
            {
                "site": "tool.cocy.io",
                "name": "pomodoro-timer",
                "path": "projects/tool.cocy.io/pomodoro-timer",
                "url": "https://tool.cocy.io/pomodoro-timer"
            }
        ]
    }
    """
    apps = []
    projects_root = Path("projects")

    if projects_root.exists():
        for site_dir in projects_root.iterdir():
            if site_dir.is_dir():
                for app_dir in site_dir.iterdir():
                    if app_dir.is_dir():
                        apps.append({
                            "site": site_dir.name,
                            "name": app_dir.name,
                            "path": str(app_dir),
                            "url": f"https://{site_dir.name}/{app_dir.name}"
                        })

    return jsonify({
        "count": len(apps),
        "apps": apps
    })


@socketio.on('connect')
def handle_connect():
    """WebSocket 연결"""
    print(f"[WebSocket] 클라이언트 연결됨: {request.sid}")
    emit('connected', {'message': 'Hey Claude 서버에 연결되었습니다'})


@socketio.on('disconnect')
def handle_disconnect():
    """WebSocket 연결 해제"""
    print(f"[WebSocket] 클라이언트 연결 해제됨: {request.sid}")


@socketio.on('subscribe_task')
def handle_subscribe(data):
    """작업 상태 구독"""
    task_id = data.get('task_id')
    if task_id in task_status:
        emit('task_update', {
            'task_id': task_id,
            **task_status[task_id]
        })


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 Hey Claude - 중앙 처리 서버 시작")
    print("="*60)
    print(f"  HTTP: http://localhost:5000")
    print(f"  API: http://localhost:5000/api/command")
    print(f"  WebSocket: ws://localhost:5000")
    print("="*60 + "\n")

    # projects/ 폴더 생성
    Path("projects").mkdir(exist_ok=True)

    # 서버 실행 (use_reloader=False: 코드 변경 시 자동 재시작 방지)
    socketio.run(
        app,
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False,  # main.py 변경 시 재시작 방지 (코드 생성 중단 방지)
        allow_unsafe_werkzeug=True
    )
