# ai_chatbot/main.py
from ai_chatbot.chatbot import PaymentChatbot
import os

def main():
    # Set environment variables for OpenAI API
    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY environment variable not set.")
        print("Please set it before running: export OPENAI_API_KEY='YOUR_KEY'")
        return

    chatbot = PaymentChatbot()
    print("Welcome to the Payment Data Chatbot! Type 'exit' to quit.")

    while True:
        user_input = input("\nYou: ")
        if user_input.lower() == 'exit':
            print("Chatbot: Goodbye!")
            break

        print("Chatbot: Thinking...")
        response = chatbot.process_message(user_input)
        print(f"Chatbot: {response}")

if __name__ == "__main__":
    main()
