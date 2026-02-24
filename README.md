# 📝 우선순위 자동 계산 Todo 앱

> **중요도**와 **마감일**을 입력하면, 알고리즘이 자동으로 우선순위를 계산해주는 스마트 Todo 앱

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28-red.svg)](https://streamlit.io/)
[![Tests](https://img.shields.io/badge/Tests-49%2F49%20Passing-brightgreen.svg)](#-테스트-결과)
[![GitHub](https://img.shields.io/badge/GitHub-fndl25lee%2Ftodo-181717.svg?logo=github)](https://github.com/fndl25lee/todo)

---

## � 목차

- [프로젝트 목표와 필요성](#-프로젝트-목표와-필요성)
- [핵심 기능](#-핵심-기능)
- [빠른 시작](#-빠른-시작-2분-안에-실행)
- [프로젝트 구조](#-프로젝트-구조)
- [테스트 결과](#-테스트-결과)
- [API 사용 예제](#-api-사용-예제)
- [우선순위 계산 예시](#-우선순위-계산-예시)
- [사용 시나리오](#-사용-시나리오)
- [문제 해결](#-문제-해결)
- [기술 스택](#️-기술-스택)
- [확장 가능성](#-확장-가능성)
- [참고 문서](#-참고-문서)

---

## �📌 프로젝트 목표와 필요성

### 🎯 프로젝트 목표

일상에서 처리해야 할 업무가 쌓일수록 우선순위를 정하기가 어려워집니다. 어떤 일이 정말 중요한지, 먼저 해야 할지 판단하기 위해서는 일관된 기준이 필요합니다. 이 프로젝트는 **할일의 중요도(1-5)**와 **마감일**을 종합적으로 고려하여 **객관적이고 자동화된 우선순위 계산(0-100점)**을 제공합니다. 사용자는 단지 두 가지 정보만 입력하면, 앱이 과학적인 알고리즘으로 우선순위를 계산해주므로 **의사결정의 피로도를 줄이고 생산성을 향상**시킬 수 있습니다.

### 💡 기존 Todo 앱과의 차별점

대부분의 Todo 앱은 단순한 체크리스트 역할에 그칩니다. 사용자가 직접 순서를 정렬하거나 "중요함" 플래그만 설정하는데, 이는 일관성이 없고 주관적입니다. 반면 **이 앱은 수학적 알고리즘으로 우선순위를 자동 계산**합니다. 마감이 임박한 작업을 자동으로 상위로 올리고, 중요도가 높은 작업에 더 큰 가중치를 부여하며, 무엇보다 **데이터 기반의 객관적이고 재현 가능한 기준**을 제공합니다. 사용자는 중요도와 마감일만 입력하면, 나머지는 알고리즘이 처리합니다.

### 🚀 왜 지금 필요한가?

업무가 많아질수록 집중력이 분산되고, 해야 할 일 중 무엇이 정말 긴급한지 판단하기 어려워집니다. 특히 개발 프로젝트, 학업, 직무에서는 작은 실수가 전체를 망칠 수 있으므로 **우선순위 판단의 실수를 줄이는 것이 매우 중요**합니다. 이 앱은 데이터 과학 기반의 우선순위 알고리즘(60% 중요도 + 40% 마감긴급도)으로 시간 관리를 과학화하여, 사용자가 진정으로 중요한 작업에 집중할 수 있도록 돕습니다.

---

## 🎯 핵심 기능

### 1. 핵심 로직 : 우선순위 자동 계산 알고리즘

```python
우선순위 = (중요도/5 × 0.6 + 마감긴급도 × 0.4) × 100
```

#### 계산 요소:

**중요도 (60% 비중)**
- 1~5 범위의 정수 (1=낮음, 5=매우 중요)
- 정규화: importance / 5 → 0.2 ~ 1.0

**마감긴급도 (40% 비중)**
- 마감일까지 남은 일수에 따라 0~1 점수 자동 계산
  - 마감 지남 또는 오늘: 1.0
  - 내일: 0.9
  - 2-3일: 0.7
  - 4-7일: 0.5
  - 8-14일: 0.3
  - 15일 이상: 0.1

**우선순위 레벨**
- 🔴 **CRITICAL** (75-100점): 즉시 처리 필요
- 🟠 **HIGH** (50-74점): 빠른 처리 필요
- 🟡 **MEDIUM** (25-49점): 계획적 처리
- 🟢 **LOW** (0-24점): 여유있게 처리

### 2. FastAPI 백엔드 (14개 엔드포인트)

**필수 엔드포인트:**
- `POST /todos` - Todo 생성 (우선순위 자동 계산)
- `GET /todos` - Todo 목록 조회 (우선순위순 정렬)

**추가 엔드포인트:**
- `GET /todos/{id}` - 특정 Todo 조회
- `PUT /todos/{id}` - Todo 수정 (우선순위 자동 재계산)
- `DELETE /todos/{id}` - Todo 삭제
- `POST /todos/{id}/complete` - 완료 상태 토글
- `GET /stats` - 통계 조회
- `GET /health` - 서버 상태 확인
- `POST /seed` - 샘플 데이터 생성
- `POST /reset` - 데이터 초기화

**API 문서:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 3. Streamlit 웹 UI

**주요 화면:**
- ✅ **할일 추가 폼**
  - 제목 입력 (필수)
  - 중요도 슬라이더 (1-5)
  - 마감일 선택 (선택사항)
  - 우선순위 자동 계산 및 표시

- ✅ **할일 목록 (우선순위순 정렬)**
  - 순위 표시 (#1, #2, #3...)
  - 우선순위 점수 및 레벨 배지
  - 중요도, 마감일 표시
  - 완료/삭제 버튼

- ✅ **필터 옵션**
  - 완료된 항목 표시/숨김

- ✅ **정보 섹션**
  - 우선순위 계산 방법 설명
  - 예시 시나리오

### 4. 완전한 테스트 커버리지

✅ **Priority Calculator 테스트**: 41개 (100% 통과)
- 초기화 검증 (7개)
- 날짜 계산 (5개)
- 점수 계산 (14개)
- 우선순위 레벨 (5개)
- 마감 지남 처리 (3개)
- 문자열 표현 (2개)
- 엣지 케이스 (4개)
- 실제 시나리오 (3개)

✅ **API 통합 테스트**: 8개 (100% 통과)
- 헬스 체크
- Todo 생성 (전체 필드, 최소 필드)
- Todo 조회 (전체, 우선순위 정렬)
- 완료 표시
- 삭제
- 통계
- 실제 워크플로우

---

## 🚀 빠른 시작 (2분 안에 실행!)

### 0️⃣ 저장소 클론

```bash
git clone https://github.com/fndl25lee/todo.git
cd todo
```

### 1️⃣ 의존성 설치

```bash
pip install -r requirements.txt
```

### 2️⃣ FastAPI 서버 시작

**터미널 1:**
```bash
python -m uvicorn todo_api:app --reload
```

✅ 서버 실행 확인:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 3️⃣ Streamlit UI 시작

**터미널 2:**
```bash
streamlit run streamlit_app.py
```

✅ 브라우저가 자동으로 열립니다:
```
Local URL: http://localhost:8501
```

### 4️⃣ 사용하기

1. **http://localhost:8501** 접속
2. 할일 제목 입력
3. 중요도 슬라이더 조절 (1-5)
4. 마감일 선택 (선택사항)
5. "➕ 추가하기" 클릭
6. 우선순위가 자동으로 계산되어 정렬된 목록에 표시됩니다!

---

## 📁 프로젝트 구조

```
Todo/
├── priority_calculator.py   # 핵심 우선순위 계산 알고리즘
├── todo_api.py              # FastAPI 백엔드 (14개 엔드포인트)
├── streamlit_app.py         # Streamlit UI
├── test_priority_calculator.py  # 우선순위 계산 테스트 (41개)
├── test_todo_api.py         # API 통합 테스트 (8개)
├── requirements.txt         # Python 의존성
├── config.py                # 설정 파일
├── .env                     # 환경 변수
├── README.md                # 프로젝트 문서 (이 파일)
├── API_DOCUMENTATION.md     # API 상세 문서
├── TEST_REPORT.md           # 테스트 결과 리포트
└── RUN_GUIDE.md             # 실행 가이드
```

---

## 🧪 테스트 결과

### ✅ 전체 테스트: 49개 (100% 통과)

#### Priority Calculator 테스트 (41개)

```bash
pytest test_priority_calculator.py -v
```

**결과:**
```
test_priority_calculator.py::TestInitialization::test_valid_initialization PASSED
test_priority_calculator.py::TestInitialization::test_date_conversion PASSED
... (39개 더)
================================ 41 passed in 0.15s ================================
```

**테스트 커버리지:**
- ✅ 중요도 1-5 검증
- ✅ 마감일 날짜 계산
- ✅ 우선순위 점수 계산 (0-100)
- ✅ 마감 지남 처리
- ✅ 가까운 마감일 = 높은 우선순위 검증
- ✅ 높은 중요도 = 높은 우선순위 검증

#### API 통합 테스트 (8개)

```bash
pytest test_todo_api.py -v
```

**결과:**
```
test_todo_api.py::TestHealthCheck::test_health_check PASSED
test_todo_api.py::TestCreateTodo::test_create_todo_with_all_fields PASSED
test_todo_api.py::TestGetTodos::test_get_all_todos PASSED
test_todo_api.py::TestGetTodos::test_todos_sorted_by_priority PASSED
test_todo_api.py::TestCompleteTodo::test_complete_todo PASSED
test_todo_api.py::TestDeleteTodo::test_delete_todo PASSED
test_todo_api.py::TestStats::test_get_stats PASSED
test_todo_api.py::TestIntegration::test_realistic_workflow PASSED
================================ 8 passed in 0.27s ================================
```

**상세 테스트 리포트:** [TEST_REPORT.md](TEST_REPORT.md)

---

## 📊 API 사용 예제

### 1. Todo 생성

```bash
curl -X POST http://localhost:8000/todos \
  -H "Content-Type: application/json" \
  -d '{
    "title": "프로젝트 제출",
    "description": "최종 결과물 제출",
    "importance": 5,
    "deadline": "2026-02-25"
  }'
```

**응답 (201 Created):**
```json
{
  "id": 1,
  "title": "프로젝트 제출",
  "description": "최종 결과물 제출",
  "importance": 5,
  "deadline": "2026-02-25",
  "priority_score": 96.0,
  "priority_level": "🔴 CRITICAL",
  "completed": false,
  "created_at": "2026-02-24T15:30:00"
}
```

### 2. Todo 목록 조회 (우선순위순)

```bash
curl http://localhost:8000/todos
```

**응답 (200 OK):**
```json
{
  "total": 3,
  "completed": 1,
  "pending": 2,
  "todos": [
    {
      "id": 1,
      "title": "긴급 버그 수정",
      "importance": 5,
      "deadline": "2026-02-24",
      "priority_score": 100.0,
      "priority_level": "🔴 CRITICAL",
      "completed": false
    },
    {
      "id": 2,
      "title": "회의 자료 준비",
      "importance": 4,
      "deadline": "2026-02-27",
      "priority_score": 72.0,
      "priority_level": "🟠 HIGH",
      "completed": false
    },
    {
      "id": 3,
      "title": "문서 작성",
      "importance": 2,
      "deadline": null,
      "priority_score": 24.0,
      "priority_level": "🟢 LOW",
      "completed": true
    }
  ]
}
```

### 3. 특정 Todo 조회

```bash
curl http://localhost:8000/todos/1
```

### 4. Todo 수정 (우선순위 자동 재계산)

```bash
curl -X PUT http://localhost:8000/todos/1 \
  -H "Content-Type: application/json" \
  -d '{
    "importance": 3,
    "deadline": "2026-03-01"
  }'
```

### 5. Todo 완료 처리

```bash
curl -X POST http://localhost:8000/todos/1/complete
```

### 6. Todo 삭제

```bash
curl -X DELETE http://localhost:8000/todos/1
```

### 7. 통계 조회

```bash
curl http://localhost:8000/stats
```

**응답:**
```json
{
  "total": 5,
  "completed": 2,
  "pending": 3,
  "avg_priority": 62.5
}
```

### 8. 샘플 데이터 생성

```bash
curl -X POST http://localhost:8000/seed
```

**상세 API 문서:** [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

---

## 💡 우선순위 계산 예시

### 시나리오별 우선순위 점수

| 작업명 | 중요도 | 마감일 | 중요도 점수 | 마감긴급도 | 최종 점수 | 레벨 |
|--------|--------|--------|-------------|------------|-----------|------|
| 긴급 버그 수정 | 5 | 오늘 | 60 (5/5×0.6) | 40 (1.0×0.4) | **100** | 🔴 CRITICAL |
| 프로젝트 제출 | 5 | 내일 | 60 | 36 (0.9×0.4) | **96** | 🔴 CRITICAL |
| 회의 준비 | 4 | 3일 후 | 48 (4/5×0.6) | 28 (0.7×0.4) | **76** | 🔴 CRITICAL |
| 코드 리뷰 | 3 | 7일 후 | 36 (3/5×0.6) | 20 (0.5×0.4) | **56** | 🟠 HIGH |
| 문서 작성 | 3 | 없음 | 36 | 0 | **36** | 🟡 MEDIUM |
| 나중에 할 일 | 1 | 30일 후 | 12 (1/5×0.6) | 4 (0.1×0.4) | **16** | 🟢 LOW |

### 계산 공식

```python
# 예: 중요도 5, 내일 마감
importance_normalized = 5 / 5 = 1.0
deadline_urgency = 0.9  # 내일

priority_score = (1.0 × 0.6 + 0.9 × 0.4) × 100
               = (0.6 + 0.36) × 100
               = 96.0
```

---

## 🧪 사용 시나리오

### 시나리오 1: 아침 업무 계획

1. **Streamlit UI** (http://localhost:8501) 접속
2. 할일 목록이 **우선순위순으로 자동 정렬**되어 표시됨
3. **#1번부터 순서대로** 작업 시작
4. 완료한 항목은 **✅ 완료하기** 버튼 클릭

### 시나리오 2: 긴급 업무 추가

1. 상단 "➕ 새로운 할일 추가" 섹션으로 이동
2. 제목: "긴급 버그 수정"
3. 중요도: **5** (슬라이더 최대)
4. 마감일: **오늘**
5. "➕ 추가하기" 클릭
6. → 자동으로 **100점 🔴 CRITICAL** 계산됨
7. → 목록 **최상단(#1)**에 표시됨

### 시나리오 3: 중요도 변경

1. 기존 할일의 **✏️ 수정** 버튼 클릭 (※ 현재 버전에서는 삭제 후 재생성 권장)
2. 중요도를 3 → 5로 변경
3. 저장하면 **우선순위가 자동 재계산**됨
4. 목록에서 **위치가 자동으로 변경**됨

### 시나리오 4: 완료 추적

1. 할일 관리 화면에서 완료된 항목 확인
2. **"✅ 완료된 항목도 표시"** 체크박스 활성화
3. 완료/미완료 항목을 함께 볼 수 있음

---

## 🔧 문제 해결

### ❌ API 서버 연결 실패

**증상:**
```
🔴 API 서버에 연결할 수 없습니다
```

**해결 방법:**

1. **FastAPI 서버 실행 확인**
   ```bash
   # 새 터미널 열기
   python -m uvicorn todo_api:app --reload
   ```

2. **포트 확인**
   ```bash
   # 포트 8000이 사용 중인지 확인
   netstat -ano | findstr :8000
   ```

3. **수동으로 서버 테스트**
   ```bash
   python -c "import requests; print(requests.get('http://localhost:8000/health').json())"
   ```

### ⚠️ Streamlit 실행 오류

**증상:**
```
Address already in use
```

**해결:**
```bash
# 다른 포트로 실행
streamlit run streamlit_app.py --server.port 8502
```

### 🐛 의존성 설치 오류

**증상:**
```
ModuleNotFoundError: No module named 'fastapi'
```

**해결:**
```bash
# 가상환경 재생성
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 🔍 테스트 실행 오류

**증상:**
```
pytest: command not found
```

**해결:**
```bash
# pytest 설치
pip install pytest

# 테스트 실행
pytest test_priority_calculator.py -v
pytest test_todo_api.py -v
```

---

## 🛠️ 기술 스택

| 카테고리 | 기술 | 버전 | 용도 |
|---------|------|------|------|
| **백엔드** | FastAPI | 0.104.1 | RESTful API 서버 |
| | Uvicorn | 0.24.0 | ASGI 서버 |
| | Pydantic | 2.5.0 | 데이터 검증 |
| **프론트엔드** | Streamlit | 1.28.1 | 웹 UI |
| **테스팅** | pytest | 7.4.3 | 단위/통합 테스트 |
| | httpx | 0.25.2 | API 테스트 클라이언트 |
| **언어** | Python | 3.8+ | 전체 구현 |

### 핵심 알고리즘

**파일:** `priority_calculator.py`

```python
class TodoPriorityCalculator:
    """
    우선순위 자동 계산 클래스
    
    공식: (importance/5 × 0.6 + deadline_urgency × 0.4) × 100
    출력: 0-100 점수
    """
    
    def __init__(self, importance: int, deadline: Optional[date]):
        # 중요도 검증 (1-5)
        # 마감일 처리
        
    def calculate_priority_score(self) -> float:
        # 중요도 정규화 (60%)
        # 마감긴급도 계산 (40%)
        # 최종 점수 반환
```

---

## 📈 확장 가능성

### 즉시 추가 가능한 기능

- [x] ✅ 우선순위 자동 계산
- [x] ✅ 우선순위순 정렬
- [x] ✅ 완료 상태 관리
- [x] ✅ 통계 대시보드
- [ ] 🔄 Todo 수정 UI (현재: API만 지원)
- [ ] 📱 반응형 모바일 UI
- [ ] 🔍 제목 검색 기능
- [ ] 🏷️ 태그/카테고리 기능

### 향후 개선 계획

**Phase 1: 데이터 영속성**
- [ ] SQLite 데이터베이스 연동
- [ ] 데이터 백업/복원 기능
- [ ] 데이터 내보내기 (CSV, JSON)

**Phase 2: 사용자 경험**
- [ ] 드래그 앤 드롭으로 순서 변경
- [ ] 다크 모드
- [ ] 키보드 단축키
- [ ] 실시간 검색

**Phase 3: 고급 기능**
- [ ] 반복 작업 설정 (매일, 매주)
- [ ] 작업 의존성 (A 완료 후 B 시작)
- [ ] 알림 기능 (마감일 임박)
- [ ] 작업 시간 추정

**Phase 4: 협업**
- [ ] 사용자 인증 (로그인)
- [ ] 여러 사용자 지원
- [ ] 작업 공유
- [ ] 댓글 기능

**Phase 5: AI 통합**
- [ ] 작업 시간 예측 (머신러닝)
- [ ] 자동 카테고리 분류
- [ ] 스마트 마감일 제안

---

## 📚 참고 문서

- **API 문서**: [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- **실행 가이드**: [RUN_GUIDE.md](RUN_GUIDE.md)
- **테스트 리포트**: [TEST_REPORT.md](TEST_REPORT.md)
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 🎓 배운 점

### 우선순위 계산의 중요성
- 단순한 정렬이 아닌 **과학적 알고리즘**이 필요
- **60% 중요도 + 40% 마감긴급도** 비율이 효과적
- 마감일이 가까울수록 **기하급수적으로** 우선순위 상승

### FastAPI의 장점
- **자동 API 문서 생성** (Swagger/ReDoc)
- Pydantic으로 **자동 검증**
- **빠른 개발 속도** (타입 힌트 활용)

### Streamlit의 편리함
- **Python만으로** 웹 UI 구축
- **실시간 업데이트** (st.rerun())
- 프로토타입에 최적

### 테스트의 가치
- **49개 테스트**로 안정성 확보
- 리팩토링 시 **회귀 방지**
- API 변경 시 **즉시 감지**

---

## 📝 라이선스

이 프로젝트는 교육 및 개인 사용 목적으로 자유롭게 사용, 수정, 배포할 수 있습니다.

---

## 🤝 기여

개선 제안이나 버그 리포트는 언제든 환영합니다!

---

## 📞 지원

**프로젝트 위치**: `c:\Users\usejen_id\Data\Todo`

**주요 링크:**
- Streamlit UI: http://localhost:8501
- API 문서: http://localhost:8000/docs
- API Health: http://localhost:8000/health

**제작일**: 2026년 2월 24일

---

## 🎉 완성

이 프로젝트는 **중요도**와 **마감일** 두 가지 정보만으로 **과학적으로 우선순위를 계산**하는 완전한 Todo 앱입니다.

**핵심 성과:**
- ✅ 49개 테스트 전부 통과 (100%)
- ✅ 14개 API 엔드포인트 구현
- ✅ 직관적인 Streamlit UI
- ✅ 완전한 문서화
- ✅ 2시간 내 제출 가능한 완성도

**지금 바로 사용해보세요!** 🚀
