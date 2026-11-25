// Experiment flow: welcome (participant number) -> background -> practice -> measured tasks -> done.
// "Finish test" ends the test at any point during the tasks.

const state = {
  number: null,        // participant number typed on the welcome page
  participant: null,   // { participant_id, participant_number, track, list }
  tasks: [],           // measured tasks with an assigned layout, in presentation order
  index: 0,
  shownAt: 0,
  practice: true,
};

const $ = sel => document.querySelector(sel);

function show(id) {
  document.querySelectorAll(".screen").forEach(s => s.classList.remove("active"));
  $(`#screen-${id}`).classList.add("active");
}

function shuffle(a) {
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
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

function renderTask(task, layout) {
  $("#task-request").textContent = task.request;
  $("#task-diff").innerHTML = renderDiff(task, layout);
  $("#practice-feedback").hidden = true;
  $("#finish-confirm").hidden = true;
  $("#task-progress").textContent = state.practice
    ? "Practice task"
    : `Task ${state.index + 1} of ${state.tasks.length}`;
  // TODO(app): start timing only after the diff is painted (requestAnimationFrame)
  state.shownAt = performance.now();
}

// --- welcome: participant number + consent ---
function readNumber() {
  const n = Number($("#participant-number").value);
  return Number.isInteger(n) && n >= 1 ? n : null;
}
function updateStart() {
  $("#btn-start").disabled = !($("#consent").checked && readNumber() !== null);
}
$("#participant-number").addEventListener("input", updateStart);
$("#consent").addEventListener("change", updateStart);
$("#btn-start").addEventListener("click", () => {
  state.number = readNumber();
  show("background");
});

// --- background form ---
$("#background-form").addEventListener("submit", async e => {
  e.preventDefault();
  const body = Object.fromEntries(new FormData(e.target));
  body.is_pilot = new URLSearchParams(location.search).has("pilot");
  body.participant_number = state.number;
  state.participant = await (await fetch("/api/participants", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  })).json();
  // TODO(app): save state in sessionStorage so a refresh resumes instead of restarting

  const { track, list } = state.participant;
  const tasks = await (await fetch(`/api/tasks/${track}`)).json();
  // Normal tasks first in random order, then the hard ones (difficulty: "hard") in random order.
  const withLayout = assignLayouts(tasks, list);
  state.tasks = [
    ...shuffle(withLayout.filter(t => t.difficulty !== "hard")),
    ...shuffle(withLayout.filter(t => t.difficulty === "hard")),
  ];
  // TODO(app): decide whether to constrain the shuffle (e.g. max 3 same layout in a row)

  state.practiceTask = await (await fetch(`/api/practice/${track}`)).json();
  // TODO(app): practice in BOTH layouts (one each), so both formats are introduced neutrally
  show("task");
  renderTask(state.practiceTask, "unified");
});

// --- answers ---
document.querySelectorAll("[data-answer]").forEach(btn => btn.addEventListener("click", async () => {
  const timeMs = Math.round(performance.now() - state.shownAt);
  const answer = btn.dataset.answer;

  if (state.practice) {
    const ok = (answer === "yes") === (state.practiceTask.kind === "correct");
    const fb = $("#practice-feedback");
    fb.textContent = ok ? "Correct." : "Not quite — read the request again and compare it with the change.";
    fb.hidden = false;
    // TODO(app): add a "Continue" button instead of a fixed delay
    setTimeout(() => { state.practice = false; show("ready"); }, 1500);
    return;
  }

  const task = state.tasks[state.index];
  const correct = (answer === "yes") === (task.kind === "correct");
  // No feedback during measured tasks.
  await fetch("/api/responses", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      participant_id: state.participant.participant_id,
      participant_number: state.participant.participant_number,
      track: state.participant.track,
      list: state.participant.list,
      task_id: task.id, scenario: task.scenario, kind: task.kind, half: task.half,
      layout: task.layout, position: state.index + 1,
      answer, correct: correct ? 1 : 0, time_ms: timeMs,
    }),
  });
  // TODO(app): retry / queue if the request fails, so no response is lost

  state.index++;
  if (state.index < state.tasks.length) {
    renderTask(state.tasks[state.index], state.tasks[state.index].layout);
  } else {
    finish("completed");
  }
}));

// --- end of the test: after the last task, or via "Finish test" ---
async function finish(status) {
  $("#finish-confirm").hidden = true;
  await fetch("/api/finish", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      participant_id: state.participant.participant_id,
      participant_number: state.participant.participant_number,
      status,                                   // "completed" | "ended_early"
      answered: state.practice ? 0 : state.index,
      total: state.tasks.length,
    }),
  });
  $("#done-number").textContent = state.participant.participant_number;
  $("#done-id").textContent = state.participant.participant_id;
  show("done");
}

$("#btn-finish").addEventListener("click", () => { $("#finish-confirm").hidden = false; });
$("#btn-finish-no").addEventListener("click", () => { $("#finish-confirm").hidden = true; });
$("#btn-finish-yes").addEventListener("click", () => finish("ended_early"));

$("#btn-begin").addEventListener("click", () => {
  show("task");
  renderTask(state.tasks[0], state.tasks[0].layout);
});
