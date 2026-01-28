import json
import os
import sys
from pymongo import MongoClient

# Add project root to path so we can import tests.support for config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from tests.support.config import Config
except ImportError as e:
    print(f"Error importing config: {e}")
    sys.exit(1)

DATA_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tests/data/expected_data.json")

def load_data():
    """
    1. Connects to MongoDB using Config.
    2. Drops the test collection (Clean Slate).
    3. Loads data from expected_data.json.
    4. Inserts into DB.
    """
    print(f"Connecting to {Config.ENV.upper()} environment...")
    print(f"URI: {Config.MONGO_URI} | DB: {Config.DB_NAME}")
    
    try:
        client = MongoClient(Config.MONGO_URI)
        db = client[Config.DB_NAME]
        collection = db[Config.COLLECTION_NAME]
        
        # 1. Clean Slate
        print(f"Wiping collection '{Config.COLLECTION_NAME}'...")
        collection.delete_many({})
        
        # 2. Load JSON
        print(f"Loading data from {DATA_FILE}...")
        if not os.path.exists(DATA_FILE):
            print(f"ERROR: Data file not found at {DATA_FILE}")
            return

        with open(DATA_FILE, 'r') as f:
            data = json.load(f)
            
        if not data:
            print("No data found in JSON file.")
            return
            
        # 3. Insert
        result = collection.insert_many(data)
        print(f"Successfully inserted {len(result.inserted_ids)} records.")
        
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    load_data()
