from uuid import UUID


class TrackScore:
    user_id: UUID
    track_id: UUID
    score: int

    COLLECTION = "trackScores"

    def __init__(
            self, user_id: UUID, track_id: UUID, score: int = 0
    ) -> None:
        self.user_id = user_id
        self.track_id = track_id
        self.score = score

    def to_mongo(self) -> dict:
        return {
            "userId": self.user_id,
            "trackId": self.track_id,
            "score": self.score
        }