import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

try:
    from db.models import Base
    from db.migrate import run_migrations
except ImportError:
    from app.db.models import Base
    from app.db.migrate import run_migrations

# Check for custom DATABASE_URL or serverless environment (Vercel has read-only root, writable /tmp)
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    if os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"):
        DATABASE_URL = "sqlite:////tmp/arthiq.db"
    else:
        DATABASE_URL = "sqlite:///arthiq.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def init_db(target_engine=None):
    eng = target_engine or engine
    Base.metadata.create_all(eng)
    run_migrations(eng)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
