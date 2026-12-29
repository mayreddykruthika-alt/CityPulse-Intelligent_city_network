from datetime import datetime, timezone

from app.database.models import SystemLog


def write_log(db, level, category, message):
    db.add(SystemLog(at=datetime.now(timezone.utc).replace(tzinfo=None), level=level,
                     category=category, message=message))
    db.commit()
