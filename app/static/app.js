// Experiment flow: welcome (participant number) -> background -> 2 practice tasks -> 16 measured tasks -> done.
// "Finish test" ends the test at any point during the tasks.
// The answer key stays on the server: measured tasks arrive without `kind`, and the server scores each answer.

const state = {
  number: null,        // participant number typed on the welcome page
  participant: null,   // { participant_id, participant_number, track, list }
  practiceTasks: [],   // practice tasks with an assigned layout (one per layout)
  tasks: [],           // measured tasks with an assigned layout, in presentation order
  index: 0,            // index into practiceTasks while practising, into tasks afterwards
  practice: true,
  shownAt: null,       // time the current diff became visible
  busy: false,         // an answer is being saved
  // performance.now() timestamps for the timers saved with the session
  t: { start: null, questionnaire: null, practice: null, practiceEnd: null, tasks: null },
};

const ms = since => (since === null ? "" : Math.round(performance.now() - since));

const $ = sel => document.querySelector(sel);
const LAYOUTS = ["unified", "side-by-side"];

function show(id) {
  document.querySelectorAll(".screen").forEach(s => s.classList.remove("active"));
  $(`#screen-${id}`).classList.add("active");
  window.scrollTo(0, 0);
}

function shuffle(a) {
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

async function post(url, body, retries = 3) {
  for (let attempt = 1; ; attempt++) {
    try {
      const res = await fetch(url, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
      });
      return res;
    } catch (err) {
      if (attempt >= retries) throw err;
      await new Promise(r => setTimeout(r, 1000 * attempt));
    }
  }
}

// Counterbalancing (see docs/experiment-design.md):
//   list A: half S1 -> unified,      S2 -> side-by-side
//   list B: half S1 -> side-by-side, S2 -> unified
function assignLayouts(tasks, list) {
  return tasks.map(t => {
    const s1Unified = list === "A";
    const layout = (t.half === "S1") === s1Unified ? "unified" : "side-by-side";
    return { ...t, layout };
  });
}

function setAnswerButtons(enabled) {
  document.querySelectorAll("[data-answer]").forEach(b => { b.disabled = !enabled; });
}

function renderTask(task) {
  $("#task-request").textContent = task.request;
  $("#task-diff").innerHTML = renderDiff(task, task.layout);
  $("#practice-feedback").hidden = true;
  $("#btn-practice-next").hidden = true;
  $("#finish-confirm").hidden = true;
  $("#task-progress").textContent = state.practice
    ? `Practice task ${state.index + 1} of ${state.practiceTasks.length}`
    : `Task ${state.index + 1} of ${state.tasks.length}`;
  setAnswerButtons(true);
  // Start timing once the diff has been painted: the second animation frame runs after the paint.
  state.shownAt = null;
  requestAnimationFrame(() => requestAnimationFrame(() => { state.shownAt = performance.now(); }));
}

// --- welcome: participant number + consent ---
function readNumber() {
  const n = Number($("#participant-number").value);
  return Number.isInteger(n) && n >= 1 ? n : null;
}
function updateStart() {
  $("#btn-start").disabled = !($("#consent").checked && readNumber() !== null);
}
$("#participant-number").addEventListener("input", () => { $("#number-error").hidden = true; updateStart(); });
$("#consent").addEventListener("change", updateStart);
$("#btn-start").addEventListener("click", () => {
  state.number = readNumber();
  if (state.t.start === null) state.t.start = performance.now();   // overall timer starts here
  state.t.questionnaire = performance.now();
  show("background");
});

function backToWelcome(message) {
  $("#number-error").textContent = message;
  $("#number-error").hidden = false;
  show("welcome");
}

