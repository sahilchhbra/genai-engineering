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

tools = {
    "add_numbers": add_numbers,
    "subtract_numbers": subtract_numbers,
    "multiply_numbers": multiply_numbers,
    "divide_numbers": divide_numbers,
    "kg_to_pounds": kg_to_pounds,
    "celsius_to_fahrenheit": celsius_to_fahrenheit,
    "km_to_miles": km_to_miles
}

print("Available tools:")
for tool_name in tools:
    print(tool_name)