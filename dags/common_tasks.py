from uuid import UUID
from airflow.sdk import task
from utils import env_loader_util
from utils.mongo_connection import MongoConnection
from utils.play_session import PlaySession
from utils.track import Track


@task
def get_mongo_connection() -> MongoConnection:
    return MongoConnection(
        env_loader_util.MONGO_USERNAME,
        env_loader_util.MONGO_PASSWORD,
        env_loader_util.MONGO_DOMAIN,
        env_loader_util.MONGO_PORT,
        env_loader_util.MONGO_AUTHSOURCE
    )

@task
def get_all_tracks(__connection: MongoConnection) -> dict[UUID, Track]:
    _tracks: dict[UUID, Track] = {}
    with __connection as conn:
        with conn.get_collection(Track.COLLECTION).find() as ts:
            for t in ts:
                track = Track.from_mongo_document(t)
                _tracks[track._id] = track
    return _tracks

@task
def get_all_play_sessions(__connection: MongoConnection) -> dict[UUID, PlaySession]:
    _play_sessions: dict[UUID, PlaySession] = {}
    with __connection as conn:
        with conn.get_collection(PlaySession.COLLECTION).find() as pss:
            for ps in pss:
                play_session = PlaySession.from_mongo_document(ps)
                _play_sessions[play_session._id] = play_session
    return _play_sessions