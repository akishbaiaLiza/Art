from sqlalchemy import text
from ext import app, db

def col_exists(conn, table, col):
    rows = conn.execute(text(f"PRAGMA table_info({table});")).fetchall()
    return any(r[1] == col for r in rows)  # r[1] is column name

with app.app_context():
    engine = db.engines["auth"]  # engine for the bind "auth"

    with engine.begin() as conn:
        # add missing columns safely (only if they don't exist)
        if not col_exists(conn, "users", "is_admin"):
            conn.execute(text("ALTER TABLE users ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT 0;"))

        if not col_exists(conn, "users", "can_add_artwork"):
            conn.execute(text("ALTER TABLE users ADD COLUMN can_add_artwork BOOLEAN NOT NULL DEFAULT 0;"))

        if not col_exists(conn, "users", "can_add_artist"):
            conn.execute(text("ALTER TABLE users ADD COLUMN can_add_artist BOOLEAN NOT NULL DEFAULT 0;"))

    print("✅ auth.db migrated (added missing permission columns if needed).")
