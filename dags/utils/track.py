from typing import Self
from uuid import UUID
from datetime import datetime, timezone
from pathlib import Path
from utils.mongo_connection import MongoConnection
from utils.play_session import PlaySession, PLAYSESSION_COLLECTION
from pymongo.typings import _DocumentType

TRACKS_COLLECTION = "tracks"

class Track:
    _id: UUID
    path: Path
    title: str
    length: int
    artists: list[str]
    album_name: str
    album_artist: str
    composer: str
    date: int | None
    genres: set[str]
    track_number: int
    disc_number: int
    comment: str
    updated_at: datetime
    deleted: bool

    def __init__(
            self, _id: UUID, path: Path, title: str, length: int, artists: list[str], album_name: str,
            album_artist: str, composer: str, date: int | None, genres: set[str], track_number: int = 0,
            disc_number: int = 1, comment: str = "", updated_at: datetime = datetime.now(timezone.utc), deleted: bool = False
    ):
        self._id = _id
        self.path = path
        self.title = title
        self.length = length
        self.artists = artists
        self.album_name = album_name
        self.album_artist = album_artist
        self.composer = composer
        self.date = date
        self.genres = genres
        self.track_number = track_number
        self.disc_number = disc_number
        self.comment = comment
        self.updated_at = updated_at
        self.deleted = deleted

    @classmethod
    def from_mongo(cls, __mongo_connection: MongoConnection, __id: UUID) -> Self:
        mongodoc = __mongo_connection.get_collection(TRACKS_COLLECTION).find_one({"_id": __id})
        return cls.from_mongo_document(mongodoc)

    @classmethod
    def from_mongo_document(cls, __mongodoc: _DocumentType) -> Self:
        _date: datetime | None = __mongodoc["date"]
        _year: int | None = None
        if _date is not None:
            _year = _date.year
        return cls(
            _id = __mongodoc["_id"],
            path = Path(__mongodoc["path"]),
            title = __mongodoc["title"],
            length = __mongodoc["length"],
            artists = __mongodoc["artists"],
            album_name = __mongodoc["album"],
            album_artist = __mongodoc["albumArtist"],
            composer = __mongodoc["composer"],
            date = _year,
            genres = set(__mongodoc["genres"]),
            track_number = __mongodoc["trackNumber"],
            disc_number = __mongodoc["discNumber"],
            comment = __mongodoc["comment"],
            updated_at = __mongodoc["updatedAt"],
            deleted = __mongodoc["deleted"]
        )

    @classmethod
    def from_file(cls, __path: Path) -> Self:
        pass # TODO: put the importation logic here

    @property
    def album(self) -> tuple[str, str]:
        return self.album_name, self.album_artist

    @album.setter
    def album(self, __album: tuple[str, str]) -> None:
        self.album_name, self.album_artist = __album

    def apply(self, exclusive: bool = False):
        pass # TODO: apply the changes to the mp3 file

    def fetch_all_play_sessions(self, __mongo_connection: MongoConnection) -> list[PlaySession]:
        with __mongo_connection.get_collection(TRACKS_COLLECTION).find({"trackId", self._id}) as cursor:
            _return = [PlaySession.from_mongo_document(doc) for doc in cursor]
        return _return
