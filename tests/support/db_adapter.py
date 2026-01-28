from abc import ABC, abstractmethod
from pymongo import MongoClient
import uuid
import json
import time

try:
    from cassandra.cluster import Cluster
    from cassandra.query import dict_factory
except ImportError:
    Cluster = None  # Handle missing dependency if not installed

class DatabaseAdapter(ABC):
    """
    Abstract Interface for Fraud Database interactions.
    Tests will use this interface, ignoring whether it's Mongo or Cassandra.
    """
    
    @abstractmethod
    def connect(self):
        pass

    @abstractmethod
    def close(self):
        pass

    @abstractmethod
    def insert_transaction(self, transaction_data):
        pass

    @abstractmethod
    def get_transaction(self, directory_id):
        pass

    @abstractmethod
    def get_fraud_transactions(self):
        pass
    
    @abstractmethod
    def get_high_value_transactions(self, threshold):
        pass
    
    @abstractmethod
    def wipe_data(self):
        pass


class MongoAdapter(DatabaseAdapter):
    def __init__(self, uri, db_name, collection_name):
        self.uri = uri
        self.db_name = db_name
        self.collection_name = collection_name
        self.client = None
        self.db = None
        self.collection = None

    def connect(self):
        self.client = MongoClient(self.uri)
        # Force connection check
        self.client.admin.command('ping')
        self.db = self.client[self.db_name]
        self.collection = self.db[self.collection_name]
        print(f"Connected to MongoDB: {self.db_name}.{self.collection_name}")

    def close(self):
        if self.client:
            self.client.close()

    def insert_transaction(self, transaction_data):
        # Mongo is JSON native, so direct insert works
        return self.collection.insert_one(transaction_data)

    def get_transaction(self, transaction_id):
        item = self.collection.find_one({"transaction_id": transaction_id})
        if item and "_id" in item:
            del item["_id"]
        return item

    def get_fraud_transactions(self):
        return list(self.collection.find({"fraud_label": 1}, {"_id": 0}))
    
    def get_high_value_transactions(self, threshold):
        return list(self.collection.find({"amount": {"$gt": threshold}}, {"_id": 0}))

    def wipe_data(self):
        self.collection.delete_many({})


class CassandraAdapter(DatabaseAdapter):
    def __init__(self, hosts, keyspace="fraud_detection"):
        self.hosts = hosts
        self.keyspace = keyspace
        self.cluster = None
        self.session = None

    def connect(self):
        if not Cluster:
            raise ImportError("cassandra-driver not installed. Run 'pip install cassandra-driver'")
        
        print(f"Connecting to Cassandra hosts: {self.hosts}...")
        self.cluster = Cluster(self.hosts)
        self.session = self.cluster.connect()
        
        # Create Keyspace if not exists
        self.session.execute(f"""
            CREATE KEYSPACE IF NOT EXISTS {self.keyspace}
            WITH replication = {{'class': 'SimpleStrategy', 'replication_factor': '1'}}
        """)
        self.session.set_keyspace(self.keyspace)
        self.session.row_factory = dict_factory # Return dicts instead of rows
        
        # Create Table (Schema Enforcement!)
        # Cassandra is NOT schema-less like Mongo. We must define the table.
        # Mapping complex nested JSON (like merchant_details) to Text (JSON string) for simplicity
        # or separate columns. For this demo, we'll flatten critical fields and store JSON blobs for others.
        self.session.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id text PRIMARY KEY,
                timestamp text,
                amount decimal,
                currency text,
                fraud_label int,
                full_json text 
            )
        """)
        print(f"Connected to Cassandra Keyspace: {self.keyspace}")

    def close(self):
        if self.cluster:
            self.cluster.shutdown()

    def insert_transaction(self, txn):
        # Cassandra requires explicit mapping
        # Storing full JSON in a text column allows us to retrieve specific fields 
        # that we might not have modeled as columns, fulfilling the "JSON" requirement cleanly.
        query = """
            INSERT INTO transactions (transaction_id, timestamp, amount, currency, fraud_label, full_json)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        full_json_str = json.dumps(txn)
        self.session.execute(query, (
            txn["transaction_id"],
            txn["timestamp"],
            txn["amount"],
            txn["currency"],
            txn["fraud_label"],
            full_json_str
        ))

    def get_transaction(self, transaction_id):
        query = "SELECT full_json FROM transactions WHERE transaction_id = %s"
        row = self.session.execute(query, [transaction_id]).one()
        if row:
            return json.loads(row["full_json"])
        return None

    def get_fraud_transactions(self):
        # NOTE: efficiently querying by non-PK requires ALLOW FILTERING or a Secondary Index.
        # In prod, we'd use a secondary index or a different partition key.
        # Adding index dynamically for safety:
        try:
            self.session.execute("CREATE INDEX IF NOT EXISTS idx_fraud ON transactions (fraud_label)")
        except Exception:
            pass # Index might exist
            
        query = "SELECT full_json FROM transactions WHERE fraud_label = 1"
        rows = self.session.execute(query)
        return [json.loads(r["full_json"]) for r in rows]

    def get_high_value_transactions(self, threshold):
        # This is tricky in Cassandra without Spark/Solar. 
        # We will iterate or use ALLOW FILTERING (slow but works for test data).
        # ideally we would define a materialized view or secondary index.
        # For our 30 record test dataset, this is acceptable.
        query = "SELECT full_json FROM transactions ALLOW FILTERING" 
        rows = self.session.execute(query)
        all_txns = [json.loads(r["full_json"]) for r in rows]
        return [t for t in all_txns if t["amount"] > threshold]

    def wipe_data(self):
        self.session.execute("TRUNCATE transactions")
