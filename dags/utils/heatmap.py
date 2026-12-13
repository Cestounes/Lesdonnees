from uuid import UUID
from pymongo import UpdateOne

HEATMAP_COLLECTION = "trackHeatmaps"

class Heatmap:
    _id: UUID # is the track_id
    track_length: int
    values: list[int]
    play_time: int # milliseconds played
    play_ratio: float # times the whole track got played

    NUMBER_OF_MEASUREMENTS = 64

    def __init__(self, _id: UUID, track_length: int, values: list[int], play_time: int, play_ratio: float):
        self._id = _id
        self.track_length = track_length
        self.values = values
        self.play_time = play_time
        self.play_ratio = float(play_ratio)

    def to_mongo(self) -> dict:
        return {
            "_id": self._id,
            "trackLength": self.track_length,
            "values": self.values,
            "playTime": self.play_time,
            "playRatio": self.play_ratio
        }

    def update_one(self) -> UpdateOne:
        return UpdateOne(
            {"_id": self._id},
            {"$set": self.to_mongo()},
            upsert=True
        )