// --- background form ---
$("#background-form").addEventListener("submit", async e => {
  e.preventDefault();
  const body = Object.fromEntries(new FormData(e.target));
  body.is_pilot = new URLSearchParams(location.search).has("pilot");
  body.participant_number = state.number;
  body.questionnaire_ms = ms(state.t.questionnaire);

  const res = await post("/api/participants", body);
  if (res.status === 409) {
    backToWelcome(`Participant number ${state.number} has already been used. Please ask the person running the study for your number.`);
    return;
  }
  if (!res.ok) {
    backToWelcome("Something went wrong. Please check the participant number and try again.");
    return;
  }
  state.participant = await res.json();

  const { track, list } = state.participant;
  const tasks = await (await fetch(`/api/tasks/${track}`)).json();
  // Normal tasks first in random order, then the hard ones (difficulty: "hard") in random order.
  const withLayout = assignLayouts(tasks, list);
  state.tasks = [
    ...shuffle(withLayout.filter(t => t.difficulty !== "hard")),
    ...shuffle(withLayout.filter(t => t.difficulty === "hard")),
  ];

  // Practice: one task in each layout. List A starts with unified, list B with side-by-side.
  const practice = await (await fetch(`/api/practice/${track}`)).json();
  const order = list === "A" ? LAYOUTS : [...LAYOUTS].reverse();
  state.practiceTasks = practice.map((t, i) => ({ ...t, layout: order[i % 2] }));

  state.practice = true;
  state.index = 0;
  state.t.practice = performance.now();
  show("task");
  renderTask(state.practiceTasks[0]);
});

// --- answers ---
document.querySelectorAll("[data-answer]").forEach(btn => btn.addEventListener("click", async () => {
  if (state.busy || state.shownAt === null) return;
  const timeMs = Math.round(performance.now() - state.shownAt);
  const answer = btn.dataset.answer;

  if (state.practice) {
    // Practice only: show whether the answer was right, then wait for "Continue".
    const task = state.practiceTasks[state.index];
    const ok = (answer === "yes") === (task.kind === "correct");
    $("#practice-feedback").textContent = (ok ? "Correct. " : "Not quite. ") + task.feedback;
    $("#practice-feedback").hidden = false;
    $("#btn-practice-next").hidden = false;
    setAnswerButtons(false);
    return;
  }

  // Measured task: no feedback. The server scores the answer.
  state.busy = true;
  setAnswerButtons(false);
  const task = state.tasks[state.index];
  try {
    await post("/api/responses", {
      participant_id: state.participant.participant_id,
      task_id: task.id,
      layout: task.layout,
      position: state.index + 1,
      answer,
      time_ms: timeMs,
    });
  } catch (err) {
    state.busy = false;
    setAnswerButtons(true);
    alertBox("Your answer could not be saved. Check the internet connection and click your answer again.");
    return;
  }
  state.busy = false;

  state.index++;
  if (state.index < state.tasks.length) {
    renderTask(state.tasks[state.index]);
  } else {
    finish("completed");
  }
}));

function alertBox(message) {
  $("#practice-feedback").textContent = message;
  $("#practice-feedback").hidden = false;
}

$("#btn-practice-next").addEventListener("click", () => {
  state.index++;
  if (state.index < state.practiceTasks.length) {
    renderTask(state.practiceTasks[state.index]);
  } else {
    state.practice = false;
    state.index = 0;
    state.t.practiceEnd = performance.now();
    show("ready");
  }
});

$("#btn-begin").addEventListener("click", () => {
  state.t.tasks = performance.now();
  show("task");
  renderTask(state.tasks[0]);
});

// --- end of the test: after the last task, or via "Finish test" ---
async function finish(status) {
  $("#finish-confirm").hidden = true;
  try {
    await post("/api/finish", {
      participant_id: state.participant.participant_id,
      participant_number: state.participant.participant_number,
      status,                                   // "completed" | "ended_early"
      answered: state.practice ? 0 : state.index,
      total: state.tasks.length,
      // timers in ms: practice (both practice tasks incl. feedback), measured tasks, whole test from "Start"
      practice_ms: state.t.practice === null ? ""
        : Math.round((state.t.practiceEnd ?? performance.now()) - state.t.practice),
      tasks_ms: ms(state.t.tasks),
      total_ms: ms(state.t.start),
    });
  } catch (err) {
    // The answers are already saved; a missing session row shows up as an incomplete session.
  }
  $("#done-number").textContent = state.participant.participant_number;
  $("#done-id").textContent = state.participant.participant_id;
  show("done");
}

$("#btn-finish").addEventListener("click", () => { $("#finish-confirm").hidden = false; });
$("#btn-finish-no").addEventListener("click", () => { $("#finish-confirm").hidden = true; });
$("#btn-finish-yes").addEventListener("click", () => finish("ended_early"));
