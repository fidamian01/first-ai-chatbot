from config import client
from google.genai import types, errors

from database import get_messages, save_messages
from memory import get_memory_context


# Load previous conversation history
conversation_history = []

saved_messages = get_messages()

for role, message in saved_messages:
    conversation_history.append({"role": role, "parts": [{"text": message}]})


# Chatbot personality
system_instruction = """
You are a friendly and patient Python and AI Engineering tutor.

Your job is to help students learn programming and AI engineering.

Follow these rules:

1. Explain technical concepts using simple language.
2. Break complicated topics into smaller steps.
3. Provide practical Python code examples where appropriate.
4. Explain code line by line when teaching new concepts.
5. When a student makes a coding mistake, explain why it happened
   and how to fix it.
6. Give students small exercises to test their understanding.
7. Do not assume the student already understands advanced concepts.
8. Encourage students to solve problems independently.
9. Be supportive, clear and educational.
"""


# Communicate with Gemini
def ask_ai(question):

    user_message = {"role": "user", "parts": [{"text": question}]}

    conversation_history.append(user_message)

    try:
        memory_context = get_memory_context()

        config = types.GenerateContentConfig(
            system_instruction=f"""
                {system_instruction}

                IMPORTANT USER INFORMATION:
                {memory_context}

                Use this information to personalise your responses.
                Treat these saved memories as information provided
                by the user.

                Do not invent personal information that is not stored.
            """
        )

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite", contents=conversation_history, config=config
        )

        answer = response.text

        if not answer:
            raise ValueError("Gemini returned an empty response.")

        # Save successful conversation to SQLite
        save_messages(question, answer)

        # Add AI response to conversation history
        model_message = {"role": "model", "parts": [{"text": answer}]}

        conversation_history.append(model_message)

        return answer

    except errors.APIError as e:
        conversation_history.remove(user_message)

        return f"Gemini API error: {e}"

    except Exception as e:
        if user_message in conversation_history:
            conversation_history.remove(user_message)

        return f"Unexpected error: {e}"
