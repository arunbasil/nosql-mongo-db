import pytest
from support.helpers import load_test_data, get_expected_fraud_ids, assert_transaction_exists
from support.logger import log

# Load expectation data once to use in assertions (Single Source of Truth)
EXPECTED_DATA = load_test_data()

@pytest.mark.usefixtures("check_data_state")
class TestFraudDetection:
    """
    Test Suite for Fraud Detection System.
    Uses 'check_data_state' autouse fixture (from conftest) to ensure DB is populated.
    """

    def test_mongo_connection(self, mongo_client):
        """Simple smoke test to assert DB is reachable."""
        log.info("Starting Smoke Test: Check MongoDB Connection")
        status = mongo_client.admin.command('ping')
        log.debug(f"Ping Result: {status}")
        assert status['ok'] == 1.0
        log.info("Connection Successful")

    def test_find_fraud_transactions(self, db):
        """
        Verify that querying {fraud_label: 1} returns exactly the fraud records from our JSON.
        We rely on the DB already being populated by scripts/load_test_data.py
        """
        log.info("Starting Test: Find Fraud Transactions")
        collection = db["transactions"] # Config-driven collection name in conftest/config
        
        # 1. Get Expected IDs from our JSON
        expected_fraud_ids = get_expected_fraud_ids(EXPECTED_DATA)
        log.debug(f"Expected Fraud IDs from JSON: {expected_fraud_ids}")
        
        # 2. Run Query
        log.info("Executing Query: {fraud_label: 1}")
        results = list(collection.find({"fraud_label": 1}))
        log.info(f"Query returned {len(results)} records")
        
        # 3. Assert Count
        assert len(results) == len(expected_fraud_ids), \
            f"Mismatch! Expected {len(expected_fraud_ids)} fraud records, found {len(results)}"
        
        # 4. Assert Content - Deep Verification
        for txn in results:
            # Remove DB-specific _id
            if "_id" in txn:
                del txn["_id"]
                
            # Find the source of truth record
            txn_id = txn["transaction_id"]
            expected_record = next((r for r in EXPECTED_DATA if r["transaction_id"] == txn_id), None)
            
            assert expected_record is not None, f"Found unexpected fraud transaction in DB: {txn_id}"
            
            # Deep compare all keys
            assert txn == expected_record, f"Data mismatch for {txn_id}!\nActual: {txn}\nExpected: {expected_record}"
            
        log.info("Fraud Transaction Validation Passed (Deep Content Check)")

    def test_high_value_transaction_logic(self, db):
        """
        Verify query logic for high value items (> 1000).
        Data Driven: We check our JSON for what SHOULD match.
        """
        log.info("Starting Test: High Value Transactions")
        collection = db["transactions"]
        threshold = 1000
        
        # 1. Calculate Expected from JSON
        expected_high_value = [t["transaction_id"] for t in EXPECTED_DATA if t["amount"] > threshold]
        log.debug(f"Expected High Value IDs (> {threshold}): {expected_high_value}")
        
        # 2. Run Query
        results = list(collection.find({"amount": {"$gt": threshold}}))
        log.info(f"Query found {len(results)} high value items")
        
        # 3. Assert
        assert len(results) == len(expected_high_value)
        found_ids = [txn["transaction_id"] for txn in results]
        
        for expected_id in expected_high_value:
            assert expected_id in found_ids, f"High value txn {expected_id} missing"

    def test_transaction_schema(self, db):
        """
        Verify that our documents actually have the required fields.
        We check one known ID: txn-standard-001
        """
        log.info("Starting Test: Schema Validation")
        collection = db["transactions"]
        target_id = "txn-standard-001" # Known ID from expected_data.json
        log.debug(f"Validating schema against transaction: {target_id}")
        
        item = collection.find_one({"transaction_id": target_id})
        assert item is not None, f"Could not find baseline transaction {target_id}"
        
        # Remove MongoDB internal _id field
        if "_id" in item:
            del item["_id"]
        
        # Assert Exact Match
        assert item == EXPECTED_DATA[0], f"Deep comparison failed for {target_id}.\nDB: {item}\nJSON: {EXPECTED_DATA[0]}"
        
        log.info("Deep Equality Validation Passed (Schema & Values)")
