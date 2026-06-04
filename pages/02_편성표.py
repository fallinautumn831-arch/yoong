import streamlit as st
import pandas as pd
from datetime import datetime
from db.database import (
    get_broadcast_slots_by_date, get_broadcast_slot,
    get_channels, delete_broadcast_slot
)
from utils.formatters import format_krw, format_time_range
from components.broadcast_form import render_broadcast_form

st.set_page_config(page_title="편성표", layout="wide")

st.markdown("""
<style>
    .status-편성 { background-color: #FFF3E0; }
    .status-확정 { background-color: #E8F5E9; }
    .status-방송중 { background-color: #E3F2FD; }
    .status-완료 { background-color: #F3E5F5; }
    .status-취소 { background-color: #FFEBEE; }
</style>
""", unsafe_allow_html=True)

st.title("📅 방송 편성표")

# 필터 영역
col1, col2, col3, col4 = st.columns(4)

with col1:
    selected_date = st.date_input(
        "방송일자",
        value=datetime.now(),
        key="schedule_date"
    )

with col2:
    channels_df = get_channels()
    channel_options = {row['channel_id']: row['channel_name'] for _, row in channels_df.iterrows()}
    selected_channels = st.multiselect(
        "채널 필터",
        options=list(channel_options.keys()),
        format_func=lambda x: channel_options[x],
        default=list(channel_options.keys()),
        key="schedule_channels"
    )

with col3:
    status_options = ["편성", "확정", "방송중", "완료", "취소"]
    selected_statuses = st.multiselect(
        "상태 필터",
        status_options,
        default=status_options,
        key="schedule_status"
    )

with col4:
    search_query = st.text_input(
        "상품명 검색",
        placeholder="상품 검색",
        key="schedule_search"
    )

st.markdown("---")

# 편성 데이터 로드
slots_df = get_broadcast_slots_by_date(selected_date.isoformat())

# 필터 적용
if len(slots_df) > 0:
    if selected_channels:
        slots_df = slots_df[slots_df['channel_id'].isin(selected_channels)]

    if selected_statuses:
        slots_df = slots_df[slots_df['status'].isin(selected_statuses)]

    if search_query:
        slots_df = slots_df[slots_df['product_name'].str.contains(search_query, case=False, na=False)]

if len(slots_df) == 0:
    st.info("📭 해당하는 편성이 없습니다.")
else:
    # 피벗 테이블 생성 (시간대 × 채널)
    slots_df['display_text'] = slots_df.apply(
        lambda row: f"**{row['product_name']}**\n{row['host_name']} | {format_krw(row['target_sales_amount'])}",
        axis=1
    )

    pivot_df = slots_df.pivot_table(
        index='start_time',
        columns='channel_name',
        values='display_text',
        aggfunc='first'
    )

    # 스타일 함수
    def style_cell(val):
        if pd.isna(val):
            return ''
        # 텍스트에서 상태 찾기 (이 예제에서는 단순화)
        return 'background-color: #FFF3E0; font-size: 12px;'

    styled_pivot = pivot_df.style.applymap(style_cell)

    st.dataframe(
        styled_pivot,
        use_container_width=True,
        height=500,
        key="schedule_grid"
    )

    st.markdown("---")

    # 상세 목록 보기
    st.markdown("### 상세 편성 목록")

    display_df = slots_df[[
        'slot_id', 'channel_name', 'product_name', 'start_time', 'end_time',
        'host_name', 'target_sales_amount', 'actual_sales_amount', 'status'
    ]].copy()

    display_df['시간'] = display_df.apply(
        lambda row: format_time_range(row['start_time'], row['end_time']),
        axis=1
    )

    display_df['목표금액'] = display_df['target_sales_amount'].apply(format_krw)
    display_df['실적금액'] = display_df['actual_sales_amount'].apply(format_krw)

    display_cols = ['channel_name', 'product_name', '시간', 'host_name', '목표금액', '실적금액', 'status']
    display_df = display_df[display_cols]
    display_df.columns = ['채널', '상품명', '시간', '쇼호스트', '목표금액', '실적금액', '상태']

    # 선택 가능한 테이블
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        key="schedule_list"
    )

    st.markdown("---")

    # 수정/삭제 영역
    st.markdown("### 편성 관리")

    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        slot_ids = [f"[{row['channel_name']}] {row['product_name']} ({row['start_time']})" for _, row in slots_df.iterrows()]
        slot_values = slots_df['slot_id'].tolist()

        if len(slot_ids) > 0:
            selected_idx = st.selectbox(
                "편성 선택",
                range(len(slot_ids)),
                format_func=lambda x: slot_ids[x],
                key="slot_select"
            )
            selected_slot_id = slot_values[selected_idx]

            slot_detail = get_broadcast_slot(selected_slot_id)

            if slot_detail:
                st.markdown(f"**선택된 편성:** {slot_detail['product_name']} @ {slot_detail['channel_name']}")

    with col2:
        if st.button("✏️ 수정", use_container_width=True, key="edit_btn"):
            st.session_state.edit_slot_id = selected_slot_id
            st.switch_page("pages/03_편성_등록.py")

    with col3:
        if st.button("🗑️ 삭제", use_container_width=True, key="delete_btn"):
            try:
                delete_broadcast_slot(selected_slot_id)
                st.success("✅ 편성이 삭제되었습니다.")
                st.rerun()
            except Exception as e:
                st.error(f"삭제 중 오류: {str(e)}")

st.markdown("---")

# 새 편성 추가 버튼
if st.button("➕ 새 편성 추가", use_container_width=True, key="new_broadcast_btn"):
    st.switch_page("pages/03_편성_등록.py")
