"""Beginner Python quiz. Ask one question at a time until the user quits."""

from questions import QUESTIONS

QUIT_WORDS = {"q", "quit", "exit"}


def ask(question):
    """Show one question and return True for a correct answer, False otherwise, or None to quit."""
    print()
    print(question["prompt"])
    for letter, text in question["choices"].items():
        print(f"  {letter}) {text}")
    print("Type a, b, c, or d. Type quit to exit.")

    while True:
        raw = input("> ").strip().lower()
        if raw in QUIT_WORDS:
            return None
        if raw in question["choices"]:
            break
        print("Please choose a, b, c, or d, or type quit.")

    if raw == question["answer"]:
        print("Correct.")
        print(question["feedback"])
        return True

    right = question["answer"]
    print(f"Not quite. The answer is {right}) {question['choices'][right]}.")
    print(question["feedback"])
    return False


def main():
    print("Python beginner quiz")
    print("Answer each question with a, b, c, or d.")
    print("Type quit whenever you want to stop.")

    correct = 0
    asked = 0
    index = 0

    while True:
        result = ask(QUESTIONS[index])
        if result is None:
            break
        asked += 1
        if result:
            correct += 1
        print(f"Score: {correct} correct out of {asked}.")
        index = (index + 1) % len(QUESTIONS)

    print()
    if asked == 0:
        print("You left before answering. See you next time.")
    else:
        print(f"You finished with {correct} correct out of {asked}.")


if __name__ == "__main__":
    main()
