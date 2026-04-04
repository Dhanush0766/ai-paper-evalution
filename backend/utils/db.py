from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from config import Config

_client = None
_db = None

def get_db():
    global _client, _db
    if _db is None:
        try:
            import certifi
            _client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=5000, tlsCAFile=certifi.where())
            _client.admin.command("ping")
            _db = _client[Config.DB_NAME]
            print(f"[DB] Connected to MongoDB: {Config.DB_NAME}")
        except ConnectionFailure as e:
            print(f"[DB] MongoDB connection failed: {e}")
            raise
    return _db


def get_collection(name: str):
    return get_db()[name]
