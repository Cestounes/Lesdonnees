from typing import Self
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID
from typing import Self
from utils.mongo_connection import MongoConnection

PLAYSESSION_COLLECTION = "playSessionMetrics"

class PlaySession:
    _id: UUID
    track_id: UUID
    track_path: Path
    user_id: UUID
    start_ms: int
    end_ms: int
    start_action: str
    end_action: str
    timestamp: datetime

    def __init__(
            self, _id: UUID, track_id: UUID, track_path: Path, user_id: UUID, start_ms: int,
            end_ms: int, start_action: str, end_action: str, timestamp: datetime
    ):
        self._id = _id
        self.track_id = track_id
        self.track_path = track_path
        self.user_id = user_id
        self.start_ms = start_ms
        self.end_ms = end_ms
        self.start_action = start_action
        self.end_action = end_action
        self.timestamp = timestamp

    