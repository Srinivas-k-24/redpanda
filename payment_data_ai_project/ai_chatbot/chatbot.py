import openai
from ai_chatbot.config import OPENAI_API_BASE, OPENAI_API_KEY, OPENAI_CHAT_MODEL_ID
from ai_sql_generator.sql_generator import SQLGenerator, RedpandaDataFetcher # This import is correct now
from ai_sql_generator.config import REDPANDA_BROKER as SQL_GEN_REDPANDA_BROKER

class PaymentChatbot:
    def __init__(self):
        self.sql_generator = SQLGenerator()
        self.data_fetcher = RedpandaDataFetcher(broker=SQL_GEN_REDPANDA_BROKER)
        self.chat_model_id = OPENAI_CHAT_MODEL_ID
        self.conversation_history = [
            {"role": "system", "content": "You are a helpful assistant that generates SQL queries based on payment data. "
                                          "You can answer questions about users, payments, transactions, and locations. "
                                          "When asked for data, you will attempt to generate a SQL query and fetch results. "
                                          "If the query is too complex or ambiguous, ask for clarification. "
                                          "Always be polite and informative."}
        ]
        # Initialize the OpenAI client for the chatbot's general conversation
        self.chat_client = openai.OpenAI(
            base_url=OPENAI_API_BASE,
            api_key=OPENAI_API_KEY,
        )


    def process_message(self, user_message: str) -> str:
        self.conversation_history.append({"role": "user", "content": user_message})

        data_query_keywords = ["show me", "list", "what are", "find", "get me", "how many"]
        is_data_query = any(keyword in user_message.lower() for keyword in data_query_keywords)

        if is_data_query: # This 'if' is at a certain indentation
            try:
                generated_sql = self.sql_generator.generate_sql_query(user_message)

                if "Error communicating with AI" in generated_sql or "Generated query is not a SELECT statement" in generated_sql:
                    response_text = f"I had trouble generating a SQL query for that: {generated_sql}. Could you rephrase your question?"
                elif generated_sql.strip():
                    fetch_results = self.data_fetcher.fetch_and_filter_data(generated_sql)
                    
                    simulated_data = fetch_results.get("simulated_results", [])
                    if simulated_data:
                        data_str = "\n".join([str(item) for item in simulated_data])
                        response_text = (f"I found the following information based on your query:\n"
                                         f"```sql\n{generated_sql}\n```\n"
                                         f"Simulated Results:\n{data_str}\n"
                                         f"({fetch_results.get('sample_data_retrieval_note', '')})")
                    else:
                        response_text = (f"I generated the SQL query:\n```sql\n{generated_sql}\n```\n"
                                         f"However, the simulated data fetch did not return specific results for that. "
                                         f"({fetch_results.get('sample_data_retrieval_note', '')})")
                else:
                    response_text = "I couldn't generate a SQL query for that request. Can you be more specific?"

            except Exception as e:
                response_text = f"An error occurred while processing your data query: {e}. Please try again."
        else: # <--- This 'else' MUST align exactly with the 'if' above
            try:
                chat_response = self.chat_client.chat.completions.create(
                    model=self.chat_model_id,
                    messages=self.conversation_history[-5:],
                )
                response_text = chat_response.choices[0].message.content.strip()
            except openai.APIError as e:
                response_text = f"I'm sorry, I'm having trouble connecting to my brain right now: {e}"
            except Exception as e:
                response_text = f"An unexpected error occurred in the chatbot: {e}"

        self.conversation_history.append({"role": "assistant", "content": response_text})
        return response_text