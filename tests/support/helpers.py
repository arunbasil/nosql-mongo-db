import json
import os
from typing import List, Dict, Any

def load_test_data(filename: str = "expected_data.json") -> List[Dict[str, Any]]:
    """
    Loads test data from the dedicated data directory.
    Default: tests/data/expected_data.json
    """
    # Get directory of current file (tests/support)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Go up one level to tests/, then down to data/
    data_dir = os.path.join(os.path.dirname(current_dir), "data")
    file_path = os.path.join(data_dir, filename)
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Test data not found at: {file_path}")
    
    with open(file_path, 'r') as f:
        data = json.load(f)
    return data


def assert_transaction_exists(actual_results: List[Dict], expected_txn_id: str):
    """
    Helper to find a transaction in a list of results and assert it exists.
    Returns the found transaction for further assertions.
    """
    found = next((t for t in actual_results if t["transaction_id"] == expected_txn_id), None)
    assert found is not None, f"Transaction {expected_txn_id} not found in query results"
    return found

def get_expected_fraud_ids(data: List[Dict]) -> List[str]:
    """Helper to extract IDs of all transactions labeled as fraud."""
    return [t["transaction_id"] for t in data if t.get("fraud_label") == 1]
