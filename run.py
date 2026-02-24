#!/usr/bin/env python
"""
프로젝트 실행 스크립트
FastAPI 백엔드 + Streamlit 프론트엔드 동시 실행
"""

import subprocess
import sys
import time
import os
from pathlib import Path


def main():
    """메인 실행 함수"""
    
    print("=" * 60)
    print("📝 우선순위 자동 계산 Todo 앱 - 시작")
    print("=" * 60)
    print()
    
    # 현재 디렉토리
    project_dir = Path(__file__).parent
    
    # 1. FastAPI 백엔드 실행
    print("🚀 FastAPI 백엔드 시작 중...")
    backend_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=project_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # 백엔드 시작 대기
    time.sleep(3)
    
    # 백엔드 상태 확인
    try:
        import requests
        response = requests.get("http://127.0.0.1:8000/health", timeout=2)
        if response.status_code == 200:
            print("✅ FastAPI 백엔드 시작 완료")
            print(f"📍 API 문서: http://127.0.0.1:8000/docs")
        else:
            print("❌ FastAPI 백엔드 시작 실패")
            backend_process.terminate()
            return
    except Exception as e:
        print(f"❌ 백엔드 연결 실패: {str(e)}")
        backend_process.terminate()
        return
    
    print()
    
    # 2. Streamlit UI 실행
    print("🎨 Streamlit UI 시작 중...")
    try:
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", "app.py", "--logger.level=info"],
            cwd=project_dir
        )
    except KeyboardInterrupt:
        print("\n⏹️ 프로그램 종료 중...")
        backend_process.terminate()
        backend_process.wait()
    except Exception as e:
        print(f"❌ Streamlit 시작 실패: {str(e)}")
        backend_process.terminate()


if __name__ == "__main__":
    main()
