from datetime import datetime
from uuid import UUID
from pymongo import UpdateOne
from utils import collections
from airflow.sdk import dag, task
from common import get_mongo_connection, get_all_tracks, get_all_play_sessions
from utils.lookup_table import lookup_score
from utils.mongo_connection import MongoConnection

# TODO: schedule the dag
@dag(
    dag_id="Scores",
    schedule="*/10 * * * *",  # Runs daily at 3:00 AM UTC
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["score", "mongo", "lesdonnees"],
)
def compute_score_dag():
    def compute_score(__tracks: dict[UUID, dict], __play_sessions: list[dict]) -> list[dict]:
        _scores: list[dict] = []
        for play_session in __play_sessions:
            try:
                track = __tracks[play_session["trackId"]]
            except KeyError:
                # print("Track not found")
                continue
            try:
                score = {
                    "_id": play_session["_id"],
                    "userId": play_session["userId"],
                    "trackId": play_session["trackId"],
                    "artists": track["artists"],
                    "album": track["album"],
                    "genres": track["genres"],
                    "score": lookup_score(play_session, track["length"])
                }
            except Exception as e:
                continue
            _scores.append(score)
        return _scores

    def save_scores(__connection: MongoConnection, __scores: list[dict]) -> bool:
        operations = [UpdateOne({"_id": score["_id"]}, {"$set": score}, upsert=True) for score in __scores]
        bulk_write_result = __connection.get_collection(collections.SCORE).bulk_write(operations)
        return bulk_write_result.acknowledged

    def get_scores(__connection: MongoConnection) -> list[dict]:
        return list(__connection.get_collection(collections.SCORE).find({}))

    def compute_track_score(__scores: list[dict]) -> list[dict]:
        _track_scores: dict[tuple[UUID, UUID], dict] = {}
        for score in __scores:
            track_score = _track_scores.get((score["userId"], score["trackId"]))
            if track_score is None:
                track_score = {
                    "userId": score["userId"],
                    "trackId": score["trackId"],
                    "score": 0
                }
            track_score["score"] += score["score"]
            _track_scores[(score["userId"], score["trackId"])] = track_score
        return list(_track_scores.values())

    def compute_artist_score(__scores: list[dict]) -> list[dict]:
        _artist_scores: dict[tuple[str, str], dict] = {}
        for score in __scores:
            for artist in score["artists"]:
                artist_score = _artist_scores.get((score["userId"], artist))
                if artist_score is None:
                    artist_score = {
                        "userId": score["userId"],
                        "artist": artist,
                        "score": 0
                    }
                artist_score["score"] += score["score"]
                _artist_scores[(score["userId"], artist)] = artist_score
        return list(_artist_scores.values())

    def compute_genre_score(__scores: list[dict]) -> list[dict]:
        _genre_scores: dict[tuple[str, str], dict] = {}
        for score in __scores:
            for genre in score["genres"]:
                genre_score = _genre_scores.get((score["userId"], genre))
                if genre_score is None:
                    genre_score = {
                        "userId": score["userId"],
                        "genre": genre,
                        "score": 0
                    }
                genre_score["score"] += score["score"]
                _genre_scores[(score["userId"], genre)] = genre_score
        return list(_genre_scores.values())

    def replace_track_score(__connection: MongoConnection, __track_scores: list[dict]):
        __connection.get_collection(collections.TRACK_SCORE).delete_many({})
        data = [ts for ts in __track_scores]
        __connection.get_collection(collections.TRACK_SCORE).insert_many(data)

    def replace_artist_score(__connection: MongoConnection, __artist_scores: list[dict]):
        __connection.get_collection(collections.ARTIST_SCORE).delete_many({})
        data = [ts for ts in __artist_scores]
        __connection.get_collection(collections.ARTIST_SCORE).insert_many(data)

    def replace_genre_score(__connection: MongoConnection, __genre_scores: list[dict]):
        __connection.get_collection(collections.GENRE_SCORE).delete_many({})
        data = [ts for ts in __genre_scores]
        __connection.get_collection(collections.GENRE_SCORE).insert_many(data)

    @task
    def compute_and_save_scores() -> bool:
        connection = get_mongo_connection()
        with connection:
            tracks = get_all_tracks(connection)
            play_sessions = get_all_play_sessions(connection)
            scores = compute_score(tracks, play_sessions)
            return save_scores(connection, scores)

    @task
    def compute_and_save_track_scores(saved: bool):
        if not saved:
            raise Exception("No new scores saved")
        connection = get_mongo_connection()
        with connection:
            scores = get_scores(connection)
            replace_track_score(connection, compute_track_score(scores))

    @task
    def compute_and_save_artist_scores(saved: bool):
        if not saved:
            raise Exception("No new scores saved")
        connection = get_mongo_connection()
        with connection:
            scores = get_scores(connection)
            replace_artist_score(connection, compute_artist_score(scores))

    @task
    def compute_and_save_genre_scores(saved: bool):
        if not saved:
            raise Exception("No new scores saved")
        connection = get_mongo_connection()
        with connection:
            scores = get_scores(connection)
            replace_genre_score(connection, compute_genre_score(scores))

    ackn = compute_and_save_scores()
    compute_and_save_track_scores(ackn)
    compute_and_save_artist_scores(ackn)
    compute_and_save_genre_scores(ackn)

dag_obj = compute_score_dag()

if __name__ == '__main__':
    dag_obj.test()
    # compute_score_dag()