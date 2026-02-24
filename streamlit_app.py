"""Streamlit UI for Todo App with Auto-Priority Calculation"""
import streamlit as st
import requests
from datetime import datetime, date
from typing import Optional

# ==================== 페이지 설정 ====================
st.set_page_config(
    page_title="📝 우선순위 자동 계산 Todo 앱",
    page_icon="📝",
    layout="centered"
)

# ==================== API 설정 ====================
API_BASE_URL = "http://localhost:8000"

# ==================== 헬퍼 함수 ====================

def check_api_connection():
    """API 연결 확인"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def get_todos():
    """Todo 목록 조회 (우선순위순 정렬)"""
    try:
        response = requests.get(f"{API_BASE_URL}/todos", timeout=5)
        if response.status_code == 200:
            return response.json()["todos"]
        return []
    except:
        return []


def create_todo(title: str, importance: int, deadline: Optional[date]):
    """Todo 생성"""
    try:
        payload = {
            "title": title,
            "importance": importance,
            "deadline": deadline.isoformat() if deadline else None
        }
        response = requests.post(f"{API_BASE_URL}/todos", json=payload, timeout=5)
        return response.status_code == 201
    except:
        return False


def toggle_complete(todo_id: int):
    """완료 상태 토글"""
    try:
        response = requests.post(f"{API_BASE_URL}/todos/{todo_id}/complete", timeout=5)
        return response.status_code == 200
    except:
        return False


def delete_todo(todo_id: int):
    """Todo 삭제"""
    try:
        response = requests.delete(f"{API_BASE_URL}/todos/{todo_id}", timeout=5)
        return response.status_code == 200
    except:
        return False


def update_todo(todo_id: int, importance: int, deadline: Optional[date]):
    """Todo 수정 (중요도, 마감일)"""
    try:
        payload = {
            "importance": importance,
            "deadline": deadline.isoformat() if deadline else None
        }
        response = requests.put(f"{API_BASE_URL}/todos/{todo_id}", json=payload, timeout=5)
        return response.status_code == 200
    except:
        return False


def toggle_edit_mode(todo_id: int):
    """수정 모드 토글"""
    key = f"edit_{todo_id}"
    st.session_state[key] = not st.session_state.get(key, False)


def update_todo_and_close(todo_id: int, importance: int, deadline: Optional[date]):
    """Todo 수정 후 수정 모드 닫기"""
    if update_todo(todo_id, importance, deadline):
        st.session_state[f"edit_{todo_id}"] = False


def get_priority_badge(score: float):
    """우선순위 배지"""
    if score >= 75:
        return "🔴 CRITICAL"
    elif score >= 50:
        return "🟠 HIGH"
    elif score >= 25:
        return "🟡 MEDIUM"
    else:
        return "🟢 LOW"


def format_deadline(deadline_str: Optional[str]):
    """마감일 표시"""
    if not deadline_str:
        return "마감일 없음"
    
    try:
        deadline = datetime.fromisoformat(deadline_str.replace('Z', '+00:00')).date()
        today = date.today()
        diff = (deadline - today).days
        
        if diff < 0:
            return f"⚠️ {-diff}일 지남"
        elif diff == 0:
            return "🔥 오늘"
        elif diff == 1:
            return "⏰ 내일"
        else:
            return f"📅 {diff}일 남음"
    except:
        return "마감일 없음"


# ==================== 메인 UI ====================

def main():
    # 헤더
    st.title("📝 우선순위 자동 계산 Todo 앱")
    
    # API 연결 확인
    if not check_api_connection():
        st.error("🔴 **API 서버에 연결할 수 없습니다**")
        st.info("FastAPI 서버를 먼저 실행하세요:")
        st.code("python -m uvicorn todo_api:app --reload", language="bash")
        st.stop()
    
    st.success("🟢 API 연결됨")
    st.markdown("---")
    
    # ==================== Todo 추가 폼 ====================
    st.subheader("➕ 새로운 할일 추가")
    
    with st.form("add_todo", clear_on_submit=True):
        col1, col2 = st.columns([2, 1])
        
        with col1:
            title = st.text_input(
                "📝 할일 제목",
                placeholder="할일을 입력하세요...",
                max_chars=100
            )
        
        with col2:
            importance = st.slider(
                "💡 중요도 (1-5)",
                min_value=1,
                max_value=5,
                value=3,
                help="중요도가 높을수록 우선순위가 올라갑니다"
            )
        
        deadline = st.date_input(
            "📅 마감일 (선택사항)",
            value=None,
            help="마감일이 가까울수록 우선순위가 올라갑니다"
        )
        
        submit = st.form_submit_button("➕ 추가하기", use_container_width=True)
        
        if submit:
            if not title.strip():
                st.error("❌ 할일 제목을 입력해주세요!")
            else:
                if create_todo(title.strip(), importance, deadline):
                    st.success(f"✅ '{title}' 추가 완료!")
                    st.balloons()
                    st.rerun()
                else:
                    st.error("❌ 추가 실패. 다시 시도해주세요.")
    
    st.markdown("---")
    
    # ==================== Todo 리스트 ====================
    st.subheader("📋 할일 목록 (우선순위순)")
    
    # 필터 옵션
    show_completed = st.checkbox("✅ 완료된 항목도 표시", value=False)
    
    # Todo 목록 조회
    todos = get_todos()
    
    # 완료 항목 필터
    if not show_completed:
        todos = [t for t in todos if not t["completed"]]
    
    if not todos:
        st.info("📭 할일이 없습니다. 위에서 새로운 할일을 추가해보세요!")
    else:
        st.caption(f"총 {len(todos)}개의 할일")
        
        for idx, todo in enumerate(todos, 1):
            with st.container(border=True):
                # 상단 행: 순위, 제목, 우선순위
                col1, col2, col3 = st.columns([0.3, 3, 1.5])
                
                with col1:
                    st.markdown(f"### #{idx}")
                
                with col2:
                    status_icon = "✅" if todo["completed"] else "⭕"
                    st.markdown(f"### {status_icon} {todo['title']}")
                
                with col3:
                    badge = get_priority_badge(todo["priority_score"])
                    st.markdown(f"### {badge}")
                
                # 하단 행: 메타 정보
                info_col1, info_col2, info_col3 = st.columns(3)
                
                with info_col1:
                    st.metric("우선순위 점수", f"{todo['priority_score']:.0f}점")
                
                with info_col2:
                    st.metric("중요도", f"{todo['importance']}/5")
                
                with info_col3:
                    deadline_text = format_deadline(todo.get("deadline"))
                    st.metric("마감일", deadline_text)
                
                # 액션 버튼
                btn_col1, btn_col2, btn_col3 = st.columns(3)
                
                with btn_col1:
                    if not todo["completed"]:
                        if st.button("✅ 완료하기", key=f"complete_{todo['id']}", use_container_width=True):
                            if toggle_complete(todo['id']):
                                st.success("완료 처리되었습니다!")
                                st.rerun()
                    else:
                        st.button("✅ 완료됨", key=f"completed_{todo['id']}", disabled=True, use_container_width=True)
                
                with btn_col2:
                    st.button(
                        "✏️ 수정",
                        key=f"edit_btn_{todo['id']}",
                        on_click=toggle_edit_mode,
                        args=(todo['id'],),
                        use_container_width=True
                    )
                
                with btn_col3:
                    if st.button("🗑️ 삭제", key=f"delete_{todo['id']}", use_container_width=True):
                        if delete_todo(todo['id']):
                            st.success("삭제되었습니다!")
                            st.rerun()
                
                # 수정 폼
                if st.session_state.get(f"edit_{todo['id']}", False):
                    st.divider()
                    st.write("📝 **수정**")
                    
                    edit_col1, edit_col2 = st.columns(2)
                    
                    with edit_col1:
                        new_importance = st.slider(
                            "중요도 수정",
                            min_value=1,
                            max_value=5,
                            value=todo["importance"],
                            key=f"edit_importance_{todo['id']}"
                        )
                    
                    with edit_col2:
                        if todo.get("deadline"):
                            deadline_date = datetime.fromisoformat(todo["deadline"]).date()
                        else:
                            deadline_date = None
                        
                        new_deadline = st.date_input(
                            "마감일 수정",
                            value=deadline_date,
                            key=f"edit_deadline_{todo['id']}"
                        )
                    
                    # 수정 저장 버튼
                    save_col1, save_col2 = st.columns(2)
                    
                    with save_col1:
                        if st.button("💾 저장", key=f"save_edit_{todo['id']}", use_container_width=True):
                            if update_todo(todo['id'], new_importance, new_deadline):
                                st.success("수정되었습니다!")
                                st.session_state[f"edit_{todo['id']}"] = False
                                st.rerun()
                            else:
                                st.error("수정 실패!")
                    
                    with save_col2:
                        if st.button("❌ 취소", key=f"cancel_edit_{todo['id']}", use_container_width=True):
                            st.session_state[f"edit_{todo['id']}"] = False
                            st.rerun()
    
    # ==================== 하단 정보 ====================
    st.markdown("---")
    
    with st.expander("ℹ️ 우선순위 계산 방법"):
        st.markdown("""
        ### 우선순위는 어떻게 계산되나요?
        
        ```
        우선순위 = (중요도/5 × 0.6 + 마감긴급도 × 0.4) × 100
        ```
        
        **중요도 (60% 비중)**
        - 1: 낮음 (20점)
        - 3: 보통 (60점)
        - 5: 높음 (100점)
        
        **마감긴급도 (40% 비중)**
        - 마감 지남/오늘: 1.0 (40점)
        - 내일: 0.9 (36점)
        - 2-3일: 0.7 (28점)
        - 4-7일: 0.5 (20점)
        - 8-14일: 0.3 (12점)
        - 15일 이상: 0.1 (4점)
        
        **예시**
        - 중요도 5 + 오늘 마감 = **100점 🔴 CRITICAL**
        - 중요도 3 + 7일 남음 = **56점 🟠 HIGH**
        - 중요도 2 + 마감일 없음 = **24점 🟢 LOW**
        """)


if __name__ == "__main__":
    main()
