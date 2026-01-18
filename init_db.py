import os
from sqlalchemy import inspect
from sqlalchemy.engine.url import make_url

from ext import app, db
from models import Artwork, User


def resolve_sqlite_path(uri: str) -> str | None:
    """
    Convert SQLAlchemy SQLite URI to an absolute file path.
    Examples:
      sqlite:///database.db  -> <project>/database.db
      sqlite:////abs/path.db -> /abs/path.db
    """
    try:
        url = make_url(uri)
    except Exception:
        return None

    if not str(url.drivername).startswith("sqlite"):
        return None

    db_file = url.database
    if not db_file or db_file == ":memory:":
        return None


    if not os.path.isabs(db_file):
        db_file = os.path.abspath(db_file)

    return db_file


def main():
    uri = app.config.get("SQLALCHEMY_DATABASE_URI", "")
    db_path = resolve_sqlite_path(uri)

    if db_path:
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

    with app.app_context():
        # Create tables
        db.create_all()


        inspector = inspect(db.engine)
        tables = inspector.get_table_names()

        print("✅ Database initialized successfully.")
        print(f"✅ SQLALCHEMY_DATABASE_URI = {uri}")
        if db_path:
            print(f"✅ SQLite file path        = {db_path}")
        else:
            print("⚠️ Could not resolve a SQLite file path (maybe using in-memory DB?)")

        print("✅ Tables found:")
        for t in tables:
            print(f"   - {t}")


if __name__ == "__main__":
    main()
