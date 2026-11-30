"""Clean demo state for Universal Voice Assistant.
Resets arthiq.db with fresh realistic data for Food, Groceries, Rides and User.
"""
import os
import sys
from db.session import engine
from db.models import Base
from db.seed import seed

DB = "arthiq.db"
if os.path.exists(DB):
    try:
        os.remove(DB)
    except PermissionError:
        print("Cannot delete arthiq.db. Stop uvicorn and run this again.")
        sys.exit(1)

Base.metadata.create_all(engine)
seed()
print("\nUniversal Voice Assistant demo state ready.")
print("Start the server: uvicorn api.main:app --reload")
