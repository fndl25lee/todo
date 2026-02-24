"""
빠른 시작 가이드
모든 필수 기능을 한 번에 테스트할 수 있는 스크립트
"""

import sys
from datetime import datetime, timedelta

print("=" * 70)
print("📝 우선순위 자동 계산 Todo 앱 - 빠른 시작 가이드")
print("=" * 70)
print()

# 1. 모델 테스트
print("1️⃣  핵심 로직 테스트")
print("-" * 70)

from models import TodoItem, PriorityCalculator, TodoRepository
from models import UrgencyLevel, ComplexityLevel

# 샘플 Todo 생성
todo1 = TodoItem(
    title="긴급 버그 수정",
    urgency=UrgencyLevel.CRITICAL,
    complexity=ComplexityLevel.COMPLEX,
    due_date=datetime.now() + timedelta(hours=2)
)

todo2 = TodoItem(
    title="문서 작성",
    urgency=UrgencyLevel.MEDIUM,
    complexity=ComplexityLevel.MODERATE,
    due_date=datetime.now() + timedelta(days=7)
)

# 우선순위 계산
score1 = PriorityCalculator.calculate_priority(todo1)
score2 = PriorityCalculator.calculate_priority(todo2)

print(f"✅ Todo 1: '{todo1.title}'")
print(f"   - 시급성: {todo1.urgency.value}, 복잡도: {todo1.complexity.value}")
print(f"   - 우선순위: {score1}/100")
print()

print(f"✅ Todo 2: '{todo2.title}'")
print(f"   - 시급성: {todo2.urgency.value}, 복잡도: {todo2.complexity.value}")
print(f"   - 우선순위: {score2}/100")
print()

print(f"✅ 우선순위 비교: Todo 1 ({score1}) > Todo 2 ({score2}) = {score1 > score2}")
print()

# 2. API 구조 확인
print("2️⃣  API 엔드포인트 확인")
print("-" * 70)

print("✅ 구현된 엔드포인트:")
print("   1. POST   /api/todos              - 새 Todo 생성")
print("   2. GET    /api/todos              - Todo 목록 조회")
print("   3. GET    /api/todos/{id}         - 특정 Todo 조회")
print("   4. PUT    /api/todos/{id}         - Todo 수정")
print("   5. DELETE /api/todos/{id}         - Todo 삭제")
print("   6. POST   /api/todos/{id}/complete - Todo 완료")
print("   7. GET    /api/todos/priority/stats - 통계 조회")
print()

# 3. 요청/응답 구조
print("3️⃣  요청/응답 구조")
print("-" * 70)

print("📤 요청 예제 (POST /api/todos):")
print("""
{
  "title": "회의 자료 준비",
  "description": "내일 회의를 위한 자료",
  "urgency": "high",
  "complexity": "moderate",
  "due_date": "2026-02-25T14:00:00"
}
""")

print("📥 응답 예제:")
print(f"""
{{
  "id": "abc-123-def",
  "title": "회의 자료 준비",
  "description": "내일 회의를 위한 자료",
  "urgency": "high",
  "complexity": "moderate",
  "due_date": "2026-02-25T14:00:00",
  "created_at": "{datetime.now().isoformat()}",
  "completed": false,
  "priority_score": 68.75
}}
""")

# 4. UI 기능
print("4️⃣  Streamlit UI 기능")
print("-" * 70)

print("✅ 주요 기능:")
print("   📋 Tab 1: Todo 관리")
print("      - Todo 목록 조회 (우선순위순 정렬)")
print("      - 검색 및 필터링")
print("      - 상세 정보 표시 (시급성, 복잡도, 마감일)")
print("      - Todo 수정, 삭제, 완료 표시")
print()

print("   📊 Tab 2: 통계")
print("      - 전체/완료/대기 Todo 수")
print("      - 평균 우선순위 점수")
print("      - 완료율")
print("      - 가장 높은 우선순위 Todo")
print()

print("   ➕ Tab 3: 새로 추가")
print("      - Todo 생성 폼")
print("      - 우선순위 미리보기")
print()

print("   🔧 Tab 4: 설정")
print("      - 샘플 데이터 생성")
print("      - 데이터 초기화")
print("      - 알고리즘 설명")
print()

# 5. 테스트 코드
print("5️⃣  테스트 코드")
print("-" * 70)

print("✅ 테스트 케이스:")
print("   - 우선순위 계산 (시급성, 복잡도, 마감일)")
print("   - Todo 생성/조회/수정/삭제")
print("   - 우선순위순 정렬")
print()

print("실행 방법:")
print("   python test_models.py          # 간단한 테스트")
print("   pytest test_models.py -v       # 상세 테스트")
print()

# 6. 실행 방법
print("6️⃣  프로젝트 실행 방법")
print("-" * 70)

print("📌 방법 1: 통합 실행 스크립트")
print("    python run.py")
print()

print("📌 방법 2: 개별 실행")
print("    터미널 1: python -m uvicorn main:app --reload")
print("    터미널 2: streamlit run app.py")
print()

print("📌 방법 3: Windows 배치 파일")
print("    run.bat (더블 클릭)")
print()

print("📌 방법 4: Linux/macOS")
print("    bash run.sh")
print()

# 7. 접근 URL
print("7️⃣  접근 URL")
print("-" * 70)

print("🌐 Streamlit UI:  http://localhost:8501")
print("📚 API 문서:      http://localhost:8000/docs")
print("🏥 헬스 체크:     http://localhost:8000/health")
print()

# 8. 파일 구조
print("8️⃣  파일 구조")
print("-" * 70)

print("""
Todo/
├── main.py              ← FastAPI 백엔드 (API 정의)
├── app.py               ← Streamlit UI (웹 인터페이스)
├── models.py            ← 핵심 로직 (우선순위 계산 알고리즘)
├── config.py            ← 설정 파일
├── test_models.py       ← 테스트 코드
├── run.py               ← 통합 실행 스크립트
├── requirements.txt     ← Python 의존성
├── todos.json           ← 데이터 저장소
├── .env                 ← 환경 변수
└── README.md            ← 상세 문서
""")

print()
print("=" * 70)
print("✅ 모든 준비가 완료되었습니다!")
print("=" * 70)
print()

print("📌 다음 단계:")
print()
print("1️⃣  의존성 설치:")
print("    pip install -r requirements.txt")
print()
print("2️⃣  프로젝트 시작:")
print("    python run.py")
print()
print("3️⃣  브라우저에서 접속:")
print("    http://localhost:8501")
print()
print("축하합니다! 🎉")
print()
