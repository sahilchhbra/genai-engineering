def multiply_numbers(a, b):
    return a * b

def calculate_km_to_miles(km):
    return km * 0.62137


def execute_tool(tool_request):

    tool_name = tool_request["name"]
    arguments = tool_request["arguments"]

    if tool_name == "multiply_numbers":
      return multiply_numbers(**arguments)

    elif tool_name == "calculate_km_to_miles":
        return calculate_km_to_miles(**arguments)

    else:
        raise ValueError("Unknown tool requested")



tool_request = {
    "name": "multiply_numbers",
    "arguments": {
        "a": 10,
        "b": 20
    }
}


result = execute_tool(tool_request)

print("Tool execution result: ", result)
