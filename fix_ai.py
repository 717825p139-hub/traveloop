with open("routes/ai.py", "r") as f:
    content = f.read()

content = content.replace("from app import mongo", "from db import db as mongo_db")
content = content.replace("mongo.db.", "mongo_db.")

with open("routes/ai.py", "w") as f:
    f.write(content)
print("Done!")
