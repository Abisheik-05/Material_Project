import json
import os
import urllib.parse
from pathlib import Path

import certifi
from pymongo import MongoClient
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


def _build_mongo_collection():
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
    db = client.material_db
    return db.users


def _build_local_collection():
    users_file = Path(__file__).resolve().parent / "data" / "users.json"
    return LocalUsersCollection(users_file)


try:
    users_collection = _build_mongo_collection()
except PyMongoError:
    users_collection = _build_local_collection()
