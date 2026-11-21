from database import init_db, get_connection, DB_PATH

init_db()

with get_connection() as conn:
    tables = conn.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """).fetchall()

print("Database Path:", DB_PATH)
print("Tables:", tables)