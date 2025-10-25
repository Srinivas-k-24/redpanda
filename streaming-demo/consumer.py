# consumer.py
from confluent_kafka import Consumer, KafkaException, KafkaError # Ensure KafkaError is imported
import json
import sys
import time

# Configuration for the Kafka/Redpanda broker
# This will be updated based on whether we're running Kafka or Redpanda
BOOTSTRAP_SERVERS = '127.0.0.1:9092' # Default, will be overridden by environment variable or CLI

if __name__ == "__main__":
    conf = {
        'bootstrap.servers': BOOTSTRAP_SERVERS,
        'group.id': 'order_processing_group', # A unique ID for this consumer group
        'auto.offset.reset': 'earliest' # Start consuming from the beginning of the topic if no offset is stored
    }

    consumer = Consumer(conf)
    topic = "orders"
    print(f"Starting consumer for topic: {topic} on {BOOTSTRAP_SERVERS}")

    try:
        consumer.subscribe([topic])

        while True:
            msg = consumer.poll(timeout=1.0) # Poll for messages with a 1-second timeout
            if msg is None:
                continue

            if msg.error():
                # --- NEW REVISED ERROR HANDLING ---
                # Note: KafkaError has inconsistent naming - _PARTITION_EOF has underscore, UNKNOWN_TOPIC_OR_PART does not
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    sys.stderr.write(f'%% {msg.topic()} [{msg.partition()}] reached end at offset {msg.offset()}\n')
                elif msg.error().code() == KafkaError.UNKNOWN_TOPIC_OR_PART:
                    sys.stderr.write(f'%% KafkaError: Topic or partition unknown, waiting for it to be created. Error: {msg.error()}\n')
                else:
                    # For any other actual Kafka error, raise an exception
                    raise KafkaException(msg.error())
                # --- END NEW REVISED ERROR HANDLING ---
            else:
                # Process the message
                order_key = msg.key().decode('utf-8')
                order_value = json.loads(msg.value().decode('utf-8'))
                print(f"Received Order - Key: {order_key}, Value: {order_value}")
                # Simulate processing
                time.sleep(0.1) # Small delay to simulate work

    except KeyboardInterrupt:
        print("Consumer stopped by user.")
    finally:
        consumer.close()
