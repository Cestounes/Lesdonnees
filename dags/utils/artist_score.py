from uuid import UUID


class ArtistScore:
    user_id: UUID
    artist: str
    score: int

    COLLECTION = "artistScores"

    def __init__(
            self, user_id: UUID, artist: str, score: int = 0
    ) -> None:
        self.user_id = user_id
        self.artist = artist
        self.score = score

    def to_mongo(self) -> dict:
        return {
            "userId": self.user_id,
            "artist": self.artist,
            "score": self.score
        }