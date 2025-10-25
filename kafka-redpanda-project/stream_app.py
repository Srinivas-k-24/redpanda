import sys
import time
from kafka import KafkaProducer, KafkaConsumer
import json

TOPIC_NAME = "test_topic"

def run_producer(bootstrap_servers):
    print(f"Starting Producer for: {bootstrap_servers}")
    try:
        producer = KafkaProducer(
            bootstrap_servers=bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        
        for i in range(5):
            message = {'id': i, 'timestamp': time.time(), 'data': f'Test Message {i} from {bootstrap_servers[0]}'}
            producer.send(TOPIC_NAME, value=message)
            print(f"-> Produced: {message}")
            time.sleep(1)

        producer.flush()
        print("Producer finished sending messages.")

    except Exception as e:
        print(f"Producer ERROR: Could not connect to {bootstrap_servers}: {e}")

def run_consumer(bootstrap_servers):
    print(f"\nStarting Consumer for: {bootstrap_servers} (waiting for messages...)")
    try:
        consumer = KafkaConsumer(
            TOPIC_NAME,
            bootstrap_servers=bootstrap_servers,
            auto_offset_reset='earliest',
            enable_auto_commit=True,
            group_id='my-streaming-group',
            value_deserializer=lambda x: json.loads(x.decode('utf-8'))
        )
        
        # Consume for a short period
        start_time = time.time()
        for message in consumer:
            print(f"<- Consumed: Topic={message.topic}, Partition={message.partition}, Offset={message.offset}, Value={message.value}")
            if time.time() - start_time > 10:  # Stop after 10 seconds of consuming
                break

    except Exception as e:
        print(f"Consumer ERROR: Could not connect to {bootstrap_servers}: {e}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python3 stream_app.py <kafka|redpanda>")
        sys.exit(1)

    mode = sys.argv[1].lower()
    
    # NOTE: The ports match the 'ports' mapping in the podman-compose.yml
    if mode == 'kafka':
        BROKERS = ['49.205.72.130:9092']
    elif mode == 'redpanda':
        BROKERS = ['49.205.72.130:19092']
    else:
        print("Invalid mode. Use 'kafka' or 'redpanda'.")
        sys.exit(1)
        
    print(f"--- Running in {mode.upper()} Mode ---")
    
    # Create the topic before running
    # With Redpanda, we set auto_create_topics_enabled=true, but 
    # for a proper Kafka comparison, we should manually create the topic first,
    # or rely on the producer to create it (which both Kafka and Redpanda do).
    
    run_producer(BROKERS)
    run_consumer(BROKERS)