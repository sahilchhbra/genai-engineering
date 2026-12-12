from langchain_core.messages import (SystemMessage, HumanMessage, AIMessage)
import sqlite3
import uuid
from langchain_ollama import ChatOllama


llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0.7
)

DATABASE_NAME = "chat.db"

def intialize_db():

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_messages(session_id, role, content):

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()
    cursor.execute("""
        INSERT INTO chat_history (session_id, role, content)
        VALUES (?, ?, ?)
        """, (session_id, role, content))

    connection.commit()
    connection.close()

def get_message_history(session_id):

    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT role, content
        FROM chat_history
        WHERE session_id = ?
        ORDER BY id
    """, (session_id,))

    messages = cursor.fetchall()
    connection.close()

    chat_history = [

        SystemMessage(
            content="You are a helpful AI assistant."
                    "Answer questions in a friendly manner."
        )
    ]

    for role, content in messages:
        if role == "user":
            chat_history.append(HumanMessage(content=content))

        elif role == "assistant":
            chat_history.append(AIMessage(content=content))

    return chat_history



def create_session():
    return str(uuid.uuid4())


def main():
    intialize_db()

    print("\n ============= PERSISTENT AI CHATBOT ============== \n")

    print("1. Start a new conversation")
    print("2. Continue an existing conversation")

    choice = input("\n Enter your choice: ")

    if choice == "1":
        session_id = create_session()
        print("\n New conversation started.")
        print(f"Session ID: {session_id}")

    elif choice == "2":
        session_id = input("\n Enter you session ID: ")

        if not session_id:
            print("\n Session ID not found.")
            return

        print("\n Continue your previous conversation...")

    else:
        print("\n Invalid choice.")
        return

    print("\n Type 'exit' to stop the conversation.\n")

    while True:
        user_input = input("\n You: ").strip()

        if user_input == "exit":
            print("Chatbot: Goodbye!")
            break

        if not user_input:
            continue

        chat_history = get_message_history(session_id)

        chat_history.append(HumanMessage(content=user_input))

        response = llm.invoke(chat_history)

        ai_response = response.content

        save_messages(session_id, "user", user_input)

        save_messages(session_id, "assistant", ai_response)

        print(f"\n AI response: {ai_response}\n")


if __name__ == "__main__":
    main()
