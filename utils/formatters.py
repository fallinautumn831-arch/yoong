def format_krw(amount):
    """금액을 ₩1,234,567 형식으로 포맷"""
    if amount is None:
        return "₩0"
    return f"₩{amount:,}"


def format_time(time_str):
    """시간 문자열이 유효한 형식인지 확인 (HH:MM)"""
    if not time_str or len(time_str) != 5:
        return False
    try:
        h, m = time_str.split(':')
        h, m = int(h), int(m)
        return 0 <= h < 24 and 0 <= m < 60
    except:
        return False


def format_time_range(start_time, end_time):
    """시간 범위를 "HH:MM ~ HH:MM" 형식으로"""
    return f"{start_time} ~ {end_time}"


def format_percentage(actual, target):
    """퍼센티지 계산 (target이 0이면 0 반환)"""
    if target == 0:
        return 0
    return round(actual / target * 100, 1)
