import os
import certifi
from pymongo import MongoClient
import urllib.parse

# URL-encode the password to handle the '@' symbol correctly in 'Abcd@1234'
password = urllib.parse.quote_plus("Abcd@1234")
MONGO_URI = os.getenv("MONGO_URI", f"mongodb+srv://admin:{password}@cluster0.au1pmdf.mongodb.net/?appName=Cluster0")

client = MongoClient(MONGO_URI, tlsCAFile=certifi.where())
db = client.material_db
users_collection = db.users
