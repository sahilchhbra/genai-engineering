import sqlite3

connection = sqlite3.connect("chat_history.db")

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

print("Table created successfully!")


messages = [
    ("session_101", "user", "Hi there!"),
    ("session_101", "assistant", "Hello! How can I help you today?"),
    ("session_101", "user", "Can you tell me what you do?"),
    ("session_101", "assistant", "I can answer questions, explain concepts and help with code."),
]

cursor.executemany(
    """
    INSERT INTO chat_history (session_id, role, content)
    VALUES (?, ?, ?)
    """, messages)

connection.commit()

print("Table created successfully!")

cursor.execute("""
    SELECT id, session_id, role, content, created_at
    FROM chat_history
    WHERE session_id = ?
    ORDER BY id
""", ("session_101",))


chat_messages = cursor.fetchall()


print("\n============= CHAT HISTORY ====================")

for message in chat_messages:
    print(f"ID: {message[0]}")
    print(f"Session: {message[1]}")
    print(f"Role: {message[2]}")
    print(f"content: {message[3]}")
    print(f"Timestamp: {message[4]}")
    print("-" * 40)

connection.close()

print("\nDB connection closed!")
