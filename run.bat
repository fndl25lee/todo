@echo off
REM Windows 배치 파일 - 프로젝트 실행
REM 이 파일을 더블 클릭하면 프로젝트가 시작됩니다.

echo.
echo ============================================================
echo 📝 우선순위 자동 계산 Todo 앱 - Windows 실행 스크립트
echo ============================================================
echo.

REM Python 설치 확인
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python이 설치되어 있지 않습니다.
    echo Python을 설치하고 PATH에 추가해주세요.
    pause
    exit /b 1
)

echo ✅ Python 설치됨
echo.

REM 의존성 설치
echo 📦 의존성 설치 중...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ 의존성 설치 실패
    pause
    exit /b 1
)

echo ✅ 의존성 설치 완료
echo.

REM 프로젝트 실행
echo 🚀 프로젝트 시작 중...
echo.

python run.py

pause
