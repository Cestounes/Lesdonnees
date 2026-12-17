from datetime import datetime
from math import ceil, floor
from uuid import UUID
from airflow.sdk import dag, task
from pymongo import UpdateOne
from common import get_mongo_connection, get_all_tracks
from utils import collections, env_loader_util
from utils.mongo_connection import MongoConnection


# TODO: schedule the dag
@dag(
    dag_id="Heatmaps",
    start_date=datetime(2026, 1, 1),
    schedule="*/10 * * * *",
    catchup=False,
    tags=["heatmap", "mongo", "lesdonnees"],
)
def compile_heatmaps_dag():
    def gather_all_play_sessions_by_track_id(__connection: MongoConnection) -> dict[UUID, list[dict]]:
        _play_sessions: dict[UUID, list[dict]] = {}
        _grouped_query = {
            "$group": {
                "_id": "$trackId",
                "items": { "$push": "$$ROOT" }
            }
        }
        groups = list(__connection.get_collection(collections.PLAY_SESSION).aggregate([_grouped_query]))
        for group in groups:
            _play_sessions[group["_id"]] = group["items"]
        return _play_sessions

    def calculate_heatmaps(__tracks: dict[UUID, dict], __play_sessions_by_tracks: dict[UUID, list[dict]]) -> list[dict]:
        number_of_measurements = env_loader_util.HEATMAP_NUMBER_OF_MEASUREMENTS
        _heatmaps: list[dict] = []
        for track_id in __play_sessions_by_tracks:
            track = __tracks.get(track_id, None)
            if track is None:
                continue
            play_sessions = __play_sessions_by_tracks[track_id]
            heatmap_values = [0 for _ in range(number_of_measurements + 1)]
            total_play_time = 0
            total_play_ratio = 0.0
            for play_session in play_sessions:
                start_ms: int = max(play_session["startMs"], 0)
                end_ms: int = min(play_session["endMs"], track["length"])
                if start_ms > end_ms:
                    continue
                start_float_index = start_ms * number_of_measurements / track["length"]
                end_float_index = end_ms * number_of_measurements / track["length"]
                start_index = ceil(start_float_index)
                end_float_index = floor(end_float_index)
                for i in range(start_index, end_float_index + 1):
                    heatmap_values[i] += 1
                total_play_time += end_ms - start_ms
                total_play_ratio += (end_ms - start_ms) / track["length"]
            _heatmaps.append({
                "_id": track_id,
                "trackLength": track["length"],
                "values": heatmap_values,
                "playTime": total_play_time,
                "playRatio": total_play_ratio
            })
        return _heatmaps

    def save_heatmaps(__connection: MongoConnection, __heatmaps: list[dict]):
        operations = [UpdateOne({"_id": heatmap["_id"]}, {"$set": heatmap}, upsert=True) for heatmap in __heatmaps]
        __connection.get_collection(collections.HEATMAP).bulk_write(operations)

    @task
    def compile_and_save_heatmaps():
        connection = get_mongo_connection()
        with connection:
            tracks = get_all_tracks(connection)
            play_sessions_by_track = gather_all_play_sessions_by_track_id(connection)
            heatmaps = calculate_heatmaps(tracks, play_sessions_by_track)
            save_heatmaps(connection, heatmaps)

    compile_and_save_heatmaps()


dag_obj = compile_heatmaps_dag()

if __name__ == '__main__':
    dag_obj.test()
    # compile_heatmaps_dag()