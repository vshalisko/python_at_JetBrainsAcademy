const API_BASE = "http://127.0.0.1:8000";

const els = {
  status: document.querySelector("#status"),
  welcome: document.querySelector("#welcome"),
  title: document.querySelector("#title"),
  instructions: document.querySelector("#instructions"),
  intro: document.querySelector("#intro"),
  start: document.querySelector("#start"),
  panelStart: document.querySelector("#panel-start"),
  panelQuiz: document.querySelector("#panel-quiz"),
  panelDone: document.querySelector("#panel-done"),
  progress: document.querySelector("#progress"),
  score: document.querySelector("#score"),
  prompt: document.querySelector("#prompt"),
  choices: document.querySelector("#choices"),
  feedback: document.querySelector("#feedback"),
  next: document.querySelector("#next"),
  quit: document.querySelector("#quit"),
  doneTitle: document.querySelector("#done-title"),
  doneScore: document.querySelector("#done-score"),
  again: document.querySelector("#again"),
};

const state = {
  quiz: null,
  questions: new Map(),
  session: null,
  currentId: null,
  locked: false,
};

function show(panel) {
  els.panelStart.hidden = panel !== "start";
  els.panelQuiz.hidden = panel !== "quiz";
  els.panelDone.hidden = panel !== "done";
}

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers: {
        Accept: "application/json",
        ...(options.body ? { "Content-Type": "application/json" } : {}),
      },
    });
  } catch {
    throw new Error(`The quiz API is not reachable at ${API_BASE}.`);
  }

  if (response.status === 204) {
    return null;
  }

  const text = await response.text();
  let data = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = null;
    }
  }

  if (!response.ok) {
    const detail = data && data.detail;
    const message = typeof detail === "string" ? detail : `Request failed (${response.status}).`;
    throw new Error(message);
  }

  return data;
}

function scoreText(session) {
  return `Score: ${session.correct} correct out of ${session.answered}.`;
}

function renderQuestion(question) {
  state.currentId = question.id;
  state.locked = false;
  els.progress.textContent = `Question ${question.id} of ${state.quiz.question_count}`;
  els.score.textContent = scoreText(state.session);
  els.prompt.textContent = question.prompt;
  els.feedback.hidden = true;
  els.feedback.textContent = "";
  els.feedback.className = "feedback";
  els.next.hidden = true;
  els.choices.replaceChildren();

  for (const choice of question.choices) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "choice";
    button.dataset.choice = choice.id;

    const letter = document.createElement("span");
    letter.className = "letter";
    letter.textContent = choice.id;

    const label = document.createElement("span");
    label.textContent = choice.text;

    button.append(letter, label);
    button.addEventListener("click", () => {
      submitChoice(choice.id);
    });
    els.choices.append(button);
  }
}

async function submitChoice(choice) {
  if (state.locked) {
    return;
  }
  state.locked = true;
  els.status.textContent = "";
  for (const button of els.choices.querySelectorAll("button")) {
    button.disabled = true;
  }

  try {
    const payload = await request(`/sessions/${state.session.id}/answers`, {
      method: "POST",
      body: JSON.stringify({
        question_id: state.currentId,
        choice,
      }),
    });
    state.session = payload.session;
    const result = payload.result;
    els.score.textContent = scoreText(state.session);

    const selected = els.choices.querySelector(`[data-choice="${result.choice}"]`);
    const correct = els.choices.querySelector(`[data-choice="${result.correct_choice}"]`);
    if (result.correct) {
      selected.classList.add("is-correct");
      els.feedback.textContent = `Correct. ${result.feedback}`;
      els.feedback.classList.add("is-correct");
    } else {
      selected.classList.add("is-wrong");
      correct.classList.add("is-correct");
      els.feedback.textContent = `Not quite. The answer is ${result.correct_choice}) ${result.correct_text}. ${result.feedback}`;
      els.feedback.classList.add("is-wrong");
    }
    els.feedback.hidden = false;
    els.next.hidden = false;
    els.next.focus();
  } catch (error) {
    state.locked = false;
    for (const button of els.choices.querySelectorAll("button")) {
      button.disabled = false;
    }
    els.status.textContent = error.message;
  }
}

function showCurrent() {
  const question = state.questions.get(state.session.next_question_id);
  if (!question) {
    throw new Error("That question is not in the quiz.");
  }
  renderQuestion(question);
  show("quiz");
}

async function startQuiz() {
  els.status.textContent = "";
  els.start.disabled = true;
  els.again.disabled = true;
  try {
    state.session = await request("/sessions", { method: "POST" });
    showCurrent();
  } catch (error) {
    els.status.textContent = error.message;
  } finally {
    els.start.disabled = false;
    els.again.disabled = false;
  }
}

async function quitQuiz() {
  const session = state.session;
  els.quit.disabled = true;
  els.status.textContent = "";
  try {
    if (session) {
      await request(`/sessions/${session.id}`, { method: "DELETE" });
    }
    const answered = session ? session.answered : 0;
    const correct = session ? session.correct : 0;
    state.session = null;
    if (answered === 0) {
      els.doneTitle.textContent = "You left before answering.";
      els.doneScore.textContent = "See you next time.";
    } else {
      els.doneTitle.textContent = "You finished.";
      els.doneScore.textContent = `You finished with ${correct} correct out of ${answered}.`;
    }
    show("done");
  } catch (error) {
    els.status.textContent = error.message;
  } finally {
    els.quit.disabled = false;
  }
}

async function boot() {
  show("start");
  els.start.disabled = true;
  try {
    const [welcome, quiz, questions] = await Promise.all([
      request("/"),
      request("/quiz"),
      request("/questions"),
    ]);
    els.welcome.textContent = welcome.message;
    els.title.textContent = quiz.title;
    document.title = quiz.title;
    els.instructions.textContent = quiz.instructions;
    els.intro.textContent = `${quiz.question_count} single-choice questions. The score stays with this sitting until you quit.`;
    state.quiz = quiz;
    state.questions = new Map(questions.map((question) => [question.id, question]));
    els.start.disabled = false;
  } catch (error) {
    els.status.textContent = `${error.message} Start the API, then reload this page.`;
  }
}

els.start.addEventListener("click", () => {
  startQuiz();
});
els.again.addEventListener("click", () => {
  startQuiz();
});
els.next.addEventListener("click", () => {
  try {
    showCurrent();
  } catch (error) {
    els.status.textContent = error.message;
  }
});
els.quit.addEventListener("click", () => {
  quitQuiz();
});

boot();
