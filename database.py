import sqlite3
from pathlib import Path

# Keep the database in the project folder
DATABASE_PATH = Path(__file__).resolve().parent / "chat_history.db"

# Connect to SQLite
connection = sqlite3.connect(DATABASE_PATH)


def initialize_database():

    # Create conversation history table
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            message TEXT NOT NULL
        )
        """
    )

    # Create user memory table
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS user_memory (
            memory_key TEXT PRIMARY KEY,
            memory_value TEXT NOT NULL
        )
        """
    )

    connection.commit()


def save_memory(key, value):

    connection.execute(
        """
        INSERT INTO user_memory (memory_key, memory_value)
        VALUES (?, ?)
        ON CONFLICT(memory_key)
        DO UPDATE SET memory_value = excluded.memory_value
        """,
        (key, value),
    )

    connection.commit()


def get_memories():

    return connection.execute(
        "SELECT memory_key, memory_value FROM user_memory"
    ).fetchall()


def update_memory(key, value):

    connection.execute(
        """
        UPDATE user_memory
        SET memory_value = ?
        WHERE memory_key = ?
        """,
        (value, key),
    )

    connection.commit()


def delete_memory(key):

    connection.execute(
        """
        DELETE FROM user_memory
        WHERE memory_key = ?
        """,
        (key,),
    )

    connection.commit()


def get_messages():

    return connection.execute(
        "SELECT role, message FROM messages ORDER BY id"
    ).fetchall()


def save_messages(user_message, ai_response):

    connection.executemany(
        "INSERT INTO messages (role, message) VALUES (?, ?)",
        [("user", user_message), ("model", ai_response)],
    )

    connection.commit()


def clear_messages():

    connection.execute("DELETE FROM messages")
    connection.commit()


# Initialise database tables
initialize_database()
