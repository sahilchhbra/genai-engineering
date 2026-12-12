from langchain_core.messages import (SystemMessage, HumanMessage, AIMessage)


system_message = SystemMessage(
    content = "You are a helpful AI assistant."
)

human_message = HumanMessage(
    content = "My name is Rahul."
)

ai_message = AIMessage(
    content = "Nice to meet you. Rahul!"
)

chat_history = [
    system_message,
    human_message,
    ai_message
]


for message in chat_history:
    print(f"{message.type}: {message.content}")