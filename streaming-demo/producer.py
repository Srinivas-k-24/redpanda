# producer.py
from confluent_kafka import Producer
import json
import time
import random
import uuid

# Configuration for the Kafka/Redpanda broker
# This will be updated based on whether we're running Kafka or Redpanda
BOOTSTRAP_SERVERS = 'localhost:9092' # Default, will be overridden by environment variable or CLI

def delivery_report(err, msg):
    """Called once for each message produced to indicate delivery result."""
    if err is not None:
        print(f"Message delivery failed: {err}")
    else:
        print(f"Message delivered to {msg.topic()} [{msg.partition()}] @ offset {msg.offset()}")

def generate_order():
    """Generates a simulated order event."""
    order_id = str(uuid.uuid4())
    user_id = random.randint(1000, 9999)
    product_id = random.choice(['PROD001', 'PROD002', 'PROD003', 'PROD004'])
    quantity = random.randint(1, 5)
    price = round(random.uniform(10.0, 500.0), 2)
    timestamp = int(time.time() * 1000) # milliseconds

    order = {
        "order_id": order_id,
        "user_id": user_id,
        "product_id": product_id,
        "quantity": quantity,
        "price": price,
        "timestamp": timestamp,
        "status": "pending"
    }
    return order

if __name__ == "__main__":
    conf = {'bootstrap.servers': BOOTSTRAP_SERVERS}
    producer = Producer(conf)

    topic = "orders"
    print(f"Starting producer for topic: {topic} on {BOOTSTRAP_SERVERS}")

    try:
        for i in range(10): # Produce 10 orders
            order = generate_order()
            order_json = json.dumps(order).encode('utf-8')

            # Asynchronously produce a message. The delivery report callback
            # will be triggered from poll() above, or when the producer is closed.
            producer.produce(topic, key=str(order['order_id']).encode('utf-8'), value=order_json, callback=delivery_report)
            producer.poll(0) # Serve delivery callback queue.
            time.sleep(1) # Simulate some delay between orders

        # Wait for any outstanding messages to be delivered and delivery report callbacks to be triggered.
        producer.flush()

        print("Finished producing messages.")

    except KeyboardInterrupt:
        print("Producer stopped by user.")
    finally:
        producer.flush()
