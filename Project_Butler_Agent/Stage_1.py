import os
from dotenv import load_dotenv
from openai import OpenAI

# Load credentials from the .env file (never hardcode keys)
load_dotenv()

# If using OpenAI directly, set OPENAI_API_KEY and leave the base URL unset.
#API_KEY = os.getenv("LITELLM_API_KEY") or os.getenv("OPENAI_API_KEY")
API_KEY = os.getenv("OPENROUTER_API_KEY") or None
BASE_URL = os.getenv("OPENROUTER_BASE_URL") or None
MODEL = os.getenv("MODEL", "gpt-4o-mini")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

SYSTEM_PROMPT = (
    "You are a helpful assistant. Answer clearly and concisely. "
    "You currently have no tools, so you cannot access real-time data "
    "such as the weather; say so politely and suggest alternatives. "
)


def get_response(context):
    """THINK step: send the conversation context to the LLM."""
    return client.responses.create(
        model=MODEL,
        instructions=SYSTEM_PROMPT,
        input=context,
    )


def display_response(response):
    """Print text messages from response.output (no tools yet)."""
    for item in response.output:
        if item.type == "message":
            for part in item.content:
                if part.type == "output_text":
                    print(f"[ASSISTANT]: {part.text}")


def main():
    context = []  # conversation history

    while True:
        try:
            user_message = input("[USER]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if user_message.lower() in ("exit", "quit"):
            break
        if not user_message:
            continue

        context.append({"role": "user", "content": user_message})

        try:
            response = get_response(context)
        except Exception as error:
            print(f"[ERROR]: {error}")
            context.pop()  # drop the failed message so the history stays valid
            continue

        assistant_text = display_response(response)
        context.append({"role": "assistant", "content": assistant_text})


if __name__ == "__main__":
    main()
