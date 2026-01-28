import json
import random
import time
import uuid
from datetime import datetime
from faker import Faker
from pymongo import MongoClient

# Initialize Faker
fake = Faker()

# MongoDB Connection
MONGO_URI = "mongodb://admin:password@localhost:27017/"
DB_NAME = "fraud_detection"
COLLECTION_NAME = "transactions"

# Constants
NUM_TRANSACTIONS = 100  # Number of transactions to generate
OUTPUT_FILE = "transactions.json"

def generate_transaction():
    """Generates a single synthetic credit card transaction in Feedzai-style JSON format."""
    
    # Simulate a mix of normal and fraudulent transactions
    is_fraud = random.random() < 0.05  # 5% fraud rate
    
    # Transaction Details
    transaction_id = str(uuid.uuid4())
    timestamp = fake.iso8601()
    
    # Amount & Currency (Fraud often has higher amounts or round numbers, keeping it simple here)
    amount = round(random.uniform(10.0, 5000.0), 2)
    currency = "USD"
    
    # Card Details
    card_token = fake.credit_card_number(card_type=None)
    
    # Merchant Details
    merchant_id = fake.uuid4()
    merchant_name = fake.company()
    merchant_category_code = fake.random_int(min=1000, max=9999) # MCC
    merchant_country = fake.country_code()
    
    # Device & Network
    device_fingerprint = fake.sha256()
    ip_address = fake.ipv4()
    
    # Fraud Labels (Ground Truth) and Risk Score (Model Output Simulation)
    fraud_label = 1 if is_fraud else 0
    
    # Banking Fields (Status, Auth Code, POS, AVS)
    if is_fraud:
        risk_score = random.randint(75, 99)
        status = random.choice(["DECLINED", "PENDING", "APPROVED"]) # Some fraud gets through!
        auth_code = None if status == "DECLINED" else str(random.randint(100000, 999999))
        avs_result = random.choice(["N", "Z", "X"]) # Mismatch codes
    else:
        risk_score = random.randint(0, 40)
        status = "APPROVED"
        auth_code = str(random.randint(100000, 999999))
        avs_result = "Y" # Match

    pos_entry_mode = random.choice(["02", "05", "90", "07"]) # Magnetic, Chip, E-com, Contactless

    # Construct the JSON object
    transaction = {
        "transaction_id": transaction_id,
        "timestamp": timestamp,
        "amount": amount,
        "currency": currency,
        "card_token": card_token,
        "merchant_details": {
            "merchant_id": merchant_id,
            "merchant_name": merchant_name,
            "mcc": merchant_category_code,
            "country": merchant_country
        },
        "status": status,
        "auth_code": auth_code,
        "pos_entry_mode": pos_entry_mode,
        "avs_result": avs_result,
        "device": { "fingerprint": device_fingerprint, "ip_address": ip_address },
        "fraud_label": fraud_label,
        "risk_score": risk_score
    }
    
    return transaction

def main():
    # Connect to MongoDB
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]
    
    print(f"Generating {NUM_TRANSACTIONS} synthetic transactions...")
    
    transactions = []
    
    # Generate Data
    for _ in range(NUM_TRANSACTIONS):
        txn = generate_transaction()
        transactions.append(txn)
    
    # 1. Insert into MongoDB
    try:
        if transactions:
            collection.insert_many(transactions)
            print(f"Successfully inserted {len(transactions)} transactions into MongoDB collection '{COLLECTION_NAME}'.")
    except Exception as e:
        print(f"Error inserting into MongoDB: {e}")
        
    # 2. Save to JSON File
    try:
        with open(OUTPUT_FILE, 'w') as f:
            for txn in transactions:
                f.write(json.dumps(txn, default=str) + '\n') # JSON Lines format is common for data pipelines
        print(f"Successfully saved transactions to '{OUTPUT_FILE}'.")
    except Exception as e:
        print(f"Error saving to JSON file: {e}")

if __name__ == "__main__":
    main()
