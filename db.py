from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()
_client = MongoClient(os.getenv("MONGO_URI"))
db = _client["traveloop"]
