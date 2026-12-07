# Python beginner quiz

A five-question, single-choice quiz about beginner Python. The same questions run in the terminal and over HTTP.

The terminal program asks one question at a time, checks `a`, `b`, `c`, or `d`, explains the result, keeps a score, and repeats until you quit. The API exposes that flow for a future frontend: load the questions, grade a choice, and optionally keep the score on the server for one sitting.

Question reads never include the correct answer or the explanation. Those come back only after a choice is submitted.

## Run the terminal quiz

```powershell
py -3 quiz.py
```

Type `quit`, `q`, or `exit` at any prompt to stop.

## Run the API

```powershell
py -3 -m pip install -r requirements.txt
py -3 -m uvicorn api:app --reload
```

The server listens on `http://127.0.0.1:8000`. Interactive docs are at `http://127.0.0.1:8000/docs`.

Browsers on other origins can call the API. Sessions live in memory for this process only. Restarting the server clears them.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Welcome message |
| `GET` | `/quiz` | Title, instructions, question count, and the letters `a`–`d` |
| `GET` | `/questions` | All questions in quiz order, without answers |
| `GET` | `/questions/{question_id}` | One question, without the answer |
| `POST` | `/answers` | Grade one choice and return feedback. Does not store a score |
| `POST` | `/sessions` | Start a sitting and return a session id |
| `GET` | `/sessions/{session_id}` | Score so far and every graded answer in that sitting |
| `POST` | `/sessions/{session_id}/answers` | Grade a choice and add it to the sitting |
| `DELETE` | `/sessions/{session_id}` | End the sitting |

Question ids are `1` through `5`, in the same order as the terminal quiz. After an answer, `next_question_id` is the following question, wrapping from `5` back to `1`.

### Welcome

`GET /` returns:

```json
{"message": "Welcome to the Python Quiz API"}
```

### Quiz info

`GET /quiz`

```json
{
  "title": "Python beginner quiz",
  "instructions": "Answer each question with a, b, c, or d.",
  "question_count": 5,
  "choices": ["a", "b", "c", "d"]
}
```

### Questions

`GET /questions` returns a list. `GET /questions/1` returns one object:

```json
{
  "id": 1,
  "prompt": "What does the print() function do?",
  "choices": [
    {"id": "a", "text": "Saves a value in a variable"},
    {"id": "b", "text": "Displays a value on the screen"},
    {"id": "c", "text": "Deletes a file"},
    {"id": "d", "text": "Stops the program"}
  ]
}
```

An unknown id returns `404` with `{"detail": "Question not found."}`.

### Grade one answer

`POST /answers`

```json
{"question_id": 1, "choice": "b"}
```

```json
{
  "question_id": 1,
  "choice": "b",
  "correct": true,
  "correct_choice": "b",
  "correct_text": "Displays a value on the screen",
  "feedback": "print() sends text or values to the screen. It does not store or delete anything."
}
```

`choice` is one letter. A letter that is not on that question returns `400`. A missing question returns `404`. A body that is not a single letter returns `422`.

### Sitting with a score

`POST /sessions` creates a sitting and returns `201`:

```json
{
  "id": "generated-session-id",
  "correct": 0,
  "answered": 0,
  "next_question_id": 1,
  "answers": []
}
```

`POST /sessions/{session_id}/answers` uses the same body as `POST /answers`. The response includes the grade plus the updated sitting. Each call counts, including a repeated question, matching the terminal loop.

```json
{
  "result": {
    "question_id": 1,
    "choice": "b",
    "correct": true,
    "correct_choice": "b",
    "correct_text": "Displays a value on the screen",
    "feedback": "print() sends text or values to the screen. It does not store or delete anything."
  },
  "session": {
    "id": "generated-session-id",
    "correct": 1,
    "answered": 1,
    "next_question_id": 2,
    "answers": [
      {
        "question_id": 1,
        "choice": "b",
        "correct": true,
        "correct_choice": "b",
        "correct_text": "Displays a value on the screen",
        "feedback": "print() sends text or values to the screen. It does not store or delete anything."
      }
    ]
  }
}
```

`answers` holds each grade already recorded in that sitting. `GET /sessions/{session_id}` returns that same sitting object. An unknown session id returns `404`.

`DELETE /sessions/{session_id}` ends the sitting and returns `204` with an empty body.
