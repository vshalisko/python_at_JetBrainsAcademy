"""Shared beginner-Python question bank for the CLI and the API."""

QUESTIONS = [
    {
        "prompt": "What does the print() function do?",
        "choices": {
            "a": "Saves a value in a variable",
            "b": "Displays a value on the screen",
            "c": "Deletes a file",
            "d": "Stops the program",
        },
        "answer": "b",
        "feedback": "print() sends text or values to the screen. It does not store or delete anything.",
    },
    {
        "prompt": "Which of these is a valid variable name in Python?",
        "choices": {
            "a": "2count",
            "b": "user-name",
            "c": "user_name",
            "d": "class",
        },
        "answer": "c",
        "feedback": "user_name is fine. Names cannot start with a digit, cannot contain hyphens, and class is a reserved word.",
    },
    {
        "prompt": "What is the result of len(\"cat\")?",
        "choices": {
            "a": "2",
            "b": "3",
            "c": "\"cat\"",
            "d": "An error",
        },
        "answer": "b",
        "feedback": "len() returns how many items are in a sequence. The string \"cat\" has three characters.",
    },
    {
        "prompt": "Which line starts a comment in Python?",
        "choices": {
            "a": "// this is a comment",
            "b": "/* this is a comment */",
            "c": "# this is a comment",
            "d": "-- this is a comment",
        },
        "answer": "c",
        "feedback": "Python comments start with #. The other forms belong to different languages.",
    },
    {
        "prompt": "What type of value is [1, 2, 3]?",
        "choices": {
            "a": "A tuple",
            "b": "A dictionary",
            "c": "A string",
            "d": "A list",
        },
        "answer": "d",
        "feedback": "Square brackets create a list. Parentheses create a tuple, and curly braces create a dictionary.",
    },
]


def question_count():
    return len(QUESTIONS)


def get_question(question_id):
    """Return the stored question for a 1-based id, or None."""
    index = question_id - 1
    if index < 0 or index >= len(QUESTIONS):
        return None
    return QUESTIONS[index]


def public_question(question_id):
    """Question payload safe to send before the learner answers."""
    question = get_question(question_id)
    if question is None:
        return None
    return {
        "id": question_id,
        "prompt": question["prompt"],
        "choices": [
            {"id": letter, "text": text} for letter, text in question["choices"].items()
        ],
    }


def next_question_id(question_id):
    """Id of the following question, wrapping to 1 after the last."""
    if question_id >= len(QUESTIONS):
        return 1
    return question_id + 1


def check_answer(question_id, choice):
    """Grade one choice. Returns None if the question or choice does not exist."""
    question = get_question(question_id)
    if question is None:
        return None
    normalized = choice.strip().lower()
    if normalized not in question["choices"]:
        return None
    correct_choice = question["answer"]
    return {
        "question_id": question_id,
        "choice": normalized,
        "correct": normalized == correct_choice,
        "correct_choice": correct_choice,
        "correct_text": question["choices"][correct_choice],
        "feedback": question["feedback"],
    }
