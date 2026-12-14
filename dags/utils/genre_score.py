from uuid import UUID


class GenreScore:
    user_id: UUID
    genre: str
    score: int

    COLLECTION = "genreScores"

    def __init__(
            self, user_id: UUID, genre: str, score: int = 0
    ) -> None:
        self.user_id = user_id
        self.genre = genre
        self.score = score

    def to_mongo(self) -> dict:
        return {
            "userId": self.user_id,
            "genre": self.genre,
            "score": self.score
        }