import pytest
from pymongo import MongoClient
import os
import sys

# Ensure we can import from support
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from support.config import Config
from support.logger import log

# --- Fixtures ---

@pytest.fixture(scope="session")
def mongo_client():
    """
    Connect to MongoDB using Config.
    Scope='session' means we only connect ONCE for the whole test run.
    """
    log.info(f"Connecting to MongoDB: {Config.MONGO_URI}")
    client = MongoClient(Config.MONGO_URI)
    try:
        # Ping to check connection
        client.admin.command('ping')
        log.info("MongoDB Connection Successful")
        yield client
    except Exception as e:
        log.error(f"Failed to connect to MongoDB: {e}")
        pytest.fail("Could not connect to MongoDB")
    finally:
        client.close()

@pytest.fixture(scope="session")
def db(mongo_client):
    """
    Return the database object.
    Scope='session' to share the DB reference.
    """
    return Config.get_collection_handle(mongo_client).database

@pytest.fixture(scope="session", autouse=True)
def check_data_state(db):
    """
    Verifies that the database has data BEFORE any tests run.
    If the DB is empty, testing against a "Pre-Loaded" integration env is impossible.
    """
    collection = db[Config.COLLECTION_NAME]
    count = collection.count_documents({})
    log.info(f"Pre-flight check: Found {count} documents in {Config.COLLECTION_NAME}")
    
    if count == 0:
        pytest.fail("Database is empty! Run 'python scripts/load_test_data.py' to initialize the environment.")
    
    return count
