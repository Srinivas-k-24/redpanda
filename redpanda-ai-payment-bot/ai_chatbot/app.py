# ai_chatbot/app.py

import streamlit as st
from langchain_community.utilities import SQLDatabase
from langchain_openai import OpenAI
from langchain_experimental.sql import SQLDatabaseChain
from langchain.callbacks.manager import CallbackManagerForChainRun
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv() 

# --- Configuration ---
DB_URI = (
    f"postgresql://{os.getenv('PG_USER')}:{os.getenv('PG_PASS')}"
    f"@{os.getenv('PG_HOST')}:{os.getenv('PG_PORT')}/{os.getenv('PG_DB')}"
)

# Set OpenAI API key from environment
if os.getenv("OPENAI_API_KEY"):
    os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")
else:
    st.error("OPENAI_API_KEY not found in .env file.")

@st.cache_resource
def get_llm_chain():
    # 1. Connect to the DB
    db = SQLDatabase.from_uri(DB_URI)
    # 2. Initialize LLM
    llm = OpenAI(temperature=0)
    # 3. Create the SQL Chain
    return SQLDatabaseChain.from_llm(llm, db, verbose=True)

# --- Streamlit Interface ---
st.title("💳 Payment Data AI Query Bot")
# ... (Rest of the Streamlit and LangChain logic from previous response)
# ... (This handles the chat input, LLM call, and result display)