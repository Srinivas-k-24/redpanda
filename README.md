# redpanda

## Features

*   **Redpanda Data Store:** Utilizes Redpanda (Kafka-compatible) for high-throughput, low-latency streaming storage of payment-related events.
*   **Demo Data Generation:** Scripts to populate Redpanda topics with realistic dummy data for users, payments, transactions, payment methods, and locations.
*   **AI SQL Generator:** Converts natural language questions into SQL `SELECT` queries based on a predefined conceptual schema. This allows users to "query" the streaming data intuitively.
*   **Simulated Data Fetcher:** A component that demonstrates how the generated SQL query's intent would be translated into fetching and filtering data from Redpanda topics (as Redpanda is not a traditional SQL database).
*   **AI Chatbot:** A conversational interface that integrates the AI SQL Generator to answer user questions about the payment data in a natural language format.

## Prerequisites

*   **Podman:** Installed and configured on your Mac.
*   **Python 3.8+:** Installed.
*   **OpenAI API Key:** Access to the OpenAI API with sufficient credits.
    *   `OPENAI_API_BASE`: `https://api.ai.public.rakuten-it.com/openai/v1/`
    *   `OPENAI_API_KEY`: Your actual API key.
    *   `OPENAI_MODEL_ID`: `gpt-5` or `gpt-5-2025-08-07`

## Setup and Running Instructions

### 1. Start Redpanda and Generate Data

1.  **Navigate to the `redpanda_setup` directory:**
    ```bash
    cd payment_data_ai_project/redpanda_setup
    ```

2.  **Start Redpanda using Podman Compose:**
    ```bash
    podman-compose up -d
    ```
    This will download the Redpanda image and start a broker container.

3.  **Create Redpanda Topics:**
    Wait a few moments for Redpanda to fully start. Then, execute the topic creation script inside the Redpanda container:
    ```bash
    podman exec redpanda-broker /bin/bash /scripts/create_topics.sh
    ```

4.  **Install Python dependencies for data generation:**
    ```bash
    pip install -r requirements.txt
    ```
    (Make sure you are in the `redpanda_setup` directory for this `requirements.txt`)

5.  **Generate and Populate Demo Payment Data:**
    ```bash
    python scripts/generate_payment_data.py
    ```
    This will produce a significant amount of demo data to your Redpanda topics.

### 2. Set OpenAI API Environment Variables

Before running the AI components, you need to set your OpenAI API credentials as environment variables.
Replace `YOUR_ACTUAL_OPENAI_API_KEY` with your key.

```bash
export OPENAI_API_BASE="https://api.ai.public.rakuten-it.com/openai/v1/"
export OPENAI_API_KEY="YOUR_ACTUAL_OPENAI_API_KEY"
export OPENAI_MODEL_ID="gpt-5" # Or gpt-5-2025-08-07
export OPENAI_CHAT_MODEL_ID="gpt-5" # Can be the same as OPENAI_MODEL_ID
