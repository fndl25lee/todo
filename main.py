"""FastAPI 백엔드"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from models import (
    TodoItem,
    TodoRepository,
    PriorityCalculator,
    UrgencyLevel,
    ComplexityLevel
)

# FastAPI 앱 초기화
app = FastAPI(
    title="📝 우선순위 자동 계산 Todo API",
    description="우선순위를 자동으로 계산해주는 Todo 관리 API",
    version="1.0.0"
)

# CORS 설정 (Streamlit UI에서 접근 가능하도록)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== 요청/응답 Schemas ====================

class TodoCreateRequest(BaseModel):
    """Todo 생성 요청"""
    title: str
    description: Optional[str] = None
    urgency: UrgencyLevel = UrgencyLevel.MEDIUM
    complexity: ComplexityLevel = ComplexityLevel.MODERATE
    due_date: Optional[datetime] = None
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "회의 자료 준비",
                "description": "내일 회의를 위한 자료 준비",
                "urgency": "high",
                "complexity": "moderate",
                "due_date": "2026-02-25T14:00:00"
            }
        }
    }


class TodoUpdateRequest(BaseModel):
    """Todo 수정 요청"""
    title: Optional[str] = None
    description: Optional[str] = None
    urgency: Optional[UrgencyLevel] = None
    complexity: Optional[ComplexityLevel] = None
    due_date: Optional[datetime] = None
    completed: Optional[bool] = None


class TodoResponse(BaseModel):
    """Todo 응답"""
    id: str
    title: str
    description: Optional[str]
    urgency: UrgencyLevel
    complexity: ComplexityLevel
    due_date: Optional[datetime]
    created_at: datetime
    completed: bool
    priority_score: float
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "abc123",
                "title": "회의 자료 준비",
                "description": "내일 회의를 위한 자료 준비",
                "urgency": "high",
                "complexity": "moderate",
                "due_date": "2026-02-25T14:00:00",
                "created_at": "2026-02-24T10:00:00",
                "completed": False,
                "priority_score": 75.5
            }
        }


class PriorityStatsResponse(BaseModel):
    """우선순위 통계 응답"""
    total_todos: int
    completed_todos: int
    pending_todos: int
    avg_priority_score: float
    highest_priority_todo: Optional[TodoResponse]
    urgent_todos_count: int


# ==================== Health Check ====================

@app.get(
    "/health",
    tags=["Health"],
    summary="서버 상태 확인",
    response_description="서버가 정상 작동 중임을 나타냄"
)
async def health_check():
    """API 서버가 정상 작동 중인지 확인"""
    return {
        "status": "✅ OK",
        "timestamp": datetime.now().isoformat(),
        "message": "우선순위 자동 계산 Todo API 서버가 정상 작동 중입니다."
    }


# ==================== Todo CRUD Operations ====================

@app.post(
    "/api/todos",
    response_model=TodoResponse,
    status_code=201,
    tags=["Todos"],
    summary="새로운 Todo 생성",
    response_description="생성된 Todo 객체"
)
async def create_todo(request: TodoCreateRequest):
    """
    새로운 Todo를 생성합니다.
    
    - **title**: 할일 제목 (필수)
    - **description**: 할일 설명 (선택)
    - **urgency**: 시급성 - low, medium, high, critical (기본값: medium)
    - **complexity**: 복잡도 - simple, moderate, complex, very_complex (기본값: moderate)
    - **due_date**: 마감일 (선택, ISO 형식)
    
    우선순위는 자동으로 계산됩니다.
    """
    todo = TodoItem(**request.model_dump())
    created = TodoRepository.create_todo(todo)
    return created


@app.get(
    "/api/todos",
    response_model=List[TodoResponse],
    tags=["Todos"],
    summary="모든 Todo 조회",
    response_description="우선순위순으로 정렬된 Todo 목록"
)
async def get_todos(
    sort_by: str = Query("priority", regex="^(priority|due_date|created)$"),
    completed: Optional[bool] = Query(None)
):
    """
    모든 Todo를 조회합니다.
    
    **쿼리 파라미터:**
    - **sort_by**: 정렬 기준
        - `priority`: 우선순위순 (기본값)
        - `due_date`: 마감일순
        - `created`: 생성일순
    - **completed**: true/false로 필터링 (선택)
    """
    todos = TodoRepository.get_sorted_todos(sort_by)
    
    if completed is not None:
        todos = [t for t in todos if t.completed == completed]
    
    return todos


@app.get(
    "/api/todos/{todo_id}",
    response_model=TodoResponse,
    tags=["Todos"],
    summary="특정 Todo 조회",
    response_description="조회된 Todo 객체"
)
async def get_todo(todo_id: str):
    """특정 ID의 Todo를 조회합니다."""
    todo = TodoRepository.get_todo_by_id(todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo를 찾을 수 없습니다")
    return todo


@app.put(
    "/api/todos/{todo_id}",
    response_model=TodoResponse,
    tags=["Todos"],
    summary="Todo 수정",
    response_description="수정된 Todo 객체"
)
async def update_todo(todo_id: str, request: TodoUpdateRequest):
    """
    기존 Todo를 수정합니다.
    
    전송된 필드만 업데이트됩니다. (부분 업데이트 지원)
    우선순위는 자동으로 재계산됩니다.
    """
    existing = TodoRepository.get_todo_by_id(todo_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Todo를 찾을 수 없습니다")
    
    # 기존 값 유지하면서 새 값으로 업데이트
    update_data = request.model_dump(exclude_unset=True)
    updated = existing.model_copy(update={**update_data})
    
    result = TodoRepository.update_todo(todo_id, updated)
    return result


@app.delete(
    "/api/todos/{todo_id}",
    tags=["Todos"],
    summary="Todo 삭제",
    response_description="삭제 성공 여부"
)
async def delete_todo(todo_id: str):
    """Todo를 삭제합니다."""
    success = TodoRepository.delete_todo(todo_id)
    if not success:
        raise HTTPException(status_code=404, detail="Todo를 찾을 수 없습니다")
    return {"deleted": True, "id": todo_id}


# ==================== 우선순위 관련 Endpoints ====================

@app.get(
    "/api/todos/priority/stats",
    response_model=PriorityStatsResponse,
    tags=["Priority"],
    summary="우선순위 통계",
    response_description="우선순위 관련 통계 정보"
)
async def get_priority_stats():
    """
    우선순위 관련 통계를 조회합니다.
    
    - 전체 Todo 수
    - 완료된 Todo 수
    - 대기 중인 Todo 수
    - 평균 우선순위 점수
    - 가장 높은 우선순위 Todo
    - 긴급(critical) Todo 수
    """
    todos = TodoRepository.get_all_todos()
    pending = [t for t in todos if not t.completed]
    completed = [t for t in todos if t.completed]
    urgent = [t for t in todos if t.urgency == UrgencyLevel.CRITICAL]
    
    avg_priority = sum(t.priority_score for t in todos) / len(todos) if todos else 0
    highest = max(todos, key=lambda x: x.priority_score) if todos else None
    
    return PriorityStatsResponse(
        total_todos=len(todos),
        completed_todos=len(completed),
        pending_todos=len(pending),
        avg_priority_score=round(avg_priority, 2),
        highest_priority_todo=highest,
        urgent_todos_count=len(urgent)
    )


@app.post(
    "/api/todos/{todo_id}/complete",
    response_model=TodoResponse,
    tags=["Todos"],
    summary="Todo 완료 표시",
    response_description="업데이트된 Todo 객체"
)
async def complete_todo(todo_id: str):
    """Todo를 완료 표시합니다."""
    todo = TodoRepository.get_todo_by_id(todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo를 찾을 수 없습니다")
    
    todo.completed = True
    result = TodoRepository.update_todo(todo_id, todo)
    return result


@app.get(
    "/api/priority-calculation",
    tags=["Priority"],
    summary="우선순위 계산 시뮬레이션",
    response_description="계산된 우선순위 점수"
)
async def simulate_priority_calculation(
    urgency: UrgencyLevel = UrgencyLevel.MEDIUM,
    complexity: ComplexityLevel = ComplexityLevel.MODERATE,
    days_until_due: Optional[int] = None
):
    """
    우선순위 계산 알고리즘을 시뮬레이션합니다.
    
    어떤 입력값이 어떤 우선순위를 생성하는지 테스트할 수 있습니다.
    """
    due_date = None
    if days_until_due is not None and days_until_due > 0:
        from datetime import timedelta
        due_date = datetime.now() + timedelta(days=days_until_due)
    
    todo = TodoItem(
        title="테스트",
        urgency=urgency,
        complexity=complexity,
        due_date=due_date
    )
    
    score = PriorityCalculator.calculate_priority(todo)
    
    return {
        "urgency": urgency,
        "complexity": complexity,
        "days_until_due": days_until_due,
        "priority_score": score,
        "priority_level": (
            "🔴 CRITICAL" if score >= 75 else
            "🟠 HIGH" if score >= 50 else
            "🟡 MEDIUM" if score >= 25 else
            "🟢 LOW"
        )
    }


# ==================== 데이터 초기화 (개발용) ====================

@app.post(
    "/api/reset",
    tags=["Admin"],
    summary="데이터 초기화 (개발용)",
    response_description="초기화 성공 여부"
)
async def reset_data():
    """모든 Todo 데이터를 삭제합니다. (개발/테스트용)"""
    from config import TODOS_FILE
    import os
    
    if os.path.exists(TODOS_FILE):
        os.remove(TODOS_FILE)
    
    return {"reset": True, "message": "모든 데이터가 초기화되었습니다"}


@app.post(
    "/api/seed",
    tags=["Admin"],
    summary="샘플 데이터 생성 (개발용)",
    response_description="생성된 샘플 Todo 목록"
)
async def seed_sample_data():
    """개발/테스트용 샘플 데이터를 생성합니다."""
    from datetime import timedelta
    
    sample_todos = [
        TodoItem(
            title="긴급 버그 수정",
            description="프로덕션 서버 에러 해결",
            urgency=UrgencyLevel.CRITICAL,
            complexity=ComplexityLevel.COMPLEX,
            due_date=datetime.now() + timedelta(hours=2)
        ),
        TodoItem(
            title="API 문서 작성",
            description="새로운 엔드포인트 문서화",
            urgency=UrgencyLevel.HIGH,
            complexity=ComplexityLevel.MODERATE,
            due_date=datetime.now() + timedelta(days=2)
        ),
        TodoItem(
            title="테스트 코드 작성",
            description="모듈 테스트 커버리지 80% 이상",
            urgency=UrgencyLevel.MEDIUM,
            complexity=ComplexityLevel.VERY_COMPLEX,
            due_date=datetime.now() + timedelta(days=5)
        ),
        TodoItem(
            title="코드 리뷰",
            description="PR 리뷰 및 피드백",
            urgency=UrgencyLevel.MEDIUM,
            complexity=ComplexityLevel.SIMPLE,
            due_date=datetime.now() + timedelta(days=1)
        ),
        TodoItem(
            title="프로젝트 문서 정리",
            description="README 및 wiki 업데이트",
            urgency=UrgencyLevel.LOW,
            complexity=ComplexityLevel.SIMPLE,
            due_date=datetime.now() + timedelta(days=10)
        ),
    ]
    
    created_todos = []
    for todo in sample_todos:
        created = TodoRepository.create_todo(todo)
        created_todos.append(created)
    
    return created_todos


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
