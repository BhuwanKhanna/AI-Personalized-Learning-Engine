import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = "ai_learning_engine"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

# Collections
users = db.users
quizzes = db.quizzes
performance_logs = db.performance_logs

def get_db():
    return db
