from typing import Self
from uuid import UUID
from pymongo import UpdateOne
from utils.lookup_table import lookup_score
from utils.play_session import PlaySession
from utils.track import Track


class Score:
    _id: UUID # same as play_session
    user_id: UUID
    track_id: UUID
    artists: list[str]
    album: tuple[str, str]
    genres: set[str]
    score: int

    COLLECTION = "scores"

    def __init__(
            self, _id: UUID, user_id: UUID, track_id: UUID, artists: list[str],
            album: tuple[str, str], genres: set[str], score: int
    ) -> None:
        self._id = _id
        self.user_id = user_id
        self.track_id = track_id
        self.artists = artists
        self.album = album
        self.genres = genres
        self.score = score

    @classmethod
    def compute(cls, play_session: PlaySession, track: Track) -> Self:
        if play_session.track_id != track._id:
            raise ValueError("play_session does not match track")
        return cls(
            play_session._id,
            play_session.user_id,
            play_session.track_id,
            track.artists,
            track.album,
            track.genres,
            lookup_score(play_session, track.length)
        )

    def to_mongo(self) -> dict:
        return {
            "_id": self._id,
            "userId": self.user_id,
            "trackId": self.track_id,
            "artists": self.artists,
            "album": self.album,
            "genres": tuple(self.genres),
            "score": self.score
        }

    def update_one(self) -> UpdateOne:
        return UpdateOne(
            {"_id": self._id},
            {"$set": self.to_mongo()},
            upsert=True
        )