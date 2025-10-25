# ai_chatbot/config.py
import os

OPENAI_API_BASE = os.getenv("OPENAI_API_BASE", "https://api.ai.public.rakuten-it.com/openai/v1/")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_CHAT_MODEL_ID = os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-5") # Model for conversational aspects
