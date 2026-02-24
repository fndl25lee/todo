#!/bin/bash
# Linux/macOS 실행 스크립트

echo "============================================================"
echo "📝 우선순위 자동 계산 Todo 앱 - 실행 스크립트"
echo "============================================================"
echo ""

# Python 버전 확인
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3이 설치되어 있지 않습니다."
    exit 1
fi

echo "✅ Python3 설치됨"
echo ""

# 의존성 설치
echo "📦 의존성 설치 중..."
pip3 install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ 의존성 설치 실패"
    exit 1
fi

echo "✅ 의존성 설치 완료"
echo ""

# 프로젝트 실행
echo "🚀 프로젝트 시작 중..."
echo ""

python3 run.py
