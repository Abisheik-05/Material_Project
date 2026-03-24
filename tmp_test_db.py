import os
import certifi
from pymongo import MongoClient
import urllib.parse
import sys

try:
    password = urllib.parse.quote_plus("Abcd@1234")
    MONGO_URI = f"mongodb+srv://admin:{password}@cluster0.au1pmdf.mongodb.net/?appName=Cluster0"
    client = MongoClient(MONGO_URI, tlsCAFile=certifi.where(), serverSelectionTimeoutMS=5000)
    # The ismaster command is cheap and does not require auth.
    client.admin.command('ismaster')
    print("MongoDB connection successful")
    
    db = client.material_db
    users_count = db.users.count_documents({})
    print(f"Users collection connected. Count: {users_count}")
    
except Exception as e:
    print(f"MongoDB connection failed: {e}")
    sys.exit(1)
