"""프로젝트 설정"""
import os
from dotenv import load_dotenv

load_dotenv()

# API 설정
API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", 8000))
API_BASE_URL = f"http://{API_HOST}:{API_PORT}"

# 데이터 저장 경로
DATA_DIR = os.path.dirname(os.path.abspath(__file__))
TODOS_FILE = os.path.join(DATA_DIR, "todos.json")

# 우선순위 계산 가중치
PRIORITY_WEIGHTS = {
    "urgency": 0.6,      # 시급성 가중치 (60%)
    "complexity": 0.3,   # 복잡도 가중치 (30%)
    "due_soon": 0.1      # 마감이 임박했는지 (10%)
}
