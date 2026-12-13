import dotenv
import os
from openai import OpenAI
import json

dotenv.load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY") or None
BASE_URL = os.getenv("OPENROUTER_BASE_URL") or None
MODEL = os.getenv("MODEL", "gpt-4o-mini")

# State: the wardrobe persists across tool calls and across the whole conversation
WARDROBE = {
    "blue sweater": "dirty",
    "brown jacket": "dirty",
}

# Tools registry in the OpenAI function calling format
TOOLS_REGISTRY = [
    {
        "type": "function",
        "name": "check_weather",
        "description": "Check the current weather conditions.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "type": "function",
        "name": "get_wardrobe_items",
        "description": "List all clothing items in the wardrobe with their status (clean or dirty).",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "type": "function",
        "name": "wash_clothing",
        "description": "Wash a dirty clothing item to make it clean",
        "parameters": {
            "type": "object",
            "properties": {
                "item_name": {
                    "type": "string",
                    "description": "Name of the clothing item to wash",
                }
            },
            "required": ["item_name"],
        },
    },
]


def check_weather() -> str:
    # No real weather fetching needed: always return the same data
    return "Cold, rainy"


def get_wardrobe_items() -> str:
    if not WARDROBE:
        return "The wardrobe is empty"
    return "; ".join(f"Item {name} is {status}" for name, status in WARDROBE.items())


def wash_clothing(item_name: str) -> str:
    key = item_name.strip().lower()
    if key not in WARDROBE:
        return f"Item '{item_name}' not found in wardrobe"
    WARDROBE[key] = "clean"
    return f"{key} is washed"


# Mapping from tool names to their implementations
TOOL_NAME_TO_FUNC = {
    "check_weather": check_weather,
    "get_wardrobe_items": get_wardrobe_items,
    "wash_clothing": wash_clothing,
}

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

SYSTEM_PROMPT = """
You are a helpful assistant, your goal is to help user.
You have an access to the wardrobe and weather through tools, you can also clean dirty items.
Don't ask for permission to do the task, just do everything you can to help user.
"""

MAX_ITERATIONS = 5


def get_response(context):
    """THINK step: send the conversation context to the LLM."""
    return client.responses.create(
        model=MODEL,
        instructions=SYSTEM_PROMPT,
        input=context,
        tools=TOOLS_REGISTRY,
    )


def run_agent_loop(context):
    iteration_number = 0
    while iteration_number < MAX_ITERATIONS:
        # THINK: LLM decides what to do next
        response = get_response(context)

        print(f'[THINK]: Model decided to return these items: {[type(item).__name__ for item in response.output]}')

        # Add the model output (messages and function calls) to the context
        context += response.output

        # The model may return several function calls in one response: handle them all
        for item in response.output:
            if item.type == "function_call":
                # ACT: execute the tool
                print(f'[ACT]: Calling "{item.name}" with arguments {item.arguments}')
                func = TOOL_NAME_TO_FUNC.get(item.name)
                if func is None:
                    tool_result = f'Error: unknown tool "{item.name}"'
                else:
                    try:
                        arguments = json.loads(item.arguments) if item.arguments else {}
                        tool_result = func(**arguments)
                    except Exception as error:
                        tool_result = f"Error: {error}"

                # OBSERVE: add the result to the history
                context.append({
                    "type": "function_call_output",
                    "call_id": item.call_id,
                    "output": str(tool_result),
                })
                print(f'[OBSERVE]: Result {tool_result}')

            if item.type == "message":
                # END: end the loop and return final response
                return item.content[0].text, context

        iteration_number += 1

    return "Agent didn't finish in time", context


def main():
    context = []  # conversation history, kept across user messages

    while True:
        try:
            input_message = input("[USER]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if input_message.lower() in ("q", "quit", "exit"):
            break
        if not input_message:
            continue

        context.append({"role": "user", "content": input_message})

        print("[ENTERING AGENT LOOP]")
        response, context = run_agent_loop(context)
        print("[EXITING AGENT LOOP]")
        print(f"[ASSISTANT]: {response}")


if __name__ == "__main__":
    main()
