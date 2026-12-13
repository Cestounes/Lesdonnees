from datetime import datetime
from pathlib import Path
from typing import Self
from uuid import UUID
from pymongo.typings import _DocumentType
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

    @classmethod
    def from_mongo(cls, __mongo_connection: MongoConnection, __id: UUID) -> Self:
        mongodoc = __mongo_connection.get_collection(PLAYSESSION_COLLECTION).find_one({"_id": __id})
        return cls.from_mongo_document(mongodoc)

    @classmethod
    def from_mongo_document(cls, __mongodoc: _DocumentType) -> Self:
        return cls(
            _id=__mongodoc["_id"],
            track_id=__mongodoc["trackId"],
            track_path=Path(__mongodoc["trackPath"]),
            user_id=__mongodoc["userId"],
            start_ms=__mongodoc["startMs"],
            end_ms=__mongodoc["endMs"],
            start_action=__mongodoc["startAction"],
            end_action=__mongodoc["stopAction"],
            timestamp=__mongodoc["timestamp"]
        )