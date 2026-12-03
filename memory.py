import re
import json

from config import client
from google.genai import types

from database import save_memory, get_memories, update_memory, delete_memory


ALLOWED_MEMORY_KEYS = {
    "name",
    "learning_goal",
    "learning_style",
    "occupation",
    "interests",
}


# Display saved memories
def display_memories():

    memories = get_memories()

    if not memories:
        print("No saved memories found.")
        return

    print("\nHere is what I remember about you:\n")

    for key, value in memories:
        print(f"-{key.replace('_', ' ').title()}: {value}")


# Detect memory deletion commands
def detect_memory_delete_command(message):

    message = message.lower().strip()

    message = message.replace("dont", "don't")
    message = message.replace("yo remember", "to remember")
    message = message.replace("remeber", "remember")

    direct_pattern = (
        r"\b(?:forget|delete|remove|erase)"
        r"\b.*?\b"
        r"(name|learning goal|learning style|occupation|interests)\b"
    )

    natural_pattern = (
        r"\bi (?:don't|do not) want you to remember my "
        r"(name|learning goals?|learning style|occupation|interests)\b"
    )

    match = re.search(direct_pattern, message)

    if match:
        return match.group(1).replace(" ", "_")

    match = re.search(natural_pattern, message)

    if match:
        category = match.group(1)
        category = category.replace(" goals", " goal")

        return category.replace(" ", "_")

    return None


# Detect memory update commands
def detect_memory_update_command(message):

    pattern = (
        r"\bmy\s+"
        r"(name|learning goal|learning style|occupation|interests)"
        r"\s+(?:has changed to|is now|should be|has been updated to)"
        r"\s+(.+?)\s*[.!?]*$"
    )

    match = re.search(pattern, message, re.IGNORECASE)

    if match:
        memory_key = match.group(1).replace(" ", "_")
        new_value = match.group(2).strip()

        return memory_key, new_value

    return None


# Handle memory commands
def handle_memory_commands(user_message):

    message = user_message.lower().strip()

    if message in [
        "show my memories",
        "what do you remember about me",
        "show what you know about me",
    ]:
        display_memories()
        return True

    update_request = detect_memory_update_command(user_message)

    if update_request:
        memory_key, new_value = update_request
        memories = dict(get_memories())

        if memory_key not in memories:
            print(f"No {memory_key.replace('_', ' ')} memory exists to update.")
            return True

        update_memory(memory_key, new_value)

        print(f"{memory_key.replace('_', ' ').title()} updated successfully.")

        return True

    memory_key = detect_memory_delete_command(message)

    if memory_key:
        memories = dict(get_memories())

        if memory_key not in memories:
            print(f"No {memory_key.replace('_', ' ')} memory was found.")
            return True

        delete_memory(memory_key)

        print(f"{memory_key.replace('_', ' ').title()} memory deleted successfully.")

        return True

    return False


# Build memory context for Gemini
def get_memory_context():

    memories = get_memories()

    if not memories:
        return "No saved information yet"

    memory_context = "Here is what you know about the user:\n"

    for key, value in memories:
        memory_context += f"-{key}: {value}\n"

    return memory_context


# Extract memories using Gemini
def extract_memories(user_message):

    extraction_prompt = f"""
    You are a personal memory extraction system.

    Analyse the user's message and identify explicit,
    useful personal information that is likely to remain
    relevant in future conversations.

    Only extract facts the user clearly states about themselves.

    Allowed memory categories:
    - name
    - learning_goal
    - learning_style
    - occupation
    - interests

    IMPORTANT RULES:

    1. Do not extract information from questions.
    2. Do not extract hypothetical statements.
    3. Do not extract guesses or assumptions.
    4. Do not extract temporary activities or short-term plans.
    5. Do not treat examples as personal information.
    6. Do not change the meaning of the user's statements.
    7. Only extract information that belongs to the user.
    8. If the user corrects previously stated information,
       extract the corrected information.

    Return only a valid JSON object.

    Example 1:
    User: My name is Ini.
    Output: {{"name": "Ini"}}

    Example 2:
    User: I prefer learning through practical exercises.
    Output: {{"learning_style": "practical coding exercises"}}

    Example 3:
    User: What if I wanted to become a data scientist?
    Output: {{}}

    Example 4:
    User: I might start learning Java next year.
    Output: {{}}

    Example 5:
    User: I am interested in machine learning.
    Output: {{"interests": "machine learning"}}

    If no useful information is found, return {{}}.

    User message:
    {user_message}
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=extraction_prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json", temperature=0
            ),
        )

        if not response.text:
            print("Gemini returned an empty response.")
            return {}

        extracted_data = json.loads(response.text)

        if not isinstance(extracted_data, dict):
            print("Unexpected response format.")
            return {}

        return extracted_data

    except json.JSONDecodeError:
        print("Gemini returned invalid JSON.")
        return {}

    except Exception as e:
        print("Memory extraction error:", e)
        return {}


# Validate extracted memories
def validate_memories(extracted_data):

    validated_memories = {}

    invalid_values = {"unknown", "none", "not specified", "not sure", "i don't know"}

    for key, value in extracted_data.items():
        if key not in ALLOWED_MEMORY_KEYS:
            continue

        if not isinstance(value, str):
            continue

        value = value.strip()

        if not value or len(value) > 200:
            continue

        if value.casefold() in invalid_values:
            continue

        validated_memories[key] = value

    return validated_memories


# Extract, validate and save memories
def update_user_memories(user_message):

    extracted_data = extract_memories(user_message)

    validated_data = validate_memories(extracted_data)

    for key, value in validated_data.items():
        save_memory(key, value)

    return validated_data
