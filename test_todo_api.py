"""
FastAPI Todo API 테스트
"""

import pytest
from fastapi.testclient import TestClient
from datetime import date, timedelta
from todo_api import app

client = TestClient(app)


class TestHealthCheck:
    """헬스 체크 테스트"""
    
    def test_health_check(self):
        """API 상태 확인"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "OK"


class TestCreateTodo:
    """Todo 생성 테스트"""
    
    def setup_method(self):
        client.post("/reset")
    
    def test_create_todo_with_all_fields(self):
        """모든 필드를 포함한 Todo 생성"""
        response = client.post("/todos", json={
            "title": "프로젝트 제출",
            "description": "완성된 프로젝트 제출",
            "importance": 5,
            "deadline": "2026-02-24"
        })
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "프로젝트 제출"
        assert data["priority_score"] == 100.0
        assert "CRITICAL" in data["priority_level"]


class TestGetTodos:
    """Todo 조회 테스트"""
    
    def setup_method(self):
        client.post("/reset")
        client.post("/todos", json={"title": "긴급", "importance": 5})
        client.post("/todos", json={"title": "중간", "importance": 3})
    
    def test_get_all_todos(self):
        """전체 Todo 조회"""
        response = client.get("/todos")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert len(data["todos"]) == 2
    
    def test_todos_sorted_by_priority(self):
        """우선순위순 정렬 확인"""
        response = client.get("/todos")
        todos = response.json()["todos"]
        
        # 첫 번째가 우선순위가 높아야 함
        assert todos[0]["importance"] >= todos[1]["importance"]


class TestCompleteTodo:
    """Todo 완료 테스트"""
    
    def setup_method(self):
        client.post("/reset")
        resp = client.post("/todos", json={"title": "할일", "importance": 3})
        self.todo_id = resp.json()["id"]
    
    def test_complete_todo(self):
        """Todo 완료 표시"""
        response = client.post(f"/todos/{self.todo_id}/complete")
        assert response.status_code == 200
        assert response.json()["completed"] == True


class TestDeleteTodo:
    """Todo 삭제 테스트"""
    
    def setup_method(self):
        client.post("/reset")
        resp = client.post("/todos", json={"title": "할일", "importance": 3})
        self.todo_id = resp.json()["id"]
    
    def test_delete_todo(self):
        """Todo 삭제"""
        response = client.delete(f"/todos/{self.todo_id}")
        assert response.status_code == 200
        assert response.json()["deleted"] == True
        
        # 삭제된 Todo 조회 실패 확인
        response = client.get(f"/todos/{self.todo_id}")
        assert response.status_code == 404


class TestStats:
    """통계 테스트"""
    
    def setup_method(self):
        client.post("/reset")
        
        for i in range(3):
            resp = client.post("/todos", json={"title": f"할일{i}", "importance": 3})
            if i == 0:
                client.post(f"/todos/{resp.json()['id']}/complete")
    
    def test_get_stats(self):
        """통계 조회"""
        response = client.get("/stats")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert data["completed"] == 1
        assert data["pending"] == 2


class TestIntegration:
    """통합 테스트"""
    
    def test_realistic_workflow(self):
        """현실적인 워크플로우"""
        client.post("/reset")
        
        # 1. Todo 생성
        resp1 = client.post("/todos", json={
            "title": "긴급 버그",
            "importance": 5,
            "deadline": str(date.today())
        })
        todo1_id = resp1.json()["id"]
        assert resp1.json()["priority_score"] == 100.0
        
        resp2 = client.post("/todos", json={
            "title": "회의 준비",
            "importance": 4,
            "deadline": str(date.today() + timedelta(days=1))
        })
        
        # 2. 목록 조회 (우선순위순)
        response = client.get("/todos")
        todos = response.json()["todos"]
        assert todos[0]["title"] == "긴급 버그"  # 첫 번째가 높은 우선순위
        
        # 3. Todo 수정
        response = client.put(f"/todos/{todo1_id}", json={
            "title": "긴급 버그 (완료중)",
            "importance": 5
        })
        assert response.status_code == 200
        
        # 4. Todo 완료
        response = client.post(f"/todos/{todo1_id}/complete")
        assert response.json()["completed"] == True
        
        # 5. 통계
        response = client.get("/stats")
        data = response.json()
        assert data["completed"] == 1
        assert data["pending"] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
