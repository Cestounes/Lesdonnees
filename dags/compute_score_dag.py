from datetime import datetime
from uuid import UUID
from airflow.sdk import dag, task
from pymongo.results import BulkWriteResult
from common_tasks import get_mongo_connection, get_all_tracks, get_all_play_sessions
from utils.artist_score import ArtistScore
from utils.genre_score import GenreScore
from utils.mongo_connection import MongoConnection
from utils.play_session import PlaySession
from utils.score import Score
from utils.track import Track
from utils.track_score import TrackScore


# TODO: schedule the dag
@dag(
    dag_id="compute_score_dag",
    schedule="0 3 * * *",  # Runs daily at 3:00 AM UTC
    start_date=datetime(2026, 1, 1),
    catchup=False,
)
def compute_score_dag():
    @task
    def compute_score(__tracks: dict[UUID, Track], __play_sessions: dict[UUID, PlaySession]) -> list[Score]:
        _scores: list[Score] = []
        for play_session_id in __play_sessions:
            play_session = __play_sessions[play_session_id]
            try:
                track = __tracks[play_session.track_id]
            except KeyError:
                # print("Track not found")
                continue
            try:
                score = Score.compute(play_session, track)
            except Exception as e:
                continue
            _scores.append(score)
        return _scores

    @task
    def save_scores(__connection: MongoConnection, __scores: list[Score]) -> BulkWriteResult:
        with __connection as conn:
            operations = [score.update_one() for score in __scores]
            result = conn.get_collection(Score.COLLECTION).bulk_write(operations)
        return result

    @task
    def compute_track_score(__scores: list[Score]) -> list[TrackScore]:
        _track_scores: dict[tuple[UUID, UUID], TrackScore] = {}
        for score in __scores:
            track_score = _track_scores.get((score.user_id, score.track_id))
            if track_score is None:
                track_score = TrackScore(score.user_id, score.track_id)
            track_score.score += score.score
            _track_scores[(score.user_id, score.track_id)] = track_score
        return list(_track_scores.values())

    @task
    def compute_artist_score(__scores: list[Score]) -> list[ArtistScore]:
        _artist_scores: dict[tuple[UUID, str], ArtistScore] = {}
        for score in __scores:
            for artist in score.artists:
                artist_score = _artist_scores.get((score.user_id, artist))
                if artist_score is None:
                    artist_score = ArtistScore(score.user_id, artist)
                artist_score.score += score.score
                _artist_scores[(score.user_id, artist)] = artist_score
        return list(_artist_scores.values())

    @task
    def compute_genre_score(__scores: list[Score]) -> list[GenreScore]:
        _genre_scores: dict[tuple[UUID, str], GenreScore] = {}
        for score in __scores:
            for genre in score.genres:
                genre_score = _genre_scores.get((score.user_id, genre))
                if genre_score is None:
                    genre_score = GenreScore(score.user_id, genre)
                genre_score.score += score.score
                _genre_scores[(score.user_id, genre)] = genre_score
        return list(_genre_scores.values())

    @task
    def replace_track_score(__connection: MongoConnection, __track_scores: list[TrackScore]):
        with __connection as conn:
            conn.get_collection(TrackScore.COLLECTION).delete_many({})
            data = [ts.to_mongo() for ts in __track_scores]
            conn.get_collection(TrackScore.COLLECTION).insert_many(data)

    @task
    def replace_artist_score(__connection: MongoConnection, __artist_scores: list[ArtistScore]):
        with __connection as conn:
            conn.get_collection(ArtistScore.COLLECTION).delete_many({})
            data = [ts.to_mongo() for ts in __artist_scores]
            conn.get_collection(ArtistScore.COLLECTION).insert_many(data)

    @task
    def replace_genre_score(__connection: MongoConnection, __genre_scores: list[GenreScore]):
        with __connection as conn:
            conn.get_collection(GenreScore.COLLECTION).delete_many({})
            data = [ts.to_mongo() for ts in __genre_scores]
            conn.get_collection(GenreScore.COLLECTION).insert_many(data)

    connection = get_mongo_connection()
    tracks = get_all_tracks(connection)
    play_sessions = get_all_play_sessions(connection)
    scores = compute_score(tracks, play_sessions)
    save_scores(connection, scores)
    replace_track_score(connection, compute_track_score(scores))
    replace_artist_score(connection, compute_artist_score(scores))
    replace_genre_score(connection, compute_genre_score(scores))

dag_obj = compute_score_dag()

if __name__ == '__main__':
    dag_obj.test()
    # compute_score_dag()