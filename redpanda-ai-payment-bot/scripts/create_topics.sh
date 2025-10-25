#!/bin/bash
# Wait for Redpanda to be healthy (optional but recommended)
echo "Waiting for Redpanda to be ready..."
until podman exec redpanda-0 rpk cluster health | grep -q healthy; do
  sleep 2
done
echo "Redpanda is healthy. Creating topics..."

# Create the payment topics
podman exec -it redpanda-0 rpk topic create payment_users -p 3
podman exec -it redpanda-0 rpk topic create payment_events -p 5
podman exec -it redpanda-0 rpk topic create fraud_alerts -p 1

echo "Topics created: payment_users, payment_events, fraud_alerts."