import streamlit as st
from db.database import get_broadcast_slot
from components.broadcast_form import render_broadcast_form

st.set_page_config(page_title="편성 등록", layout="wide")

st.title("➕ 방송 편성 등록")

# 수정 모드 확인
is_edit = 'edit_slot_id' in st.session_state and st.session_state.edit_slot_id

slot_data = None
if is_edit:
    slot_data = get_broadcast_slot(st.session_state.edit_slot_id)
    if slot_data:
        st.info(f"📝 수정 모드: {slot_data['product_name']} @ {slot_data['channel_name']}")
        # Dict로 변환
        slot_data = dict(slot_data)

def after_save():
    """저장 후 콜백"""
    st.session_state.edit_slot_id = None
    st.balloons()
    # 편성표로 이동
    import time
    time.sleep(1)
    st.switch_page("pages/02_편성표.py")

# 폼 렌더링
render_broadcast_form(slot_data=slot_data, on_save_callback=after_save)

st.markdown("---")

col1, col2 = st.columns(2)
with col1:
    if st.button("← 편성표로 돌아가기", use_container_width=True):
        st.session_state.edit_slot_id = None
        st.switch_page("pages/02_편성표.py")
