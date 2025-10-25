# ai_sql_generator/main.py
from ai_sql_generator.sql_generator import SQLGenerator, RedpandaDataFetcher
from ai_sql_generator.config import REDPANDA_BROKER
import os

def main():
    # Set environment variables for OpenAI API
    # For local testing, you might export these in your shell:
    # export OPENAI_API_BASE="https://api.ai.public.rakuten-it.com/openai/v1/"
    # export OPENAI_API_KEY="YOUR_API_KEY_HERE"
    # export OPENAI_MODEL_ID="gpt-5"
    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY environment variable not set.")
        print("Please set it before running: export OPENAI_API_KEY='YOUR_KEY'")
        return

    sql_gen = SQLGenerator()
    data_fetcher = RedpandaDataFetcher(broker=REDPANDA_BROKER)

    print("AI SQL Generator Demo. Type 'exit' to quit.")
    while True:
        user_input = input("\nEnter your natural language query: ")
        if user_input.lower() == 'exit':
            break

        print("\nGenerating SQL...")
        generated_sql = sql_gen.generate_sql_query(user_input)
        print(f"\nGenerated SQL: \n```sql\n{generated_sql}\n```")

        if generated_sql and not generated_sql.startswith("Error"):
            print("\nSimulating data retrieval from Redpanda...")
            results = data_fetcher.fetch_and_filter_data(generated_sql)
            # In a real app, you'd process and display `results` meaningfully.
            print("\nSimulated Results:")
            # The fetch_and_filter_data already prints, so we just confirm here.
        else:
            print("SQL generation failed, skipping data retrieval.")

if __name__ == "__main__":
    main()