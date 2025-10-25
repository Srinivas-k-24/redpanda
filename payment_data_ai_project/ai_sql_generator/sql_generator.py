# ai_sql_generator/sql_generator.py
import openai
import json # Make sure this is imported if used in RedpandaDataFetcher
from ai_sql_generator.config import OPENAI_API_BASE, OPENAI_API_KEY, OPENAI_MODEL_ID
from ai_sql_generator.schema_definition import get_schema_for_prompt

# --- Define RedpandaDataFetcher FIRST ---
class RedpandaDataFetcher:
    def __init__(self, broker: str): # <--- THIS IS THE MISSING/INCORRECT PART
        self.broker = broker


    def fetch_and_filter_data(self, sql_query: str) -> dict:
        print(f"\n--- Simulating Redpanda Data Fetch ---")
        print(f"Generated SQL Query: {sql_query}")

        # Make the query parsing more robust
        query_lower = sql_query.lower()

        # Extract SELECT clause
        select_start = query_lower.find("select")
        from_start = query_lower.find("from")
        select_clause = ""
        if select_start != -1 and from_start != -1 and from_start > select_start:
            select_clause = query_lower[select_start + len("select"):from_start].strip()
        selected_columns = [col.strip().split('.')[-1] for col in select_clause.split(',') if col.strip()] # Also handle aliases like p.user_id

        # Extract FROM clause (target topic)
        where_start = query_lower.find("where")
        group_by_start = query_lower.find("group by")
        order_by_start = query_lower.find("order by")

        from_end_index = len(query_lower)
        if where_start != -1 and where_start > from_start:
            from_end_index = where_start
        elif group_by_start != -1 and group_by_start > from_start:
            from_end_index = group_by_start
        elif order_by_start != -1 and order_by_start > from_start:
            from_end_index = order_by_start
        
        target_topic = ""
        if from_start != -1:
            from_segment = query_lower[from_start + len("from"):from_end_index].strip()
            # Handle aliases: "payments AS p" -> "payments"
            target_topic = from_segment.split(" ")[0].strip()


        # Extract WHERE clause
        where_clause = None
        if where_start != -1:
            where_segment = query_lower[where_start + len("where"):].strip()
            # Remove group by/order by if they follow
            if group_by_start != -1 and group_by_start > where_start:
                where_segment = where_segment[:group_by_start - where_start - len("where")].strip()
            elif order_by_start != -1 and order_by_start > where_start:
                where_segment = where_segment[:order_by_start - where_start - len("where")].strip()
            where_clause = where_segment


        simulation_result = {
            "status": "success",
            "message": "Data fetching simulated. In a real system, this would involve Kafka consumption.",
            "simulated_query_parameters": {
                "target_topic": target_topic,
                "selected_columns": selected_columns,
                "where_clause": where_clause
            },
            "sample_data_retrieval_note": "Due to Redpanda's streaming nature, direct SQL execution like a RDBMS is not applicable. "
                                          "Instead, a consumer application would process messages, apply filters, and aggregate results."
        }

        # Simplified sample data retrieval logic
        if target_topic == "barcode_for_shopper" and where_clause and "easy_id = 123456789012" in where_clause:
            simulation_result["simulated_results"] = [
                {"BARCODE_FOR_SHOPPER_ID": 9100018441271423, "BARCODE": "1234567890123456", "EASY_ID": 123456789012, "SCANNED": "0"},
                {"BARCODE_FOR_SHOPPER_ID": 9100018441271424, "BARCODE": "1234567890123457", "EASY_ID": 123456789012, "SCANNED": "1"}
            ]
        elif target_topic == "barcode_token" and where_clause and "used_flag = '0'" in where_clause:
             simulation_result["simulated_results"] = [
                {"BARCODE_TOKEN_ID": 9100003277482391, "PARTITION_KEY": 0, "BARCODE_TOKEN": "ABCDEFGHI", "USED_FLAG": "0"},
                {"BARCODE_TOKEN_ID": 9100003277482392, "PARTITION_KEY": 1, "BARCODE_TOKEN": "JKLMNOPQR", "USED_FLAG": "0"}
             ]
        elif target_topic == "fqr_item" and where_clause and "unit_price > 1000" in where_clause:
             simulation_result["simulated_results"] = [
                {"FQR_ITEM_ID": 9100000000198439, "QR_CODE": "QR12345678901234", "UNIT_PRICE": 1200, "MERCHANT_CODE": "MERCH01"},
                {"FQR_ITEM_ID": 9100000000198440, "QR_CODE": "QR12345678901235", "UNIT_PRICE": 1500, "MERCHANT_CODE": "MERCH02"}
             ]
        else:
            simulation_result["simulated_results"] = [
                {"note": "No specific sample data for this query, but the intent is understood. "
                         "This is a simulation, actual Redpanda data would be consumed and filtered programmatically."},
                {"topic": target_topic, "columns_to_fetch": selected_columns, "filters_applied": where_clause}
            ]

        print(json.dumps(simulation_result, indent=2))
        print(f"--- End Simulation ---")
        return simulation_result

# --- Then define SQLGenerator ---
class SQLGenerator:
    def __init__(self):
        self.schema_prompt = get_schema_for_prompt()
        self.model_id = OPENAI_MODEL_ID
        self.client = openai.OpenAI(
            base_url=OPENAI_API_BASE,
            api_key=OPENAI_API_KEY,
        )

    def generate_sql_query(self, natural_language_query: str) -> str:
        """
        Converts a natural language query into a SQL query using the OpenAI model.
        """
        prompt = f"""
        You are an expert SQL query generator.
        Your task is to convert natural language questions into SQL queries based on the provided database schema.
        Only generate SQL queries that are SELECT statements. Do not generate DDL, DML, or any other type of SQL.
        Assume the database is a conceptual representation of streaming data, so focus on logical filtering and aggregation.

        {self.schema_prompt}

        Given the natural language query: "{natural_language_query}"

        Generate the SQL query:
        """

        try:
            response = self.client.chat.completions.create(
                model=self.model_id,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that generates SQL queries."},
                    {"role": "user", "content": prompt}
                ],
            )
            sql_query = response.choices[0].message.content.strip()

            if not sql_query.upper().startswith("SELECT"):
                raise ValueError("Generated query is not a SELECT statement.")

            return sql_query
        except openai.APIError as e:
            print(f"OpenAI API Error: {e}")
            return f"Error communicating with AI: {e}"
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            return f"An unexpected error occurred: {e}"
