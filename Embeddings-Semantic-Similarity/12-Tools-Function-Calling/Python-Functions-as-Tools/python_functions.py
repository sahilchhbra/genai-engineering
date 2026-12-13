def calculate_rectangle_area(length, width):
    area = length * width
    return area

result = calculate_rectangle_area(100, 200)


def multiply_numbers(a: float, b: float):
    return a * b


tool_arguments = {
    "a": 10,
    "b": 5
}

result = multiply_numbers(**tool_arguments)


print("Tool result: ", result)
