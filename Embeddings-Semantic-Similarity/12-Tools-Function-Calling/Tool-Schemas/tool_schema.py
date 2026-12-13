calculator_schema = {

    "name": "multiply_numbers",
    "description": "Multiplies two numbers and returns the result.",
    "parameters": {
        "type": "object",
        "properties": {
            "a" : {
                "type": "number",
                "description": "The first number",
            },
            "b" : {
                "type": "number",
                "description": "The second number",
            }
        },
        "required": ["a", "b"]
    }
}


print(calculator_schema)