from pathlib import Path
from datetime import datetime, timezone, date
import taglib
import uuid
from pymongo import MongoClient
from utils.taglib_labels import *
from urllib.parse import quote_plus
import os
from airflow.sdk import dag, task, get_current_context, Param

@dag(
    dag_id="upsert_all_tracks",
    schedule=None,
    catchup=False,
    tags=["mongo", "tracks"],
    params= {
        "destructive": Param(default=False, type="boolean")
    },
    render_template_as_native_obj=True
)
def upsert_all_tracks():

    @task
    def refresh_from_volume():
        ctx = get_current_context()
        destructive: bool = ctx["params"]["destructive"]

        MONGO_USERNAME = os.getenv("MONGO_USERNAME")
        MONGO_PASSWORD = os.getenv("MONGO_PASSWORD")
        MONGO_DOMAIN = os.getenv("MONGO_DOMAIN")
        MONGO_PORT = os.getenv("MONGO_PORT", "27017")
        MUSIC_LIBRARY_PATH = os.getenv("MUSIC_LIBRARY_PATH")
        DB_NAME = os.getenv("DB_NAME", "lestounes")

        username = quote_plus(MONGO_USERNAME)
        password = quote_plus(MONGO_PASSWORD)
        client = MongoClient(f"mongodb://{username}:{password}@{MONGO_DOMAIN}:{MONGO_PORT}/?authSource=admin", uuidRepresentation="standard")
        db = client[DB_NAME]
        track_collection = db["tracks"]


        old_tracks = list(track_collection.find({}, {"_id": 1, "path": 1, "updatedAt": 1}))
        old_refs = {}
        leftovers = []

        for o in old_tracks:
            old_refs[o["path"]] = o
            leftovers.append(o["path"])

        def report(__f: Path, rel_path: str) -> dict | bool | None:
            if not __f.is_file(): return None
            if not __f.suffix.lower() == ".mp3": return None # lets be racist and ignore .flac, .m4a, .wav and .opus for now
            if not __f.exists(): return None
            existing_entry = old_refs.get(rel_path, None)
            keep = existing_entry != None
            if keep:
                last_modif = datetime.fromtimestamp(__f.stat().st_mtime, timezone.utc)
                last_updated = datetime.fromisoformat(existing_entry.get("updatedAt"))
                keep = last_updated > last_modif
            if keep:
                return True
            with taglib.File(str(__f), save_on_exit=False) as track:
                tags: dict = track.tags
                length = tags.get(LENGTH)
                if length != None:
                    length = int(length[0])
                else:
                    length = int(track.length * 1000)
                _date = tags.get(DATE, [None])[0]
                return {
                    "_id": uuid.UUID(existing_entry["id"]) if existing_entry else uuid.uuid4(),
                    "path": rel_path,
                    "title": tags.get(TITLE)[0],
                    "length": length,
                    "artists": tags[ARTIST],
                    "album": tags[ALBUM][0],
                    "albumArtist": tags[ALBUMARTIST][0],
                    "composer": tags[COMPOSER][0],
                    "date": None if _date == None else datetime.combine(date(int(_date), 1, 1), datetime.min.time(), tzinfo=timezone.utc),
                    "genres": tags.get(GENRE, []),
                    "trackNumber": int(tags.get(TRACKNUMBER, ["0"])[0]),
                    "discNumber": int(tags.get(DISCNUMBER, ["0"])[0]),
                    "comment": "; ".join(tags.get(COMMENT, [""])).replace("\n", "; "),
                    "updatedAt": datetime.now(timezone.utc),
                    "deleted": False,
                    "_class": "com.lefredy.lestounes.schemas.Track"
                }


        root_dir = Path(MUSIC_LIBRARY_PATH) / Path("Music")

        for dirpath, dirnames, filenames in root_dir.walk():
            
            for filename in filenames:
                full_path = dirpath / filename
                relative_path = full_path.relative_to(root_dir).as_posix()
                rel_path = str(relative_path)
                item = report(full_path, rel_path)
                if item == True:
                    if rel_path in leftovers:
                        leftovers.remove(rel_path)
                elif item != None:
                    track_collection.update_one(
                        {"path": item["path"]},
                        {"$set": item},
                        upsert=True
                    )
                    if rel_path in leftovers:
                        leftovers.remove(rel_path)

        if destructive:
            track_collection.delete_many({"path": {"$in": leftovers}})

        client.close()

    refresh_from_volume()