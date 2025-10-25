# ai_sql_generator/config.py
import os

OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "https://api.ai.public.rakuten-it.com/openai/v1/")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY") # You'll need to set this environment variable
OPENAI_MODEL_ID = os.getenv("OPENAI_MODEL_ID", "gpt-5") # Or gpt-5-2025-08-07

REDPANDA_BROKER = "localhost:9092" # Address of your Redpanda broker
