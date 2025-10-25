#!/bin/bash
# redpanda_setup/scripts/create_topics.sh

echo "Waiting for Redpanda to be ready..."

# Define the rpk command to check for readiness
# Using --brokers as a global flag for rpk
RPK_BROKERS="--brokers localhost:9092" # Define the broker address once

# Loop until the RPK_CHECK_CMD exits successfully (status 0)
ATTEMPTS=0
MAX_ATTEMPTS=30 # Try for up to 30 * 2 = 60 seconds
while ! rpk $RPK_BROKERS topic list > /dev/null 2>&1; do
  if [ $ATTEMPTS -ge $MAX_ATTEMPTS ]; then
    echo "Redpanda did not become ready after $MAX_ATTEMPTS attempts. Exiting."
    # For debugging, run the command without redirecting output here
    echo "Last attempt output:"
    rpk $RPK_BROKERS topic list # Run without redirection for error output
    exit 1
  fi
  echo "Redpanda not ready yet, waiting... (Attempt $((ATTEMPTS+1)))"
  sleep 2
  ATTEMPTS=$((ATTEMPTS+1))
done
echo "Redpanda is ready."

TOPICS=(
  "barcode_for_shopper"
  "barcode_token"
  "fqr_item"
)

for TOPIC in "${TOPICS[@]}"; do
  echo "Creating topic: $TOPIC"
  # Use the same RPK_BROKERS variable for creation
  rpk $RPK_BROKERS topic create "$TOPIC" --partitions 3 --replicas 1
done

echo "All topics created."
