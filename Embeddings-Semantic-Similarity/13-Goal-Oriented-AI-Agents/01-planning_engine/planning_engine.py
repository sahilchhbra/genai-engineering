import json
from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0,
    format="json",
    num_predict=1000
)


def generate_execution_plan(goal, duration_days, daily_hours):

    total_actionable_hours = duration_days * daily_hours
    prompt = f"""
    You are an expert productivity task planning assistant.
    
    Create a realistic execution plan based on the user's actual goal.
    
    USER goal.
    {goal}
    
    AVAILABLE time:
    {duration_days} days
    
    DAILY AVAILABLE hours:
    {daily_hours} hours
    
    TOTAL AVAILABLE hours:
    {total_actionable_hours}
    
    Instructions:
    1. Generate only 5-7 actionable tasks.
    2. Assign a unique task ID to every task.
    3. Assign Priority: High, Medium or Low.
    4. Keep task descriptions within 15 words.
    5. Estimate the time required for each task.
    6. Identify dependencies using task Ids.
    7. Tasks without dependencies should have an empty list.
    8. Keep the total estimated time within the {total_actionable_hours}.
    9. Return only valid JSON. Do not use Markdown

    Expected JSON format
    
    {{
    
        "goal": "User's goal",
        "tasks": [
            {{
              "task_id": 1,
              "title": "Task title",
              "description": "Task Description",
              "priority": "High",
              "dependencies": [],
              "estimated_hours": 2,
            }}
      ],
    }}
    """

    response = llm.invoke(prompt)

    # print("\n Raw LLM Response: ", repr(response.content))
    response_text = response.content.strip()

    if not response_text:
        raise ValueError("Empty response from LLM")

    response_text = response.content.strip()


    if response_text.startswith("```"):
        response_text = response_text.split("\n", 1)[1]
        response_text = response_text.rsplit("```",1)[0]

    execution_plan = json.loads(response_text)
    return execution_plan


if __name__ == "__main__":

    user_goal = input("Enter your goal: ")
    days = int(input("AVAILABLE days: "))
    hours = int(input("Enter AVAILABLE hours per day: "))

    plan = generate_execution_plan(user_goal, days, hours)

    print("\n ======== Generated Execution Plan =================")

    print(json.dumps(plan, indent=4))