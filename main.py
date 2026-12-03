from memory import handle_memory_commands, update_user_memories
from chatbot import ask_ai
from database import connection


print("\nAI Chatbot Started!")
print("Conversation memory enabled.")
print("Permanent SQLite memory enabled.")
print("Python and AI Engineering Tutor mode enabled.")
print("Type 'exit' to stop.\n")


try:
    while True:
        question = input("You: ").strip()

        # Exit command
        if question.lower() == "exit":
            print("Chatbot stopped.")
            break

        # Ignore empty messages
        if not question:
            print("Please enter a message.\n")
            continue

        # Handle memory commands
        if handle_memory_commands(question):
            continue

        # Get AI response
        answer = ask_ai(question)

        print("\nAI:", answer, "\n")

        # Extract and save new user memories
        try:
            saved_memories = update_user_memories(question)

            if saved_memories:
                print("Memory updated successfully.\n")

        except Exception as e:
            print("Memory update error:", e)


finally:
    connection.close()
