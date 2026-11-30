from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.session import get_db
from db.models import ActivityLog

router = APIRouter(prefix="/api/activity", tags=["Activity"])


@router.get("")
def get_activity_logs(user_id: int = 1, limit: int = 25, db: Session = Depends(get_db)):
    logs = db.query(ActivityLog).filter_by(user_id=user_id).order_by(ActivityLog.timestamp.desc()).limit(limit).all()
    return [{
        "id": l.id,
        "action_type": l.action_type,
        "description": l.description,
        "metadata": l.metadata_json,
        "timestamp": l.timestamp.isoformat()
    } for l in logs]
