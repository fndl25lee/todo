"""
FastAPI 기반 Todo API
우선순위 자동 계산과 함께 todo를 관리합니다.

실행: python -m uvicorn todo_api:app --reload
문서: http://localhost:8000/docs
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date, datetime
from priority_calculator import TodoPriorityCalculator

# ==================== Pydantic 모델 ====================

class TodoRequest(BaseModel):
    """
    Todo 생성 요청 모델
    
    JSON 요청 예시:
    {
        "title": "프로젝트 제출",
        "description": "완성된 프로젝트 제출하기",
        "importance": 5,
        "deadline": "2026-02-24"
    }
    """
    title: str = Field(..., description="할일 제목", min_length=1, max_length=100)
    description: Optional[str] = Field(None, description="할일 설명", max_length=500)
    importance: int = Field(3, description="중요도 (1~5)", ge=1, le=5)
    deadline: Optional[date] = Field(None, description="마감일 (YYYY-MM-DD)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "회의 자료 준비",
                "description": "내일 회의를 위한 자료 준비",
                "importance": 4,
                "deadline": "2026-02-25"
            }
        }


class TodoUpdateRequest(BaseModel):
    """
    Todo 수정 요청 모델 (모든 필드 선택사항)
    
    JSON 요청 예시:
    {
        "importance": 4,
        "deadline": "2026-02-25"
    }
    """
    title: Optional[str] = Field(None, description="할일 제목", min_length=1, max_length=100)
    description: Optional[str] = Field(None, description="할일 설명", max_length=500)
    importance: Optional[int] = Field(None, description="중요도 (1~5)", ge=1, le=5)
    deadline: Optional[date] = Field(None, description="마감일 (YYYY-MM-DD)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "importance": 4,
                "deadline": "2026-02-25"
            }
        }


class TodoResponse(BaseModel):
    """
    Todo 응답 모델
    
    JSON 응답 예시:
    {
        "id": 1,
        "title": "회의 자료 준비",
        "description": "내일 회의를 위한 자료 준비",
        "importance": 4,
        "deadline": "2026-02-25",
        "priority_score": 84.0,
        "priority_level": "🔴 CRITICAL",
        "completed": false,
        "created_at": "2026-02-24T10:30:45.123456"
    }
    """
    id: int = Field(..., description="고유 ID")
    title: str = Field(..., description="할일 제목")
    description: Optional[str] = Field(None, description="할일 설명")
    importance: int = Field(..., description="중요도 (1~5)")
    deadline: Optional[date] = Field(None, description="마감일")
    priority_score: float = Field(..., description="우선순위 점수 (0~100)")
    priority_level: str = Field(..., description="우선순위 레벨 (🔴/🟠/🟡/🟢)")
    completed: bool = Field(False, description="완료 여부")
    created_at: datetime = Field(..., description="생성 시간")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "title": "회의 자료 준비",
                "description": "내일 회의를 위한 자료 준비",
                "importance": 4,
                "deadline": "2026-02-25",
                "priority_score": 84.0,
                "priority_level": "🔴 CRITICAL",
                "completed": False,
                "created_at": "2026-02-24T10:30:45.123456"
            }
        }


class TodoListResponse(BaseModel):
    """
    Todo 목록 응답 모델
    
    JSON 응답 예시:
    {
        "total": 3,
        "completed": 1,
        "pending": 2,
        "todos": [...]
    }
    """
    total: int = Field(..., description="전체 Todo 수")
    completed: int = Field(..., description="완료된 Todo 수")
    pending: int = Field(..., description="대기 중인 Todo 수")
    todos: List[TodoResponse] = Field(..., description="우선순위순 정렬된 Todo 목록")


# ==================== 메모리 저장소 ====================

class TodoStore:
    """메모리 기반 Todo 저장소"""
    
    def __init__(self):
        self._todos: dict[int, dict] = {}  # id -> todo
        self._next_id = 1
    
    def create_todo(self, request: TodoRequest) -> TodoResponse:
        """새 Todo 생성"""
        # 우선순위 계산
        deadline = request.deadline or date.today()
        calculator = TodoPriorityCalculator(
            importance=request.importance,
            deadline=deadline
        )
        priority_score = calculator.calculate_priority_score()
        priority_level = calculator.get_priority_level()
        
        # Todo 객체 생성
        todo_id = self._next_id
        self._next_id += 1
        
        todo = {
            "id": todo_id,
            "title": request.title,
            "description": request.description,
            "importance": request.importance,
            "deadline": request.deadline,
            "priority_score": priority_score,
            "priority_level": priority_level,
            "completed": False,
            "created_at": datetime.now()
        }
        
        self._todos[todo_id] = todo
        return TodoResponse(**todo)
    
    def get_all_todos(self, completed: Optional[bool] = None) -> List[TodoResponse]:
        """
        모든 Todo 조회 (우선순위순 정렬)
        
        Args:
            completed: True=완료된 것만, False=대기 중인 것만, None=모두
        """
        todos = list(self._todos.values())
        
        # 필터링
        if completed is not None:
            todos = [t for t in todos if t["completed"] == completed]
        
        # 우선순위순 정렬 (높은 점수순, 같으면 생성 순서)
        todos.sort(key=lambda x: (-x["priority_score"], x["created_at"]))
        
        return [TodoResponse(**t) for t in todos]
    
    def get_todo_by_id(self, todo_id: int) -> Optional[TodoResponse]:
        """특정 Todo 조회"""
        if todo_id not in self._todos:
            return None
        return TodoResponse(**self._todos[todo_id])
    
    def update_todo(self, todo_id: int, **kwargs) -> Optional[TodoResponse]:
        """Todo 업데이트"""
        if todo_id not in self._todos:
            return None
        
        # 변경 가능한 필드
        allowed_fields = {"title", "description", "importance", "deadline", "completed"}
        
        for key, value in kwargs.items():
            if key in allowed_fields and value is not None:
                self._todos[todo_id][key] = value
        
        # 우선순위 재계산
        todo = self._todos[todo_id]
        deadline = todo["deadline"] or date.today()
        calculator = TodoPriorityCalculator(
            importance=todo["importance"],
            deadline=deadline
        )
        todo["priority_score"] = calculator.calculate_priority_score()
        todo["priority_level"] = calculator.get_priority_level()
        
        return TodoResponse(**todo)
    
    def delete_todo(self, todo_id: int) -> bool:
        """Todo 삭제"""
        if todo_id not in self._todos:
            return False
        del self._todos[todo_id]
        return True
    
    def get_stats(self) -> dict:
        """통계 조회"""
        todos = list(self._todos.values())
        completed = [t for t in todos if t["completed"]]
        pending = [t for t in todos if not t["completed"]]
        
        return {
            "total": len(todos),
            "completed": len(completed),
            "pending": len(pending),
            "avg_priority": sum(t["priority_score"] for t in todos) / len(todos) if todos else 0
        }


# ==================== FastAPI 앱 ====================

app = FastAPI(
    title="📝 Todo API with Priority Calculator",
    description="우선순위를 자동으로 계산하는 Todo 관리 API",
    version="1.0.0"
)

# 전역 저장소 (메모리 기반)
store = TodoStore()


# ==================== 헬스 체크 ====================

@app.get(
    "/health",
    tags=["Health"],
    summary="API 상태 확인"
)
async def health_check():
    """
    API 서버가 정상 작동 중인지 확인
    
    응답: {"status": "OK"}
    """
    return {
        "status": "OK",
        "timestamp": datetime.now().isoformat()
    }


# ==================== Todo CRUD ====================

@app.post(
    "/todos",
    response_model=TodoResponse,
    status_code=201,
    tags=["Todos"],
    summary="새로운 Todo 생성",
    description="새로운 할일을 추가합니다. 우선순위는 자동으로 계산됩니다."
)
async def create_todo(request: TodoRequest):
    """
    새로운 Todo를 생성합니다.
    
    우선순위는 다음 공식으로 자동 계산됩니다:
    ```
    우선순위 = (importance/5 * 0.6 + deadline_urgency * 0.4) * 100
    ```
    
    요청 예시:
    ```json
    {
        "title": "프로젝트 완성",
        "description": "최종 프로젝트 완성하기",
        "importance": 5,
        "deadline": "2026-02-24"
    }
    ```
    
    응답 예시:
    ```json
    {
        "id": 1,
        "title": "프로젝트 완성",
        "description": "최종 프로젝트 완성하기",
        "importance": 5,
        "deadline": "2026-02-24",
        "priority_score": 100.0,
        "priority_level": "🔴 CRITICAL",
        "completed": false,
        "created_at": "2026-02-24T15:30:00"
    }
    ```
    """
    return store.create_todo(request)


@app.get(
    "/todos",
    response_model=TodoListResponse,
    tags=["Todos"],
    summary="전체 Todo 목록 조회",
    description="우선순위 순서로 정렬된 Todo 목록을 반환합니다."
)
async def get_todos(completed: Optional[bool] = None):
    """
    전체 Todo 목록을 우선순위순으로 정렬하여 반환합니다.
    
    쿼리 파라미터:
    - `completed`: true/false로 필터링 (선택)
    
    요청 예시:
    - GET /todos (모든 Todo)
    - GET /todos?completed=false (대기 중인 Todo만)
    - GET /todos?completed=true (완료된 Todo만)
    
    응답 예시:
    ```json
    {
        "total": 3,
        "completed": 1,
        "pending": 2,
        "todos": [
            {
                "id": 1,
                "title": "긴급 버그 수정",
                "description": "프로덕션 에러 수정",
                "importance": 5,
                "deadline": "2026-02-24",
                "priority_score": 100.0,
                "priority_level": "🔴 CRITICAL",
                "completed": false,
                "created_at": "2026-02-24T14:00:00"
            },
            {
                "id": 2,
                "title": "회의 자료 준비",
                "description": "내일 회의 자료",
                "importance": 4,
                "deadline": "2026-02-25",
                "priority_score": 84.0,
                "priority_level": "🔴 CRITICAL",
                "completed": false,
                "created_at": "2026-02-24T14:30:00"
            }
        ]
    }
    ```
    """
    todos = store.get_all_todos(completed=completed)
    stats = store.get_stats()
    
    return TodoListResponse(
        total=stats["total"],
        completed=stats["completed"],
        pending=stats["pending"],
        todos=todos
    )


@app.get(
    "/todos/{todo_id}",
    response_model=TodoResponse,
    tags=["Todos"],
    summary="특정 Todo 조회"
)
async def get_todo(todo_id: int):
    """
    특정 ID의 Todo를 조회합니다.
    
    요청 예시:
    - GET /todos/1
    
    응답: TodoResponse 객체
    
    에러:
    - 404: Todo를 찾을 수 없음
    """
    todo = store.get_todo_by_id(todo_id)
    if not todo:
        raise HTTPException(
            status_code=404,
            detail=f"Todo ID {todo_id}를 찾을 수 없습니다"
        )
    return todo


@app.put(
    "/todos/{todo_id}",
    response_model=TodoResponse,
    tags=["Todos"],
    summary="Todo 수정"
)
async def update_todo(todo_id: int, request: TodoUpdateRequest):
    """
    기존 Todo를 수정합니다.
    
    우선순위는 변경된 내용에 맞춰 자동으로 재계산됩니다.
    
    요청 예시:
    ```json
    {
        "importance": 4,
        "deadline": "2026-02-25"
    }
    ```
    
    에러:
    - 404: Todo를 찾을 수 없음
    """
    # 변경할 필드만 필터링
    update_data = {}
    if request.title is not None:
        update_data['title'] = request.title
    if request.description is not None:
        update_data['description'] = request.description
    if request.importance is not None:
        update_data['importance'] = request.importance
    if request.deadline is not None:
        update_data['deadline'] = request.deadline
    
    todo = store.update_todo(todo_id, **update_data)
    
    if not todo:
        raise HTTPException(
            status_code=404,
            detail=f"Todo ID {todo_id}를 찾을 수 없습니다"
        )
    
    return todo


@app.delete(
    "/todos/{todo_id}",
    tags=["Todos"],
    summary="Todo 삭제",
    responses={
        200: {"description": "삭제 성공"},
        404: {"description": "Todo를 찾을 수 없음"}
    }
)
async def delete_todo(todo_id: int):
    """
    Todo를 삭제합니다.
    
    요청: DELETE /todos/1
    
    응답:
    ```json
    {
        "deleted": true,
        "id": 1
    }
    ```
    
    에러:
    - 404: Todo를 찾을 수 없음
    """
    success = store.delete_todo(todo_id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail=f"Todo ID {todo_id}를 찾을 수 없습니다"
        )
    
    return {
        "deleted": True,
        "id": todo_id
    }


@app.post(
    "/todos/{todo_id}/complete",
    response_model=TodoResponse,
    tags=["Todos"],
    summary="Todo 완료 표시"
)
async def complete_todo(todo_id: int):
    """
    Todo를 완료 상태로 표시합니다.
    
    요청: POST /todos/1/complete
    
    응답: 업데이트된 TodoResponse
    
    에러:
    - 404: Todo를 찾을 수 없음
    """
    todo = store.update_todo(todo_id, completed=True)
    
    if not todo:
        raise HTTPException(
            status_code=404,
            detail=f"Todo ID {todo_id}를 찾을 수 없습니다"
        )
    
    return todo


# ==================== 통계 ====================

@app.get(
    "/stats",
    tags=["Stats"],
    summary="Todo 통계"
)
async def get_stats():
    """
    Todo 통계를 반환합니다.
    
    응답 예시:
    ```json
    {
        "total": 3,
        "completed": 1,
        "pending": 2,
        "avg_priority": 62.5
    }
    ```
    """
    return store.get_stats()


# ==================== 데이터 초기화 (개발용) ====================

@app.post(
    "/reset",
    tags=["Admin"],
    summary="데이터 초기화 (개발용)"
)
async def reset_data():
    """
    모든 Todo를 삭제합니다. (개발/테스트용)
    
    응답: {"reset": true}
    """
    global store
    store = TodoStore()
    return {"reset": True, "message": "모든 데이터가 초기화되었습니다"}


@app.post(
    "/seed",
    tags=["Admin"],
    summary="샘플 데이터 생성 (개발용)"
)
async def seed_sample_data():
    """
    테스트용 샘플 데이터를 생성합니다.
    
    응답: 생성된 Todo 목록
    """
    from datetime import timedelta
    
    sample_todos = [
        TodoRequest(
            title="긴급 버그 수정",
            description="프로덕션 서버 에러 해결",
            importance=5,
            deadline=date.today()
        ),
        TodoRequest(
            title="회의 자료 준비",
            description="내일 회의를 위한 자료",
            importance=4,
            deadline=date.today() + timedelta(days=1)
        ),
        TodoRequest(
            title="코드 리뷰",
            description="PR 검토 및 피드백",
            importance=3,
            deadline=date.today() + timedelta(days=2)
        ),
        TodoRequest(
            title="문서 작성",
            description="API 문서 작성",
            importance=2,
            deadline=date.today() + timedelta(days=7)
        ),
    ]
    
    created_todos = []
    for todo_req in sample_todos:
        todo = store.create_todo(todo_req)
        created_todos.append(todo)
    
    return {
        "created": len(created_todos),
        "todos": created_todos
    }


# ==================== 메인 ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "todo_api:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
