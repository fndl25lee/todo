"""Streamlit 웹 UI"""
import streamlit as st
import requests
import json
from datetime import datetime, timedelta
from typing import Optional
import pandas as pd

# 페이지 설정
st.set_page_config(
    page_title="📝 Todo 앱 - 우선순위 자동 계산",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== 설정 ====================
API_BASE_URL = "http://localhost:8000/api"

# ==================== 스타일 ====================
st.markdown("""
    <style>
    .priority-critical {
        background-color: #ff4444;
        color: white;
        padding: 8px 12px;
        border-radius: 4px;
        font-weight: bold;
    }
    .priority-high {
        background-color: #ff9800;
        color: white;
        padding: 8px 12px;
        border-radius: 4px;
        font-weight: bold;
    }
    .priority-medium {
        background-color: #ffc107;
        color: black;
        padding: 8px 12px;
        border-radius: 4px;
        font-weight: bold;
    }
    .priority-low {
        background-color: #4caf50;
        color: white;
        padding: 8px 12px;
        border-radius: 4px;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)


# ==================== 헬퍼 함수 ====================

@st.cache_resource
def get_api_health():
    """API 서버 상태 확인"""
    try:
        response = requests.get(f"{API_BASE_URL.replace('/api', '')}health", timeout=2)
        return response.status_code == 200
    except:
        return False


def fetch_todos(sort_by: str = "priority", completed: Optional[bool] = None):
    """Todo 목록 조회"""
    try:
        params = {"sort_by": sort_by}
        if completed is not None:
            params["completed"] = completed
        
        response = requests.get(f"{API_BASE_URL}/todos", params=params, timeout=5)
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        st.error(f"❌ Todo 조회 실패: {str(e)}")
        return []


def create_todo(title: str, description: str, urgency: str, complexity: str, due_date: Optional[datetime]):
    """새로운 Todo 생성"""
    try:
        payload = {
            "title": title,
            "description": description or None,
            "urgency": urgency,
            "complexity": complexity,
            "due_date": due_date.isoformat() if due_date else None
        }
        
        response = requests.post(f"{API_BASE_URL}/todos", json=payload, timeout=5)
        if response.status_code == 201:
            return response.json()
        else:
            st.error(f"❌ 생성 실패: {response.text}")
            return None
    except Exception as e:
        st.error(f"❌ 오류: {str(e)}")
        return None


def update_todo(todo_id: str, **kwargs):
    """Todo 수정"""
    try:
        payload = {k: v for k, v in kwargs.items() if v is not None}
        response = requests.put(f"{API_BASE_URL}/todos/{todo_id}", json=payload, timeout=5)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"❌ 수정 실패: {response.text}")
            return None
    except Exception as e:
        st.error(f"❌ 오류: {str(e)}")
        return None


def delete_todo(todo_id: str):
    """Todo 삭제"""
    try:
        response = requests.delete(f"{API_BASE_URL}/todos/{todo_id}", timeout=5)
        if response.status_code == 200:
            return True
        else:
            st.error(f"❌ 삭제 실패: {response.text}")
            return False
    except Exception as e:
        st.error(f"❌ 오류: {str(e)}")
        return False


def complete_todo(todo_id: str):
    """Todo 완료 표시"""
    try:
        response = requests.post(f"{API_BASE_URL}/todos/{todo_id}/complete", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"❌ 오류: {str(e)}")
        return None


def get_priority_stats():
    """우선순위 통계 조회"""
    try:
        response = requests.get(f"{API_BASE_URL}/todos/priority/stats", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"❌ 통계 조회 실패: {str(e)}")
        return None


def get_priority_level_badge(score: float) -> str:
    """우선순위 점수에 따른 배지"""
    if score >= 75:
        return "🔴 CRITICAL"
    elif score >= 50:
        return "🟠 HIGH"
    elif score >= 25:
        return "🟡 MEDIUM"
    else:
        return "🟢 LOW"


# ==================== 주 페이지 ====================

def main():
    """메인 페이지"""
    
    # 헤더
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.title("📝 우선순위 자동 계산 Todo 앱")
    
    with col3:
        if get_api_health():
            st.success("🟢 API 연결됨")
        else:
            st.error("🔴 API 연결 실패 - FastAPI 서버를 시작하세요")
            st.stop()
    
    st.markdown("---")
    
    # 탭 구성
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Todo 관리",
        "📊 통계",
        "➕ 새로 추가",
        "🔧 설정"
    ])
    
    # ==================== Tab 1: Todo 관리 ====================
    with tab1:
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.subheader("📌 할일 목록")
        
        with col2:
            sort_option = st.selectbox(
                "정렬:",
                options=["priority", "due_date", "created"],
                format_func=lambda x: {
                    "priority": "우선순위순",
                    "due_date": "마감일순",
                    "created": "생성일순"
                }[x],
                key="sort_select"
            )
        
        # Todo 필터
        filter_col1, filter_col2 = st.columns(2)
        with filter_col1:
            show_completed = st.checkbox("완료된 항목 보기", value=False)
        
        with filter_col2:
            search_term = st.text_input("검색:", placeholder="제목으로 검색...")
        
        # Todo 목록 조회
        todos = fetch_todos(
            sort_by=sort_option,
            completed=None if show_completed else False
        )
        
        if not todos:
            st.info("📭 할일이 없습니다. 새로운 할일을 추가해보세요!")
        else:
            # 검색 필터링
            if search_term:
                todos = [t for t in todos if search_term.lower() in t["title"].lower()]
            
            # Todo 표시
            for todo in todos:
                with st.container(border=True):
                    col1, col2, col3, col4 = st.columns([3, 1, 1, 2])
                    
                    with col1:
                        # 제목과 우선순위
                        priority_badge = get_priority_level_badge(todo["priority_score"])
                        status_icon = "✅" if todo["completed"] else "⭕"
                        st.markdown(
                            f"{status_icon} **{todo['title']}** {priority_badge}"
                        )
                        
                        # 설명
                        if todo["description"]:
                            st.caption(todo["description"])
                        
                        # 메타데이터
                        meta_cols = st.columns(4)
                        with meta_cols[0]:
                            urgency_emoji = {
                                "low": "🟢",
                                "medium": "🟡",
                                "high": "🟠",
                                "critical": "🔴"
                            }[todo["urgency"]]
                            st.caption(f"{urgency_emoji} 시급성: {todo['urgency'].upper()}")
                        
                        with meta_cols[1]:
                            complexity_emoji = {
                                "simple": "1️⃣",
                                "moderate": "2️⃣",
                                "complex": "3️⃣",
                                "very_complex": "4️⃣"
                            }[todo["complexity"]]
                            st.caption(f"{complexity_emoji} 복잡도: {todo['complexity'].upper()}")
                        
                        with meta_cols[2]:
                            if todo["due_date"]:
                                due_dt = datetime.fromisoformat(todo["due_date"])
                                days_left = (due_dt - datetime.now()).days
                                if days_left < 0:
                                    st.caption(f"⏰ 마감: {days_left}일 지남 ({due_dt.strftime('%m-%d %H:%M')})")
                                elif days_left == 0:
                                    st.caption(f"⏰ 마감: 오늘 ({due_dt.strftime('%m-%d %H:%M')})")
                                else:
                                    st.caption(f"⏰ 마감: {days_left}일 남음 ({due_dt.strftime('%m-%d %H:%M')})")
                        
                        with meta_cols[3]:
                            st.caption(f"📍 점수: {todo['priority_score']}/100")
                    
                    # 우선순위 점수 바
                    with col2:
                        st.metric("우선순위", f"{todo['priority_score']:.0f}/100")
                    
                    # 액션 버튼
                    with col3:
                        if not todo["completed"]:
                            if st.button("✅ 완료", key=f"complete_{todo['id']}", use_container_width=True):
                                complete_todo(todo["id"])
                                st.rerun()
                    
                    with col4:
                        col4_1, col4_2 = st.columns(2)
                        with col4_1:
                            if st.button("✏️ 수정", key=f"edit_{todo['id']}", use_container_width=True):
                                st.session_state[f"show_edit_{todo['id']}"] = True
                        
                        with col4_2:
                            if st.button("🗑️ 삭제", key=f"delete_{todo['id']}", use_container_width=True):
                                delete_todo(todo["id"])
                                st.rerun()
                    
                    # 수정 폼
                    if st.session_state.get(f"show_edit_{todo['id']}", False):
                        st.divider()
                        st.write("수정:")
                        
                        edit_col1, edit_col2 = st.columns(2)
                        with edit_col1:
                            new_title = st.text_input("제목", value=todo["title"], key=f"edit_title_{todo['id']}")
                            new_urgency = st.selectbox(
                                "시급성",
                                options=["low", "medium", "high", "critical"],
                                index=["low", "medium", "high", "critical"].index(todo["urgency"]),
                                key=f"edit_urgency_{todo['id']}"
                            )
                        
                        with edit_col2:
                            new_complexity = st.selectbox(
                                "복잡도",
                                options=["simple", "moderate", "complex", "very_complex"],
                                index=["simple", "moderate", "complex", "very_complex"].index(todo["complexity"]),
                                key=f"edit_complexity_{todo['id']}"
                            )
                            new_description = st.text_area(
                                "설명",
                                value=todo.get("description", ""),
                                key=f"edit_desc_{todo['id']}"
                            )
                        
                        if st.button("💾 저장", key=f"save_edit_{todo['id']}", use_container_width=True):
                            update_todo(
                                todo["id"],
                                title=new_title,
                                urgency=new_urgency,
                                complexity=new_complexity,
                                description=new_description
                            )
                            st.session_state[f"show_edit_{todo['id']}"] = False
                            st.rerun()
    
    # ==================== Tab 2: 통계 ====================
    with tab2:
        st.subheader("📊 우선순위 통계")
        
        stats = get_priority_stats()
        
        if stats:
            # 메트릭
            metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
            
            with metric_col1:
                st.metric("📌 전체 Todo", stats["total_todos"])
            
            with metric_col2:
                st.metric("✅ 완료됨", stats["completed_todos"])
            
            with metric_col3:
                st.metric("⭕ 대기 중", stats["pending_todos"])
            
            with metric_col4:
                st.metric("🔴 긴급(CRITICAL)", stats["urgent_todos_count"])
            
            st.divider()
            
            # 평균 우선순위
            st.metric("평균 우선순위 점수", f"{stats['avg_priority_score']:.1f}/100")
            
            st.divider()
            
            # 가장 높은 우선순위
            if stats["highest_priority_todo"]:
                highest = stats["highest_priority_todo"]
                st.write("⭐ **가장 높은 우선순위 Todo**")
                st.info(
                    f"📝 **{highest['title']}**\n\n"
                    f"점수: **{highest['priority_score']:.1f}/100**\n\n"
                    f"시급성: {highest['urgency'].upper()} | "
                    f"복잡도: {highest['complexity'].upper()}"
                )
            
            # 진행률
            if stats["total_todos"] > 0:
                progress = stats["completed_todos"] / stats["total_todos"]
                st.write("진행률")
                st.progress(progress, text=f"{progress*100:.0f}%")
    
    # ==================== Tab 3: 새로 추가 ====================
    with tab3:
        st.subheader("➕ 새로운 Todo 추가")
        
        with st.form("add_todo_form"):
            title = st.text_input("📝 제목 (필수)", placeholder="할일 제목 입력...")
            description = st.text_area("📄 설명", placeholder="상세 설명 입력...")
            
            col1, col2 = st.columns(2)
            with col1:
                urgency = st.selectbox(
                    "🎯 시급성",
                    options=["low", "medium", "high", "critical"],
                    format_func=lambda x: {
                        "low": "🟢 낮음",
                        "medium": "🟡 중간",
                        "high": "🟠 높음",
                        "critical": "🔴 긴급"
                    }[x]
                )
                
                complexity = st.selectbox(
                    "⚙️ 복잡도",
                    options=["simple", "moderate", "complex", "very_complex"],
                    format_func=lambda x: {
                        "simple": "1️⃣ 간단",
                        "moderate": "2️⃣ 보통",
                        "complex": "3️⃣ 어려움",
                        "very_complex": "4️⃣ 매우 어려움"
                    }[x]
                )
            
            with col2:
                due_date = st.date_input(
                    "📅 마감일 (선택)",
                    value=None
                )
                due_time = st.time_input("⏰ 마감 시간 (선택)", value=None)
            
            # 우선순위 미리보기
            if urgency or complexity:
                st.divider()
                st.write("**예상 우선순위:**")
                
                # 간단한 계산 (정확한 계산은 서버에서)
                urgency_score = {"low": 1, "medium": 2, "high": 3, "critical": 4}[urgency] / 4
                complexity_score = {"simple": 1, "moderate": 2, "complex": 3, "very_complex": 4}[complexity] / 4
                preview_score = (urgency_score * 0.6 + complexity_score * 0.3) * 100
                
                st.metric("예상 점수", f"{preview_score:.0f}/100")
            
            if st.form_submit_button("➕ 추가", use_container_width=True):
                if not title:
                    st.error("❌ 제목을 입력해주세요!")
                else:
                    # 마감일 시간 결합
                    final_due_date = None
                    if due_date and due_time:
                        final_due_date = datetime.combine(due_date, due_time)
                    elif due_date:
                        final_due_date = datetime.combine(due_date, datetime.min.time())
                    
                    result = create_todo(
                        title=title,
                        description=description,
                        urgency=urgency,
                        complexity=complexity,
                        due_date=final_due_date
                    )
                    
                    if result:
                        st.success(f"✅ '{title}'이(가) 추가되었습니다!")
                        st.info(f"📊 우선순위 점수: **{result['priority_score']:.1f}/100** {get_priority_level_badge(result['priority_score'])}")
                        st.rerun()
    
    # ==================== Tab 4: 설정 ====================
    with tab4:
        st.subheader("🔧 설정")
        
        st.write("**API 설정**")
        st.code(f"API BASE URL: {API_BASE_URL}", language=None)
        
        st.divider()
        
        st.write("**개발자 도구**")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🌱 샘플 데이터 생성", use_container_width=True):
                try:
                    response = requests.post(f"{API_BASE_URL}/seed", timeout=5)
                    if response.status_code == 200:
                        data = response.json()
                        st.success(f"✅ {len(data)}개의 샘플 데이터 생성 완료!")
                        st.rerun()
                except Exception as e:
                    st.error(f"❌ 오류: {str(e)}")
        
        with col2:
            if st.button("🗑️ 모든 데이터 삭제", use_container_width=True):
                try:
                    response = requests.post(f"{API_BASE_URL}/reset", timeout=5)
                    if response.status_code == 200:
                        st.success("✅ 모든 데이터가 삭제되었습니다!")
                        st.rerun()
                except Exception as e:
                    st.error(f"❌ 오류: {str(e)}")
        
        with col3:
            if st.button("🔄 새로고침", use_container_width=True):
                st.rerun()
        
        st.divider()
        
        st.write("**우선순위 계산 알고리즘**")
        st.markdown("""
        우선순위 = (시급성_점수 × 0.6 + 복잡도_점수 × 0.3 + 마감임박도 × 0.1) × 100
        
        - **시급성 (60%)**: 작업의 긴급 정도
        - **복잡도 (30%)**: 작업의 난이도/소요 시간
        - **마감임박도 (10%)**: 마감일까지 남은 시간
        """)


if __name__ == "__main__":
    main()
