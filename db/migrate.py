import logging
from datetime import datetime
from sqlalchemy import text
from db.models import Base

logger = logging.getLogger("arthiq.migrate")


def ensure_migration_table(conn):
    conn.execute(text("""
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version VARCHAR(50) PRIMARY KEY,
            description VARCHAR(200) NOT NULL,
            applied_at DATETIME NOT NULL
        );
    """))


def is_migration_applied(conn, version: str) -> bool:
    res = conn.execute(
        text("SELECT version FROM schema_migrations WHERE version=:v;"),
        {"v": version}
    ).fetchone()
    return res is not None


def record_migration(conn, version: str, description: str):
    conn.execute(
        text("INSERT OR REPLACE INTO schema_migrations (version, description, applied_at) VALUES (:v, :d, :at);"),
        {"v": version, "d": description, "at": datetime.now()}
    )


def run_migrations(target_engine=None):
    from db.session import engine
    eng = target_engine or engine
    Base.metadata.create_all(eng)

    with eng.begin() as conn:
        ensure_migration_table(conn)
        if not is_migration_applied(conn, "v2_universal_assistant"):
            record_migration(conn, "v2_universal_assistant", "Universal Voice Assistant models initialized")
            logger.info("Universal Assistant schema migration applied.")
