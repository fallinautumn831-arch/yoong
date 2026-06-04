import sqlite3
import pandas as pd
import os
from pathlib import Path
from datetime import datetime


DB_PATH = Path(__file__).parent.parent / "data" / "schedule.db"


def get_connection():
    """SQLite 연결 반환 (WAL 모드 활성화)"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=5000")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """DB 초기화 - 스키마 + 샘플 데이터"""
    db_path = DB_PATH

    # 스키마 생성
    schema_file = Path(__file__).parent / "schema.sql"
    with open(schema_file, 'r', encoding='utf-8') as f:
        schema_sql = f.read()

    conn = get_connection()
    conn.executescript(schema_sql)
    conn.commit()

    # 샘플 데이터 CSV 로드
    data_dir = Path(__file__).parent.parent / "data"

    # Channels
    channels_df = pd.read_csv(data_dir / "sample_channels.csv")
    channels_df.to_sql('channels', conn, if_exists='replace', index=False)

    # Categories
    categories_df = pd.read_csv(data_dir / "sample_categories.csv")
    categories_df.to_sql('categories', conn, if_exists='replace', index=False)

    # Products (supplier_id 기본값)
    products_df = pd.read_csv(data_dir / "sample_products.csv")
    products_df.to_sql('products', conn, if_exists='replace', index=False)

    # Users (기본 사용자 생성)
    users_data = [
        (1, 'pd_kim', '김PD', '편성팀', 1),
        (2, 'pd_lee', '이PD', '편성팀', 1),
        (3, 'admin', '관리자', '관리자', 1),
    ]
    cursor = conn.cursor()
    cursor.executemany(
        "INSERT INTO users (user_id, username, display_name, role, is_active) VALUES (?, ?, ?, ?, ?)",
        users_data
    )

    conn.commit()
    conn.close()


# ============= 조회 함수 =============

def get_channels():
    """활성화된 채널 모두 조회"""
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM channels WHERE is_active = 1 ORDER BY channel_id", conn)
    conn.close()
    return df


def get_categories():
    """모든 카테고리 조회"""
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM categories ORDER BY category_id", conn)
    conn.close()
    return df


def get_products():
    """활성화된 상품 모두 조회"""
    conn = get_connection()
    df = pd.read_sql(
        """SELECT p.*, c.category_name FROM products p
           LEFT JOIN categories c ON p.category_id = c.category_id
           WHERE p.is_active = 1
           ORDER BY p.product_id""",
        conn
    )
    conn.close()
    return df


def get_users():
    """활성화된 사용자 모두 조회"""
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM users WHERE is_active = 1 ORDER BY user_id", conn)
    conn.close()
    return df


def search_products(keyword):
    """상품 검색 (상품명, 상품코드, 카테고리)"""
    conn = get_connection()
    query = """
    SELECT p.*, c.category_name FROM products p
    LEFT JOIN categories c ON p.category_id = c.category_id
    WHERE p.is_active = 1
        AND (p.product_name LIKE ? OR p.product_code LIKE ? OR c.category_name LIKE ?)
    ORDER BY p.product_name
    """
    params = [f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"]
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df


def get_broadcast_slots_by_date(broadcast_date):
    """특정 날짜의 모든 편성 조회"""
    conn = get_connection()
    query = """
    SELECT bs.*, ch.channel_name, p.product_name
    FROM broadcast_slots bs
    LEFT JOIN channels ch ON bs.channel_id = ch.channel_id
    LEFT JOIN products p ON bs.product_id = p.product_id
    WHERE bs.broadcast_date = ?
    ORDER BY bs.start_time, bs.channel_id
    """
    df = pd.read_sql(query, conn, params=[broadcast_date])
    conn.close()
    return df


def get_broadcast_slot(slot_id):
    """특정 편성 상세 조회"""
    conn = get_connection()
    query = """
    SELECT bs.*, ch.channel_name, p.product_name, p.product_code
    FROM broadcast_slots bs
    LEFT JOIN channels ch ON bs.channel_id = ch.channel_id
    LEFT JOIN products p ON bs.product_id = p.product_id
    WHERE bs.slot_id = ?
    """
    df = pd.read_sql(query, conn, params=[slot_id])
    conn.close()
    return df[0] if len(df) > 0 else None


# ============= 생성/수정/삭제 함수 =============

def insert_broadcast_slot(
    channel_id, product_id, broadcast_date, start_time, end_time,
    slot_type, host_name, target_sales_qty, target_sales_amount,
    status, pd_name, notes, created_by
):
    """새 편성 생성"""
    conn = get_connection()
    cursor = conn.cursor()

    now = datetime.now().isoformat()
    cursor.execute("""
        INSERT INTO broadcast_slots (
            channel_id, product_id, broadcast_date, start_time, end_time,
            slot_type, host_name, target_sales_qty, target_sales_amount,
            status, pd_name, notes, created_by, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        channel_id, product_id, broadcast_date, start_time, end_time,
        slot_type, host_name, target_sales_qty, target_sales_amount,
        status, pd_name, notes, created_by, now, now
    ))

    conn.commit()
    slot_id = cursor.lastrowid
    conn.close()

    return slot_id


def update_broadcast_slot(slot_id, **kwargs):
    """편성 수정"""
    conn = get_connection()
    cursor = conn.cursor()

    now = datetime.now().isoformat()
    kwargs['updated_at'] = now

    # 동적 UPDATE 쿼리 생성
    set_clause = ", ".join([f"{k} = ?" for k in kwargs.keys()])
    values = list(kwargs.values()) + [slot_id]

    query = f"UPDATE broadcast_slots SET {set_clause} WHERE slot_id = ?"
    cursor.execute(query, values)

    conn.commit()
    conn.close()


def delete_broadcast_slot(slot_id):
    """편성 삭제"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM broadcast_slots WHERE slot_id = ?", (slot_id,))
    conn.commit()
    conn.close()


def update_broadcast_actuals(slot_id, actual_sales_qty, actual_sales_amount):
    """편성 실적 입력"""
    update_broadcast_slot(
        slot_id,
        actual_sales_qty=actual_sales_qty,
        actual_sales_amount=actual_sales_amount,
        status='완료'
    )


# DB 초기화 (최초 실행시)
if not DB_PATH.exists():
    os.makedirs(DB_PATH.parent, exist_ok=True)
    init_db()
