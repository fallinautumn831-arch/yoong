import streamlit as st
from db.database import get_users

st.set_page_config(
    page_title="홈앤쇼핑 방송 편성 관리",
    page_icon="📺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 세션 상태 초기화
if 'current_user' not in st.session_state:
    st.session_state.current_user = None

if 'broadcast_saved' not in st.session_state:
    st.session_state.broadcast_saved = False

# 사이드바 사용자 선택
with st.sidebar:
    st.markdown("""
    <div style='text-align: center; padding: 20px 0; border-bottom: 3px solid #FF6600;'>
        <h1 style='color: #FF6600; margin: 0;'>📺</h1>
        <p style='margin: 10px 0 0 0; font-size: 18px; font-weight: bold;'>홈앤쇼핑</p>
        <p style='margin: 0; font-size: 12px; color: #666;'>방송 편성 관리</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # 사용자 선택
    users_df = get_users()
    user_names = [f"{row['display_name']} ({row['role']})" for _, row in users_df.iterrows()]
    user_values = [row['username'] for _, row in users_df.iterrows()]

    selected_user_idx = 0
    if st.session_state.current_user:
        try:
            selected_user_idx = user_values.index(st.session_state.current_user)
        except ValueError:
            pass

    selected = st.selectbox(
        "👤 사용자 선택",
        options=user_values,
        format_func=lambda x: user_names[user_values.index(x)],
        index=selected_user_idx,
        key="user_selectbox"
    )

    st.session_state.current_user = selected

    st.markdown("---")

    # 네비게이션
    st.markdown("### 메뉴")

# Streamlit 네비게이션 설정
pages = [
    st.Page("pages/02_편성표.py", title="📅 편성표", icon="📅"),
    st.Page("pages/03_편성_등록.py", title="➕ 편성 등록", icon="➕"),
]

nav = st.navigation(pages)

# 페이지 렌더링
nav.run()
