"""Todo 모델 및 우선순위 계산 로직"""
from pydantic import BaseModel, Field
from datetime import datetime, timedelta
from typing import Optional
import json
import uuid
from enum import Enum
from config import PRIORITY_WEIGHTS, TODOS_FILE


class UrgencyLevel(str, Enum):
    """시급성 레벨"""
    LOW = "low"           # 1점
    MEDIUM = "medium"     # 2점
    HIGH = "high"         # 3점
    CRITICAL = "critical" # 4점


class ComplexityLevel(str, Enum):
    """복잡도 레벨"""
    SIMPLE = "simple"         # 1점 (쉬움)
    MODERATE = "moderate"     # 2점 (보통)
    COMPLEX = "complex"       # 3점 (어려움)
    VERY_COMPLEX = "very_complex"  # 4점 (매우 어려움)


class TodoItem(BaseModel):
    """Todo 항목 모델"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: Optional[str] = None
    urgency: UrgencyLevel = UrgencyLevel.MEDIUM
    complexity: ComplexityLevel = ComplexityLevel.MODERATE
    due_date: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.now)
    completed: bool = False
    priority_score: float = 0.0

    class Config:
        json_schema_extra = {
            "example": {
                "title": "API 문서 작성",
                "description": "FastAPI 엔드포인트 문서 작성",
                "urgency": "high",
                "complexity": "moderate",
                "due_date": "2026-02-25T23:59:59"
            }
        }


class PriorityCalculator:
    """우선순위 자동 계산 엔진"""
    
    URGENCY_SCORES = {
        UrgencyLevel.LOW: 1.0,
        UrgencyLevel.MEDIUM: 2.0,
        UrgencyLevel.HIGH: 3.0,
        UrgencyLevel.CRITICAL: 4.0,
    }
    
    COMPLEXITY_SCORES = {
        ComplexityLevel.SIMPLE: 1.0,
        ComplexityLevel.MODERATE: 2.0,
        ComplexityLevel.COMPLEX: 3.0,
        ComplexityLevel.VERY_COMPLEX: 4.0,
    }
    
    @classmethod
    def calculate_priority(cls, todo: TodoItem) -> float:
        """
        우선순위 점수 계산 (0~100점)
        
        우선순위 = (시급성_점수 × 0.6 + 복잡도_점수 × 0.3 + 마감임박도 × 0.1) × 25
        
        Args:
            todo: Todo 항목
            
        Returns:
            우선순위 점수 (0~100)
        """
        # 시급성 점수 (0~1 정규화)
        urgency_score = cls.URGENCY_SCORES[todo.urgency] / 4.0
        
        # 복잡도 점수 (0~1 정규화)
        complexity_score = cls.COMPLEXITY_SCORES[todo.complexity] / 4.0
        
        # 마감 임박도 계산 (0~1)
        due_soon_score = cls._calculate_due_soon_score(todo.due_date)
        
        # 가중치 적용
        priority = (
            urgency_score * PRIORITY_WEIGHTS["urgency"] +
            complexity_score * PRIORITY_WEIGHTS["complexity"] +
            due_soon_score * PRIORITY_WEIGHTS["due_soon"]
        ) * 100  # 100점 만점으로 정규화
        
        return round(priority, 2)
    
    @staticmethod
    def _calculate_due_soon_score(due_date: Optional[datetime]) -> float:
        """마감이 임박한 정도 계산 (0~1)"""
        if not due_date:
            return 0.0
        
        now = datetime.now()
        if due_date < now:
            return 1.0  # 마감 지남
        
        days_left = (due_date - now).days
        
        if days_left <= 0:
            return 1.0
        elif days_left == 1:
            return 0.8
        elif days_left <= 3:
            return 0.6
        elif days_left <= 7:
            return 0.3
        else:
            return 0.1


class TodoRepository:
    """Todo 데이터 저장소"""
    
    @staticmethod
    def load_todos() -> list[TodoItem]:
        """JSON에서 Todo 목록 로드"""
        if not TODOS_FILE or not __import__('os').path.exists(TODOS_FILE):
            return []
        
        try:
            with open(TODOS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return [TodoItem(**item) for item in data]
        except Exception:
            return []
    
    @staticmethod
    def save_todos(todos: list[TodoItem]) -> None:
        """Todo 목록을 JSON에 저장"""
        data = []
        for todo in todos:
            todo_dict = todo.model_dump()
            # datetime 객체를 문자열로 변환
            todo_dict['created_at'] = todo.created_at.isoformat()
            if todo_dict['due_date']:
                todo_dict['due_date'] = todo.due_date.isoformat()
            data.append(todo_dict)
        
        with open(TODOS_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    @staticmethod
    def get_all_todos() -> list[TodoItem]:
        """모든 Todo 조회"""
        return TodoRepository.load_todos()
    
    @staticmethod
    def get_todo_by_id(todo_id: str) -> Optional[TodoItem]:
        """특정 Todo 조회"""
        todos = TodoRepository.load_todos()
        for todo in todos:
            if todo.id == todo_id:
                return todo
        return None
    
    @staticmethod
    def create_todo(todo: TodoItem) -> TodoItem:
        """새 Todo 생성"""
        todos = TodoRepository.load_todos()
        # 우선순위 자동 계산
        todo.priority_score = PriorityCalculator.calculate_priority(todo)
        todos.append(todo)
        TodoRepository.save_todos(todos)
        return todo
    
    @staticmethod
    def update_todo(todo_id: str, updated_todo: TodoItem) -> Optional[TodoItem]:
        """Todo 업데이트"""
        todos = TodoRepository.load_todos()
        for i, todo in enumerate(todos):
            if todo.id == todo_id:
                updated_todo.id = todo_id
                updated_todo.created_at = todo.created_at
                # 우선순위 재계산
                updated_todo.priority_score = PriorityCalculator.calculate_priority(updated_todo)
                todos[i] = updated_todo
                TodoRepository.save_todos(todos)
                return updated_todo
        return None
    
    @staticmethod
    def delete_todo(todo_id: str) -> bool:
        """Todo 삭제"""
        todos = TodoRepository.load_todos()
        initial_length = len(todos)
        todos = [todo for todo in todos if todo.id != todo_id]
        
        if len(todos) < initial_length:
            TodoRepository.save_todos(todos)
            return True
        return False
    
    @staticmethod
    def get_sorted_todos(sort_by: str = "priority") -> list[TodoItem]:
        """Todo 정렬 (기본값: 우선순위 내림차순)"""
        todos = TodoRepository.load_todos()
        
        if sort_by == "priority":
            return sorted(todos, key=lambda x: x.priority_score, reverse=True)
        elif sort_by == "due_date":
            return sorted(
                todos,
                key=lambda x: x.due_date or datetime.max,
                reverse=False
            )
        elif sort_by == "created":
            return sorted(todos, key=lambda x: x.created_at, reverse=True)
        
        return todos
