"""
Centralized raw-SQL database helper using Django's MySQL connection (PyMySQL -> XAMPP MySQL).
Supports parameterized queries, dict rows, transactions, and row-level locks (SELECT ... FOR UPDATE).
"""
import datetime
import decimal
from django.db import connection, transaction


def _serialize_val(val):
    if isinstance(val, (datetime.datetime, datetime.date)):
        return val.isoformat()
    if isinstance(val, decimal.Decimal):
        return float(val)
    if isinstance(val, bytes):
        try:
            return val.decode("utf-8")
        except Exception:
            return str(val)
    return val


def _row_to_dict(cursor, row):
    if row is None:
        return None
    cols = [col[0] for col in cursor.description]
    return {cols[i]: _serialize_val(row[i]) for i in range(len(cols))}


def query_all(sql, params=None):
    with connection.cursor() as cursor:
        cursor.execute(sql, params or [])
        rows = cursor.fetchall()
        cols = [col[0] for col in cursor.description] if cursor.description else []
        return [
            {cols[i]: _serialize_val(row[i]) for i in range(len(cols))}
            for row in rows
        ]


def query_one(sql, params=None):
    with connection.cursor() as cursor:
        cursor.execute(sql, params or [])
        row = cursor.fetchone()
        return _row_to_dict(cursor, row)


def query_scalar(sql, params=None, default=0):
    with connection.cursor() as cursor:
        cursor.execute(sql, params or [])
        row = cursor.fetchone()
        if not row or row[0] is None:
            return default
        return _serialize_val(row[0])


def execute(sql, params=None):
    """Execute INSERT/UPDATE/DELETE and return (lastrowid, rowcount)."""
    with connection.cursor() as cursor:
        cursor.execute(sql, params or [])
        return cursor.lastrowid, cursor.rowcount


def table_exists(table_name):
    row = query_one(
        """
        SELECT COUNT(*) AS cnt
        FROM information_schema.tables
        WHERE table_schema = DATABASE() AND table_name = %s
        """,
        [table_name],
    )
    return bool(row and row.get("cnt", 0) > 0)


def check_connection():
    try:
        query_one("SELECT 1 AS ok")
        return True, None
    except Exception as exc:
        return False, str(exc)


def atomic():
    return transaction.atomic()
