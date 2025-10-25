# data_ingestion/streaming_processor.py

import os
from kafka import KafkaConsumer
from sqlalchemy import create_engine, text
import json
import logging

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

logging.basicConfig(level=logging.INFO)

# --- Configuration ---
REDPANDA_BROKERS = os.getenv("REDPANDA_BROKERS")
PG_URI = (
    f"postgresql://{os.getenv('PG_USER')}:{os.getenv('PG_PASS')}"
    f"@{os.getenv('PG_HOST')}:{os.getenv('PG_PORT')}/{os.getenv('PG_DB')}"
)

# Topics to consume
TOPICS = ['payment_users', 'payment_events', 'fraud_alerts']

# --- Database Setup ---
engine = create_engine(PG_URI)

def process_and_insert(topic, data):
    """Placeholder function to insert data into the corresponding SQL table."""
    try:
        # NOTE: This is where complex JSON parsing and validation would happen
        with engine.connect() as connection:
            if topic == 'payment_users':
                stmt = text(
                    "INSERT INTO users (user_id, name, location_city, registration_date) "
                    "VALUES (:user_id, :name, :location_city, NOW()) ON CONFLICT (user_id) DO NOTHING"
                )
                connection.execute(stmt, **data)
                
            elif topic == 'payment_events':
                stmt = text(
                    "INSERT INTO payments (payment_id, user_id, amount, status, timestamp) "
                    "VALUES (:payment_id, :user_id, :amount, :status, :timestamp)"
                )
                connection.execute(stmt, **data)
            
            # Add logic for 'fraud_alerts' here...
            
            connection.commit()
            logging.info(f"Inserted record for {topic}: {data.get('id')}")

    except Exception as e:
        logging.error(f"DB Error for topic {topic}: {e}")

def start_consumer():
    """Starts the Redpanda consumer and stream processor."""
    consumer = KafkaConsumer(
        *TOPICS,
        bootstrap_servers=REDPANDA_BROKERS,
        auto_offset_reset='earliest',
        enable_auto_commit=True,
        value_deserializer=lambda x: json.loads(x.decode('utf-8'))
    )
    
    logging.info(f"Starting consumer for topics: {TOPICS}")
    
    for message in consumer:
        process_and_insert(message.topic, message.value)

if __name__ == "__main__":
    start_consumer()