import os

class Config:
    """
    Centralized configuration for the test suite.
    Toggles between environments via 'TEST_ENV' environment variable.
    """
    ENV = os.getenv("TEST_ENV", "local").lower()
    
    # MongoDB Settings
    if ENV == "local":
        MONGO_URI = os.getenv("MONGO_URI", "mongodb://admin:password@localhost:27017/")
        DB_NAME = "fraud_detection"
        COLLECTION_NAME = "transactions"
    elif ENV == "dev":
        MONGO_URI = os.getenv("MONGO_URI", "mongodb://dev-mongo:27017/")
        DB_NAME = "fraud_detection_dev"
        COLLECTION_NAME = "transactions"
    elif ENV == "qa":
        MONGO_URI = os.getenv("MONGO_URI", "mongodb://qa-mongo:27017/")
        DB_NAME = "fraud_detection_qa"
        COLLECTION_NAME = "transactions"
    else:
        raise ValueError(f"Unknown environment: {ENV}")

    @classmethod
    def get_collection_handle(cls, client):
        return client[cls.DB_NAME][cls.COLLECTION_NAME]
