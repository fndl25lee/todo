"""테스트 코드"""
import pytest
import os
import json
from datetime import datetime, timedelta
from models import (
    TodoItem, 
    PriorityCalculator, 
    TodoRepository,
    UrgencyLevel,
    ComplexityLevel
)


class TestPriorityCalculator:
    """우선순위 계산 로직 테스트"""
    
    def test_critical_urgency_high_priority(self):
        """긴급한 작업은 높은 우선순위"""
        todo = TodoItem(
            title="긴급 버그 수정",
            urgency=UrgencyLevel.CRITICAL,
            complexity=ComplexityLevel.SIMPLE
        )
        score = PriorityCalculator.calculate_priority(todo)
        assert score > 50, f"낮은 점수: {score}"
    
    def test_low_urgency_low_priority(self):
        """낮은 시급성은 낮은 우선순위"""
        todo = TodoItem(
            title="문서 정리",
            urgency=UrgencyLevel.LOW,
            complexity=ComplexityLevel.SIMPLE
        )
        score = PriorityCalculator.calculate_priority(todo)
        assert score < 30, f"높은 점수: {score}"
    
    def test_due_date_affects_priority(self):
        """마감일이 임박할수록 우선순위 증가"""
        tomorrow = datetime.now() + timedelta(days=1)
        todo_soon = TodoItem(
            title="내일 마감인 작업",
            urgency=UrgencyLevel.MEDIUM,
            complexity=ComplexityLevel.MODERATE,
            due_date=tomorrow
        )
        score_soon = PriorityCalculator.calculate_priority(todo_soon)
        
        next_month = datetime.now() + timedelta(days=30)
        todo_later = TodoItem(
            title="한 달 뒤 마감인 작업",
            urgency=UrgencyLevel.MEDIUM,
            complexity=ComplexityLevel.MODERATE,
            due_date=next_month
        )
        score_later = PriorityCalculator.calculate_priority(todo_later)
        
        assert score_soon > score_later, \
            f"임박 작업({score_soon}) > 여유로운 작업({score_later})"
    
    def test_complexity_affects_priority(self):
        """복잡한 작업은 높은 우선순위"""
        todo_simple = TodoItem(
            title="간단한 작업",
            urgency=UrgencyLevel.HIGH,
            complexity=ComplexityLevel.SIMPLE
        )
        score_simple = PriorityCalculator.calculate_priority(todo_simple)
        
        todo_complex = TodoItem(
            title="복잡한 작업",
            urgency=UrgencyLevel.HIGH,
            complexity=ComplexityLevel.VERY_COMPLEX
        )
        score_complex = PriorityCalculator.calculate_priority(todo_complex)
        
        assert score_complex > score_simple, \
            f"복잡 작업({score_complex}) > 간단 작업({score_simple})"


class TestTodoRepository:
    """Todo 저장소 테스트"""
    
    @pytest.fixture
    def temp_todos_file(self, tmp_path):
        """임시 파일 생성"""
        import models
        temp_file = tmp_path / "todos.json"
        original_file = models.TODOS_FILE
        models.TODOS_FILE = str(temp_file)
        yield str(temp_file)
        models.TODOS_FILE = original_file
    
    def test_create_and_retrieve_todo(self, temp_todos_file):
        """Todo 생성 및 조회"""
        import models
        models.TODOS_FILE = temp_todos_file
        
        todo = TodoItem(title="테스트")
        created = TodoRepository.create_todo(todo)
        
        assert created.id is not None
        assert created.priority_score > 0
        
        retrieved = TodoRepository.get_todo_by_id(created.id)
        assert retrieved is not None
        assert retrieved.title == "테스트"
    
    def test_update_todo(self, temp_todos_file):
        """Todo 업데이트"""
        import models
        models.TODOS_FILE = temp_todos_file
        
        todo = TodoItem(title="원본")
        created = TodoRepository.create_todo(todo)
        
        updated = TodoItem(
            title="수정됨",
            urgency=UrgencyLevel.CRITICAL
        )
        result = TodoRepository.update_todo(created.id, updated)
        
        assert result.title == "수정됨"
        assert result.urgency == UrgencyLevel.CRITICAL
    
    def test_delete_todo(self, temp_todos_file):
        """Todo 삭제"""
        import models
        models.TODOS_FILE = temp_todos_file
        
        todo = TodoItem(title="삭제 대상")
        created = TodoRepository.create_todo(todo)
        deleted = TodoRepository.delete_todo(created.id)
        
        assert deleted is True
        retrieved = TodoRepository.get_todo_by_id(created.id)
        assert retrieved is None
    
    def test_sorted_todos_by_priority(self, temp_todos_file):
        """우선순위순 정렬"""
        import models
        models.TODOS_FILE = temp_todos_file
        
        # 다양한 우선순위의 Todo 생성
        todos_data = [
            {"title": "낮음", "urgency": UrgencyLevel.LOW},
            {"title": "높음", "urgency": UrgencyLevel.CRITICAL},
            {"title": "중간", "urgency": UrgencyLevel.MEDIUM},
        ]
        
        for data in todos_data:
            TodoRepository.create_todo(TodoItem(**data))
        
        sorted_todos = TodoRepository.get_sorted_todos("priority")
        
        assert sorted_todos[0].urgency == UrgencyLevel.CRITICAL
        assert sorted_todos[-1].urgency == UrgencyLevel.LOW


if __name__ == "__main__":
    # 간단한 테스트 실행
    print("=" * 50)
    print("우선순위 계산 테스트")
    print("=" * 50)
    
    # 테스트 1: 긴급 작업
    todo_critical = TodoItem(
        title="긴급 버그 수정",
        urgency=UrgencyLevel.CRITICAL,
        complexity=ComplexityLevel.COMPLEX
    )
    score_critical = PriorityCalculator.calculate_priority(todo_critical)
    print(f"❌ 긴급 버그 수정: {score_critical}점")
    
    # 테스트 2: 일반 작업
    todo_normal = TodoItem(
        title="문서 작성",
        urgency=UrgencyLevel.MEDIUM,
        complexity=ComplexityLevel.MODERATE
    )
    score_normal = PriorityCalculator.calculate_priority(todo_normal)
    print(f"📝 문서 작성: {score_normal}점")
    
    # 테스트 3: 낮은 우선순위
    todo_low = TodoItem(
        title="나중에 할 일",
        urgency=UrgencyLevel.LOW,
        complexity=ComplexityLevel.SIMPLE
    )
    score_low = PriorityCalculator.calculate_priority(todo_low)
    print(f"📌 나중에 할 일: {score_low}점")
    
    # 테스트 4: 마감 임박
    tomorrow = datetime.now() + timedelta(days=1)
    todo_urgent_deadline = TodoItem(
        title="내일 제출 과제",
        urgency=UrgencyLevel.HIGH,
        complexity=ComplexityLevel.MODERATE,
        due_date=tomorrow
    )
    score_urgent_deadline = PriorityCalculator.calculate_priority(todo_urgent_deadline)
    print(f"⏰ 내일 제출 과제: {score_urgent_deadline}점")
    
    print("\n✅ 모든 테스트 완료!")
