from uuid import UUID
from utils import env_loader_util
from utils.mongo_connection import MongoConnection
from utils import collections


def get_mongo_connection() -> MongoConnection:
    return MongoConnection(
        env_loader_util.MONGO_USERNAME,
        env_loader_util.MONGO_PASSWORD,
        env_loader_util.MONGO_DOMAIN,
        env_loader_util.MONGO_PORT,
        env_loader_util.MONGO_AUTHSOURCE
    )

def get_all_tracks(__connection: MongoConnection) -> dict[UUID, dict]:
    mask = {"_id":1,"length":1,"artists":1,"album":1,"albumArtist":1,"genres":1}
    cursor = __connection.get_collection(collections.TRACK).find({}, mask).batch_size(10000)
    _tracks: dict[UUID, dict] = {item["_id"]: item for item in cursor}
    return _tracks

def get_all_play_sessions(__connection: MongoConnection) -> list[dict]:
    mask = {"_id":1,"trackId":1,"userId":1,"startMs":1,"endMs":1,"startAction":1,"stopAction":1}
    play_sessions = list(__connection.get_collection(collections.PLAY_SESSION).find({}, mask).batch_size(200000))
    return play_sessions