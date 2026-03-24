import json
import os
import urllib.parse
from datetime import datetime
from pathlib import Path
from uuid import uuid4

import certifi
from pymongo import ASCENDING, DESCENDING, MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import PyMongoError


class LocalUsersCollection:
    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists():
            self.file_path.write_text("[]", encoding="utf-8")

    def _read_users(self):
        try:
            return json.loads(self.file_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []

    def _write_users(self, users):
        self.file_path.write_text(json.dumps(users, indent=2), encoding="utf-8")

    def find_one(self, query):
        users = self._read_users()
        for user in users:
            if all(user.get(key) == value for key, value in query.items()):
                return user
        return None

    def insert_one(self, document):
        users = self._read_users()
        users.append(document)
        self._write_users(users)
        return {"inserted_id": document.get("email")}


class LocalHistoryCollection:
    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists():
            self.file_path.write_text("[]", encoding="utf-8")

    def _read_items(self):
        try:
            return json.loads(self.file_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []

    def _write_items(self, items):
        self.file_path.write_text(json.dumps(items, indent=2), encoding="utf-8")

    def create_index(self, *_args, **_kwargs):
        return None

    def insert_one(self, document):
        items = self._read_items()
        stored_document = dict(document)
        stored_document["_id"] = str(uuid4())
        created_at = stored_document.get("created_at")
        if hasattr(created_at, "isoformat"):
            stored_document["created_at"] = created_at.isoformat()
        items.append(stored_document)
        self._write_items(items)

        class InsertResult:
            inserted_id = stored_document["_id"]

        return InsertResult()

    def find(self, query, sort=None):
        items = self._read_items()
        filtered = [
            item for item in items
            if all(item.get(key) == value for key, value in query.items())
        ]

        if sort:
            field_name, direction = sort[0]
            reverse = direction == DESCENDING

            def sort_key(item):
                value = item.get(field_name)
                if field_name == "created_at" and isinstance(value, str):
                    try:
                        return datetime.fromisoformat(value)
                    except ValueError:
                        return datetime.min
                return value

            filtered.sort(key=sort_key, reverse=reverse)

        return filtered


_mongo_client: MongoClient | None = None
_mongo_database: Database | None = None


def _build_mongo_database() -> Database:
    password = urllib.parse.quote_plus("Abcd@1234")
    mongo_uri = os.getenv(
        "MONGO_URI",
        f"mongodb+srv://admin:{password}@cluster0.au1pmdf.mongodb.net/?appName=Cluster0",
    )
    client = MongoClient(
        mongo_uri,
        tlsCAFile=certifi.where(),
        serverSelectionTimeoutMS=5000,
    )
    client.admin.command("ping")
    global _mongo_client
    _mongo_client = client
    return client.material_db


def get_database() -> Database:
    global _mongo_database
    if _mongo_database is None:
        _mongo_database = _build_mongo_database()
    return _mongo_database


def get_collection(collection_name: str) -> Collection:
    return get_database()[collection_name]


def _build_local_collection():
    users_file = Path(__file__).resolve().parent / "data" / "users.json"
    return LocalUsersCollection(users_file)


def _build_local_history_collection():
    history_file = Path(__file__).resolve().parent / "data" / "materials_history.json"
    return LocalHistoryCollection(history_file)


try:
    users_collection = get_collection("users")
    materials_history_collection = get_collection("materials_history")
    materials_history_collection.create_index(
        [("user_email", ASCENDING), ("created_at", DESCENDING)]
    )
except PyMongoError:
    users_collection = _build_local_collection()
    materials_history_collection = _build_local_history_collection()
