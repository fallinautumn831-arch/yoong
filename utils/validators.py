import streamlit as st
from db.database import get_connection


def check_time_overlap(channel_id, broadcast_date, start_time, end_time, exclude_slot_id=None):
    """
    같은 채널+날짜에서 방송 시간 중복 체크.
    겹치면 True 반환.
    """
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT COUNT(*) FROM broadcast_slots
    WHERE channel_id = ?
        AND broadcast_date = ?
        AND start_time < ?
        AND end_time > ?
    """
    params = [channel_id, broadcast_date, end_time, start_time]

    if exclude_slot_id:
        query += " AND slot_id != ?"
        params.append(exclude_slot_id)

    cursor.execute(query, params)
    count = cursor.fetchone()[0]
    conn.close()

    return count > 0


def validate_broadcast_form(data):
    """
    방송 폼 전체 검증.
    errors 리스트 반환 (비어있으면 통과).
    """
    errors = []

    if not data.get('broadcast_date'):
        errors.append("방송일자를 입력해주세요.")

    if not data.get('channel_id'):
        errors.append("채널을 선택해주세요.")

    if not data.get('start_time'):
        errors.append("시작 시간을 입력해주세요.")

    if not data.get('end_time'):
        errors.append("종료 시간을 입력해주세요.")

    if not data.get('host_name'):
        errors.append("쇼호스트를 입력해주세요.")

    if not data.get('product_id'):
        errors.append("상품을 선택해주세요.")

    # 시간 비교 (start < end)
    if data.get('start_time') and data.get('end_time'):
        if data['start_time'] >= data['end_time']:
            errors.append("시작 시간이 종료 시간보다 빨라야 합니다.")

    # 시간 중복 체크
    if data.get('channel_id') and data.get('broadcast_date') and \
       data.get('start_time') and data.get('end_time'):
        if check_time_overlap(
            data['channel_id'],
            str(data['broadcast_date']),
            data['start_time'],
            data['end_time'],
            exclude_slot_id=data.get('slot_id')
        ):
            errors.append("같은 채널에서 해당 시간대에 이미 편성된 방송이 있습니다.")

    return errors
