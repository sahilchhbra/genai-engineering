
from Calculator_Tool.calculator_tool import (
    add_numbers,
    subtract_numbers,
    multiply_numbers,
    divide_numbers
)

from Unit_Conversion_Tool.unit_converter import (
    km_to_miles,
    celsius_to_fahrenheit,
    kg_to_pounds
)

from langchain_core.tools import tool
from langchain_ollama import ChatOllama
from langchain_core.messages import ToolMessage

@tool
def add_tool(a: float, b: float) -> float:
    """Add two numbers and return their sum."""
    return add_numbers(a, b)

@tool
def subtract_tool(a: float, b: float) -> float:
    """Subtract the second number from the first number."""
    return subtract_numbers(a, b)

@tool
def multiply_tool(a: float, b: float) -> float:
    """Multiply two numbers and return their product."""
    return multiply_numbers(a, b)

@tool
def divide_tool(a: float, b: float) -> float:
    """Divide the first number by the second number."""
    return divide_numbers(a, b)

@tool
def km_to_miles_tool(kilometers: float) -> float:
    """Convert a distance from kilometers to miles."""
    return km_to_miles(kilometers)

@tool
def celsius_to_fahrenheit_tool(celsius: float) -> float:
    """Convert a temperature from celsius to fahrenheit."""
    return celsius_to_fahrenheit(celsius)

@tool
def kg_to_pounds_tool(kilograms: float) -> float:
    """Convert weight from kilograms to pounds."""
    return kg_to_pounds(kilograms)


tools = [
    add_tool,
    subtract_tool,
    multiply_tool,
    divide_tool,
    km_to_miles_tool,
    celsius_to_fahrenheit_tool,
    kg_to_pounds_tool
]


llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0.7
)

llm_with_tools = llm.bind_tools(tools)


response = llm_with_tools.invoke(
    "What is 125 multiplied by 48?"
)

print(response.tool_calls)
print("\n AI response: ", response.content)


tools_by_name = {
    tool.name: tool
    for tool in tools
}

tool_messages = []

for tool_call in response.tool_calls:

    selected_tool = tools_by_name[tool_call["name"]]
    result = selected_tool.invoke(tool_call["args"])

    print("Tool name: ", tool_call["name"])
    print("Tool Results: ", result)

    tool_messages.append(
        ToolMessage(
            content = str(result),
            tool_call_id = tool_call["id"]
        )
    )


final_response = llm.invoke(
    [
        ("human", "What is 125 multiplied by 48?"),
        response,
        *tool_messages
    ]
)

print("\n\n FINAL answer: ", final_response.content)