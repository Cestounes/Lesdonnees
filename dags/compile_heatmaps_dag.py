from math import ceil, floor
from uuid import UUID
from airflow.sdk import dag, task
from pymongo.results import BulkWriteResult

from utils import env_loader_util
from utils.heatmap import Heatmap, HEATMAP_COLLECTION
from utils.mongo_connection import MongoConnection
from utils.play_session import PLAYSESSION_COLLECTION, PlaySession
from utils.track import TRACKS_COLLECTION, Track


# TODO: schedule the dag
@dag()
def compile_heatmaps_dag():
    connection = MongoConnection(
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
            with conn.get_collection(TRACKS_COLLECTION).find() as ts:
                for t in ts:
                    track = Track.from_mongo_document(t)
                    _tracks[track._id] = track
        return _tracks

    @task
    def gather_all_play_sessions_by_track_id(__connection: MongoConnection) -> dict[UUID, tuple[PlaySession]]:
        _play_sessions: dict[UUID, tuple[PlaySession]] = {}
        _grouped_query = {
            "$group": {
                "_id": "$trackId",
                "items": { "$push": "$$ROOT" }
            }
        }
        with __connection as conn:
            with conn.get_collection(PLAYSESSION_COLLECTION).aggregate([_grouped_query]) as groups:
                for group in groups:
                    _play_sessions[group["_id"]] = tuple(PlaySession.from_mongo_document(doc) for doc in group["items"])
        return _play_sessions

    @task
    def calculate_heatmaps(__tracks: dict[UUID, Track], __play_sessions_by_tracks: dict[UUID, tuple[PlaySession]]) -> list[Heatmap]:
        _heatmaps: list[Heatmap] = []
        for track_id in __play_sessions_by_tracks:
            track = __tracks.get(track_id, None)
            if track is None:
                continue
            play_sessions = __play_sessions_by_tracks[track_id]
            heatmap_values = [0 for _ in range(Heatmap.NUMBER_OF_MEASUREMENTS + 1)]
            total_play_time = 0
            total_play_ratio = 0.0
            for play_session in play_sessions:
                start_ms = max(play_session.start_ms, 0)
                end_ms = min(play_session.end_ms, track.length)
                if start_ms > end_ms:
                    continue
                start_float_index = start_ms * Heatmap.NUMBER_OF_MEASUREMENTS / track.length
                end_float_index = end_ms * Heatmap.NUMBER_OF_MEASUREMENTS / track.length
                start_index = ceil(start_float_index)
                end_float_index = floor(end_float_index)
                for i in range(start_index, end_float_index + 1):
                    heatmap_values[i] += 1
                total_play_time += end_ms - start_ms
                total_play_ratio += (end_ms - start_ms) / track.length
            _heatmaps.append(Heatmap(track_id, track.length, heatmap_values, total_play_time, total_play_ratio))
        return _heatmaps

    @task
    def save_heatmaps(__connection: MongoConnection, __heatmaps: list[Heatmap]) -> BulkWriteResult:
        with __connection as conn:
            operations = [heatmap.update_one() for heatmap in __heatmaps]
            result = conn.get_collection(HEATMAP_COLLECTION).bulk_write(operations)
        return result


    tracks = get_all_tracks(connection)
    play_sessions_by_track = gather_all_play_sessions_by_track_id(connection)
    heatmaps = calculate_heatmaps(tracks, play_sessions_by_track)
    return save_heatmaps(connection, heatmaps)

dag_obj = compile_heatmaps_dag()

if __name__ == '__main__':
    dag_obj.test()