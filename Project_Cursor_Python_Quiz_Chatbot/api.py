"""REST API for the beginner Python quiz."""

from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from questions import check_answer, next_question_id, public_question, question_count

app = FastAPI(
    title="Python beginner quiz",
    description="List quiz questions, grade a single choice, and keep a score for one sitting.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

sessions = {}


class WelcomeMessage(BaseModel):
    message: str


class AnswerBody(BaseModel):
    question_id: int = Field(..., ge=1, examples=[1])
    choice: str = Field(..., min_length=1, max_length=1, examples=["b"])


class GradeResult(BaseModel):
    question_id: int
    choice: str
    correct: bool
    correct_choice: str
    correct_text: str
    feedback: str


class ChoiceOut(BaseModel):
    id: str
    text: str


class QuestionOut(BaseModel):
    id: int
    prompt: str
    choices: list[ChoiceOut]


class QuizInfo(BaseModel):
    title: str
    instructions: str
    question_count: int
    choices: list[str]


class SessionOut(BaseModel):
    id: str
    correct: int
    answered: int
    next_question_id: int
    answers: list[GradeResult]


class SessionAnswerOut(BaseModel):
    result: GradeResult
    session: SessionOut


def _grade_or_404(question_id, choice):
    if public_question(question_id) is None:
        raise HTTPException(status_code=404, detail="Question not found.")
    result = check_answer(question_id, choice)
    if result is None:
        raise HTTPException(status_code=400, detail="Choose a, b, c, or d.")
    return result


def _session_or_404(session_id):
    session = sessions.get(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    return session


def _session_out(session):
    return {
        "id": session["id"],
        "correct": session["correct"],
        "answered": session["answered"],
        "next_question_id": session["next_question_id"],
        "answers": session["answers"],
    }


@app.get("/", response_model=WelcomeMessage)
def welcome():
    """Greeting for the API root."""
    return {"message": "Welcome to the Python Quiz API"}


@app.get("/quiz", response_model=QuizInfo)
def get_quiz():
    """Quiz title, instructions, and how many questions exist."""
    return {
        "title": "Python beginner quiz",
        "instructions": "Answer each question with a, b, c, or d.",
        "question_count": question_count(),
        "choices": ["a", "b", "c", "d"],
    }


@app.get("/questions", response_model=list[QuestionOut])
def list_questions():
    """Every question in quiz order, without the correct answer."""
    return [public_question(question_id) for question_id in range(1, question_count() + 1)]


@app.get("/questions/{question_id}", response_model=QuestionOut)
def get_one_question(question_id: int):
    """One question, without the correct answer."""
    question = public_question(question_id)
    if question is None:
        raise HTTPException(status_code=404, detail="Question not found.")
    return question


@app.post("/answers", response_model=GradeResult)
def grade_answer(body: AnswerBody):
    """Grade one choice. Does not store a score."""
    return _grade_or_404(body.question_id, body.choice)


@app.post("/sessions", response_model=SessionOut, status_code=201)
def create_session():
    """Start a sitting. The score stays in memory until the process restarts."""
    session = {
        "id": uuid4().hex,
        "correct": 0,
        "answered": 0,
        "next_question_id": 1,
        "answers": [],
    }
    sessions[session["id"]] = session
    return _session_out(session)


@app.get("/sessions/{session_id}", response_model=SessionOut)
def get_session(session_id: str):
    """Current score and the answers already given in this sitting."""
    return _session_out(_session_or_404(session_id))


@app.post("/sessions/{session_id}/answers", response_model=SessionAnswerOut)
def answer_in_session(session_id: str, body: AnswerBody):
    """Grade a choice and add it to the sitting's score."""
    session = _session_or_404(session_id)
    result = _grade_or_404(body.question_id, body.choice)
    session["answered"] += 1
    if result["correct"]:
        session["correct"] += 1
    session["answers"].append(result)
    session["next_question_id"] = next_question_id(body.question_id)
    return {"result": result, "session": _session_out(session)}


@app.delete("/sessions/{session_id}", status_code=204)
def delete_session(session_id: str):
    """End a sitting. This is the API equivalent of typing quit."""
    _session_or_404(session_id)
    del sessions[session_id]
