import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from db.database import (
    get_channels, get_users, get_products,
    search_products, insert_broadcast_slot, update_broadcast_slot
)
from utils.formatters import format_krw
from utils.validators import validate_broadcast_form


def render_broadcast_form(slot_data=None, on_save_callback=None):
    """
    방송 편성 폼 렌더링.
    slot_data: 수정 모드일 때 기존 데이터 (Dict)
    on_save_callback: 저장 성공 시 콜백 함수
    """
    is_edit = slot_data is not None

    with st.form("broadcast_form", border=False):
        st.markdown("### 기본 정보")

        col1, col2, col3 = st.columns(3)
        with col1:
            broadcast_date = st.date_input(
                "방송일자",
                value=slot_data['broadcast_date'] if is_edit and 'broadcast_date' in slot_data else datetime.now(),
                key="form_broadcast_date"
            )

        with col2:
            channels_df = get_channels()
            channel_options = {row['channel_id']: row['channel_name'] for _, row in channels_df.iterrows()}
            selected_channel = st.selectbox(
                "채널",
                options=list(channel_options.keys()),
                format_func=lambda x: channel_options[x],
                index=list(channel_options.keys()).index(slot_data['channel_id']) if is_edit and 'channel_id' in slot_data else 0,
                key="form_channel"
            )

        with col3:
            slot_type_options = ["생방송", "녹화", "재방송", "홈쇼핑"]
            slot_type = st.selectbox(
                "슬롯 유형",
                slot_type_options,
                index=slot_type_options.index(slot_data.get('slot_type', '생방송')) if is_edit else 0,
                key="form_slot_type"
            )

        col1, col2 = st.columns(2)
        with col1:
            start_time = st.time_input(
                "시작 시간",
                value=datetime.strptime(slot_data['start_time'], '%H:%M').time() if is_edit and 'start_time' in slot_data else datetime.strptime('10:00', '%H:%M').time(),
                key="form_start_time"
            )

        with col2:
            end_time = st.time_input(
                "종료 시간",
                value=datetime.strptime(slot_data['end_time'], '%H:%M').time() if is_edit and 'end_time' in slot_data else datetime.strptime('11:00', '%H:%M').time(),
                key="form_end_time"
            )

        status_options = ["편성", "확정", "방송중", "완료", "취소"]
        status = st.selectbox(
            "상태",
            status_options,
            index=status_options.index(slot_data.get('status', '편성')) if is_edit else 0,
            key="form_status"
        )

        st.markdown("### 상품 정보")

        product_search = st.text_input(
            "상품 검색 (상품명/상품코드)",
            placeholder="검색어를 입력하세요",
            key="form_product_search"
        )

        selected_product = None
        selected_product_id = None

        if product_search:
            search_results = search_products(product_search)
            if len(search_results) > 0:
                product_options = {row['product_id']: f"{row['product_name']} ({row['product_code']})" for _, row in search_results.iterrows()}
                selected_product_id = st.selectbox(
                    "상품 선택",
                    options=list(product_options.keys()),
                    format_func=lambda x: product_options[x],
                    key="form_product_select"
                )
                selected_product = search_results[search_results['product_id'] == selected_product_id].iloc[0]
            else:
                st.info("검색 결과가 없습니다.")
        else:
            # 수정 모드에서 기존 상품 표시
            if is_edit and 'product_id' in slot_data:
                products_df = get_products()
                product = products_df[products_df['product_id'] == slot_data['product_id']]
                if len(product) > 0:
                    selected_product = product.iloc[0]
                    selected_product_id = slot_data['product_id']
                    st.info(f"📦 선택된 상품: {selected_product['product_name']} ({selected_product['product_code']})")

        if selected_product is not None:
            col1, col2 = st.columns(2)
            with col1:
                st.metric("카테고리", selected_product.get('category_name', '-'))
            with col2:
                st.metric("단가", format_krw(selected_product.get('unit_price', 0)))

        col1, col2 = st.columns(2)
        with col1:
            host_name = st.text_input(
                "쇼호스트",
                value=slot_data.get('host_name', '') if is_edit else '',
                placeholder="예: 홍길동",
                key="form_host_name"
            )

        with col2:
            users_df = get_users()
            user_options = {row['user_id']: row['display_name'] for _, row in users_df.iterrows()}
            if is_edit and 'pd_name' in slot_data:
                # pd_name을 display_name으로 매칭
                user_id_default = 0
                for uid, uname in user_options.items():
                    if uname == slot_data['pd_name']:
                        user_id_default = list(user_options.keys()).index(uid)
                        break
            else:
                user_id_default = 0

            pd_user_id = st.selectbox(
                "담당 PD",
                options=list(user_options.keys()),
                format_func=lambda x: user_options[x],
                index=user_id_default,
                key="form_pd"
            )
            pd_name = user_options[pd_user_id]

        st.markdown("### 목표 실적")

        col1, col2 = st.columns(2)
        with col1:
            target_sales_qty = st.number_input(
                "목표 판매 수량",
                min_value=0,
                value=int(slot_data.get('target_sales_qty', 0)) if is_edit else 0,
                key="form_target_qty"
            )

        with col2:
            target_sales_amount = st.number_input(
                "목표 판매 금액(₩)",
                min_value=0,
                value=int(slot_data.get('target_sales_amount', 0)) if is_edit else 0,
                step=10000,
                key="form_target_amount"
            )

        if status == "완료":
            st.markdown("**실적 입력 (방송 완료)**")
            col1, col2 = st.columns(2)
            with col1:
                actual_sales_qty = st.number_input(
                    "실적 판매 수량",
                    min_value=0,
                    value=int(slot_data.get('actual_sales_qty', 0)) if is_edit else 0,
                    key="form_actual_qty"
                )
            with col2:
                actual_sales_amount = st.number_input(
                    "실적 판매 금액(₩)",
                    min_value=0,
                    value=int(slot_data.get('actual_sales_amount', 0)) if is_edit else 0,
                    step=10000,
                    key="form_actual_amount"
                )
        else:
            actual_sales_qty = 0
            actual_sales_amount = 0

        st.markdown("### 기타")
        notes = st.text_area(
            "비고",
            value=slot_data.get('notes', '') if is_edit else '',
            placeholder="특이사항이 있으면 입력하세요",
            height=80,
            key="form_notes"
        )

        # 폼 전송
        submitted = st.form_submit_button(
            "수정 저장" if is_edit else "편성 등록",
            type="primary",
            use_container_width=True
        )

        if submitted:
            # 시간 포맷 변환
            start_time_str = start_time.strftime('%H:%M')
            end_time_str = end_time.strftime('%H:%M')
            broadcast_date_str = broadcast_date.isoformat()

            form_data = {
                'channel_id': selected_channel,
                'product_id': selected_product_id,
                'broadcast_date': broadcast_date_str,
                'start_time': start_time_str,
                'end_time': end_time_str,
                'slot_type': slot_type,
                'host_name': host_name,
                'target_sales_qty': target_sales_qty,
                'target_sales_amount': target_sales_amount,
                'actual_sales_qty': actual_sales_qty,
                'actual_sales_amount': actual_sales_amount,
                'status': status,
                'pd_name': pd_name,
                'notes': notes,
                'slot_id': slot_data['slot_id'] if is_edit else None
            }

            # 검증
            errors = validate_broadcast_form(form_data)

            if errors:
                for error in errors:
                    st.error(error)
            else:
                try:
                    if is_edit:
                        update_broadcast_slot(
                            slot_data['slot_id'],
                            channel_id=selected_channel,
                            product_id=selected_product_id,
                            broadcast_date=broadcast_date_str,
                            start_time=start_time_str,
                            end_time=end_time_str,
                            slot_type=slot_type,
                            host_name=host_name,
                            target_sales_qty=target_sales_qty,
                            target_sales_amount=target_sales_amount,
                            actual_sales_qty=actual_sales_qty,
                            actual_sales_amount=actual_sales_amount,
                            status=status,
                            pd_name=pd_name,
                            notes=notes
                        )
                        st.success("✅ 편성이 수정되었습니다.")
                    else:
                        insert_broadcast_slot(
                            channel_id=selected_channel,
                            product_id=selected_product_id,
                            broadcast_date=broadcast_date_str,
                            start_time=start_time_str,
                            end_time=end_time_str,
                            slot_type=slot_type,
                            host_name=host_name,
                            target_sales_qty=target_sales_qty,
                            target_sales_amount=target_sales_amount,
                            status=status,
                            pd_name=pd_name,
                            notes=notes,
                            created_by=st.session_state.get('current_user', 'unknown')
                        )
                        st.success("✅ 편성이 등록되었습니다.")

                    st.session_state.broadcast_saved = True

                    if on_save_callback:
                        on_save_callback()
                except Exception as e:
                    st.error(f"저장 중 오류가 발생했습니다: {str(e)}")
