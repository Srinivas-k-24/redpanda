# redpanda_setup/scripts/generate_payment_data.py
import json
import time
import uuid
import random
from datetime import datetime, timedelta
from confluent_kafka import Producer
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from shared.models import User, PaymentMethod, Transaction, Payment, Location
import sys
import os

# Configuration
REDPANDA_BROKER = "localhost:9092"
NUM_USERS = 100
NUM_PAYMENTS_PER_USER = 50
NUM_LOCATIONS_PER_USER = 10
DELAY_SECONDS = 0.1 # Small delay to simulate real-time data

# Kafka Producer configuration
producer_config = {
    'bootstrap.servers': REDPANDA_BROKER,
    'client.id': 'payment-data-generator'
}

producer = Producer(producer_config)

def delivery_report(err, msg):
    """ Called once for each message produced to indicate delivery result.
        Triggered by poll() or flush(). """
    if err is not None:
        print(f"Message delivery failed: {err}")
    # else:
    #     print(f"Message delivered to {msg.topic()} [{msg.partition()}]")

def generate_data():
    print("Starting data generation...")

    user_ids = []
    payment_method_ids = []
    transaction_ids = []

    # --- Generate Users ---
    print(f"Generating {NUM_USERS} users...")
    for i in range(NUM_USERS):
        user_id = str(uuid.uuid4())
        user_ids.append(user_id)
        user = User(
            user_id=user_id,
            username=f"user_{i}",
            email=f"user_{i}@example.com",
            registration_date=datetime.utcnow() - timedelta(days=random.randint(1, 365)),
            country=random.choice(["USA", "Canada", "UK", "Germany", "France"]),
            city=random.choice(["New York", "Toronto", "London", "Berlin", "Paris"])
        )
        producer.produce('users', key=user.user_id.encode('utf-8'), value=user.model_dump_json().encode('utf-8'), callback=delivery_report)
        producer.poll(0)
        # time.sleep(DELAY_SECONDS)

    # --- Generate Payment Methods ---
    print(f"Generating payment methods...")
    for user_id in user_ids:
        for _ in range(random.randint(1, 3)): # Each user has 1-3 payment methods
            method_id = str(uuid.uuid4())
            payment_method_ids.append(method_id)
            method_type = random.choice(["credit_card", "debit_card", "paypal", "bank_transfer"])
            payment_method = PaymentMethod(
                method_id=method_id,
                user_id=user_id,
                method_type=method_type,
                card_last_four=str(random.randint(1000, 9999)) if "card" in method_type else None,
                bank_name=random.choice(["Bank A", "Bank B", "Bank C"]) if method_type == "bank_transfer" else None,
                is_active=random.choice([True, False])
            )
            producer.produce('payment_methods', key=payment_method.method_id.encode('utf-8'), value=payment_method.model_dump_json().encode('utf-8'), callback=delivery_report)
            producer.poll(0)
            # time.sleep(DELAY_SECONDS)

    # --- Generate Transactions and Payments ---
    print(f"Generating transactions and payments...")
    for user_id in user_ids:
        for _ in range(NUM_PAYMENTS_PER_USER):
            transaction_id = str(uuid.uuid4())
            transaction_ids.append(transaction_id)
            
            # Select a random payment method for this user (for simplicity, we'll just pick from all, not user-specific)
            # In a real app, you'd filter payment_method_ids by user_id
            selected_method_id = random.choice(payment_method_ids) 

            amount = round(random.uniform(1.0, 1000.0), 2)
            currency = random.choice(["USD", "EUR", "GBP"])
            transaction_date = datetime.utcnow() - timedelta(days=random.randint(0, 30), hours=random.randint(0, 23))
            status = random.choice(["completed", "pending", "failed"])

            transaction = Transaction(
                transaction_id=transaction_id,
                user_id=user_id,
                payment_method_id=selected_method_id,
                amount=amount,
                currency=currency,
                transaction_date=transaction_date,
                status=status,
                description=f"Purchase from merchant {random.randint(100, 999)}",
                merchant_id=str(uuid.uuid4())
            )
            producer.produce('transactions', key=transaction.transaction_id.encode('utf-8'), value=transaction.model_dump_json().encode('utf-8'), callback=delivery_report)
            
            # Simulate a payment event for completed transactions
            if status == "completed":
                payment = Payment(
                    payment_id=str(uuid.uuid4()),
                    transaction_id=transaction_id,
                    user_id=user_id,
                    amount=amount,
                    currency=currency,
                    payment_date=transaction_date + timedelta(minutes=random.randint(1, 5)), # Payment slightly after transaction
                    payment_type=random.choice(["purchase", "subscription"]),
                    status="success",
                    fee_amount=round(amount * 0.01, 2)
                )
                producer.produce('payments', key=payment.payment_id.encode('utf-8'), value=payment.model_dump_json().encode('utf-8'), callback=delivery_report)
            
            producer.poll(0)
            # time.sleep(DELAY_SECONDS)

    # --- Generate Locations ---
    print(f"Generating locations...")
    for user_id in user_ids:
        for _ in range(NUM_LOCATIONS_PER_USER):
            location = Location(
                location_id=str(uuid.uuid4()),
                user_id=user_id,
                latitude=round(random.uniform(-90.0, 90.0), 6),
                longitude=round(random.uniform(-180.0, 180.0), 6),
                timestamp=datetime.utcnow() - timedelta(minutes=random.randint(1, 60)),
                ip_address=f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}",
                device_info=random.choice(["iOS", "Android", "Web"])
            )
            producer.produce('locations', key=location.location_id.encode('utf-8'), value=location.model_dump_json().encode('utf-8'), callback=delivery_report)
            producer.poll(0)
            # time.sleep(DELAY_SECONDS)

    producer.flush()
    print("Data generation complete.")

if __name__ == "__main__":
    generate_data()

