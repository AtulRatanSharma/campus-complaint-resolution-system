import os

USE_MOCK_DB = os.getenv("USE_MOCK_DB", "true").lower() == "true"

if USE_MOCK_DB:
    import mongomock

    client = mongomock.MongoClient()
else:
    from pymongo import MongoClient

    mongo_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    client = MongoClient(mongo_uri)

DB_NAME = os.getenv("MONGODB_DB", "campus_complaints")
db = client[DB_NAME]
complaints_collection = db["complaints"]
