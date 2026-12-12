from langchain_core.messages import (SystemMessage, HumanMessage, AIMessage)
from langchain_ollama import ChatOllama


llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0.7
)


chat_history = [

    SystemMessage(
        content= "You are a helpful AI assistant."
                "Answer questions in a friendly manner."
    )
]

print("AI chatbot started!")

print("Type 'exit' to stop the conversation.\n")


while True:

    user_input = input("You: ")

    if user_input.lower() == "exit":
        print("Chatbot: Goodbye!")
        break

    chat_history.append(
        HumanMessage(content=user_input)
    )

    response = llm.invoke(chat_history)

    chat_history.append(
        AIMessage(content=response.content)
    )

    print(f"AI: {response.content}\n")
