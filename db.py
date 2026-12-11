import mysql.connector
from config import DB_SETTINGS


def get_db():
    return mysql.connector.connect(**DB_SETTINGS)


def fetch_all(sql, params=None):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params or ())
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def fetch_one(sql, params=None):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params or ())
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def execute(sql, params=None):
    # for insert, update and delete
    conn = get_db()
    cur = conn.cursor()
    cur.execute(sql, params or ())
    conn.commit()
    new_id = cur.lastrowid
    cur.close()
    conn.close()
    return new_id
