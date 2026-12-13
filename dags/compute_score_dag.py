from uuid import UUID
from airflow.sdk import dag, task
from pymongo.results import BulkWriteResult
from common_tasks import get_mongo_connection, get_all_tracks, get_all_play_sessions
from utils.mongo_connection import MongoConnection
from utils.play_session import PlaySession
from utils.score import Score
from utils.track import Track


# TODO: schedule the dag
@dag()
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


    connection = get_mongo_connection()
    tracks = get_all_tracks(connection)
    play_sessions = get_all_play_sessions(connection)
    scores = compute_score(tracks, play_sessions)
    return save_scores(connection, scores)

dag_obj = compute_score_dag()

if __name__ == '__main__':
    dag_obj.test()
    # compute_score_dag()