// Offline version of the study (built by app/offline/build.py): the HTML file works without the server.
// This script runs before app.js and replaces the server with a copy in the browser: window.fetch answers the
// same /api/... requests as server.py, with the same rules, and writes the same CSV columns. app.js is unchanged.
// At the end the participant's CSV file is downloaded, e.g. code-031-1a2b3c4d.csv, to be sent back to us.
// The file has NO answer key: kind, expected_answer and correct stay empty; app/offline/score.py fills them in.
//
// Open the file with "?test" or "#test" at the end of the address for a test run that saves nothing.

(() => {
  const NUMBER = __NUMBER__;   // fixed participant number of this file
  const FIELDS = __FIELDS__;   // CSV columns, copied from server.py
  // { code: [...], text: [...], practice: {...} }. Measured tasks come without kind/unintended (no answer key);
  // practice tasks keep kind, because practice shows whether the answer was right.
  const DATA = __DATA__;
  const STORE = `change-review-study-${NUMBER}`;   // localStorage key of a finished session
  const TEST = new URLSearchParams(location.search).has("test") || location.hash === "#test";
  let rows = null;      // the participant's rows, one per task of the track (like the server's file)
  let fileName = null;  // e.g. code-031-1a2b3c4d.csv
  let result = null;    // { name, csv } once the session is completed

  const $ = sel => document.querySelector(sel);
  const now = () => new Date().toISOString().replace("Z", "+00:00");   // same format as the server's timestamps
  const hex8 = () => Array.from(crypto.getRandomValues(new Uint8Array(4)), b => b.toString(16).padStart(2, "0")).join("");
  const reply = (body, status = 200) =>
    Promise.resolve(new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } }));

  // Same rules as server.py: odd number -> list A; list A: S1 unified, S2 side-by-side; list B: the reverse.
  const listFor = number => (number % 2 === 1 ? "A" : "B");
  const layoutFor = (list, half) => ((half === "S1") === (list === "A") ? "unified" : "side-by-side");

  function createParticipant(body) {
    const track = body.reads_code === "yes" ? "code" : "text";
    const isPilot = Boolean(body.is_pilot);
    const participant = {
      participant_id: hex8(), participant_number: NUMBER, track, list: listFor(NUMBER),
      reads_code: body.reads_code ?? "", programming_years: body.programming_years ?? "",
      diff_familiarity: body.diff_familiarity ?? "", questionnaire_ms: body.questionnaire_ms ?? "",
      is_pilot: isPilot ? "1" : "0", started_at: now(),
    };
    const tasks = DATA[track];
    rows = tasks.map(t => ({
      ...participant,
      task_id: t.id, scenario: t.scenario, half: t.half, difficulty: t.difficulty ?? "normal",
      layout: layoutFor(participant.list, t.half),
      kind: "", expected_answer: "",   // filled in by score.py
      status: "unfinished", answered: 0, total: tasks.length,
    }));
    fileName = `${isPilot ? "pilot-" : ""}${track}-${String(NUMBER).padStart(3, "0")}-${participant.participant_id}.csv`;
    const { participant_id, participant_number, list } = participant;
    return { participant_id, participant_number, track, list };
  }

  function saveResponse(body) {
    const row = rows && rows.find(r => r.task_id === body.task_id);
    if (!row) return [{ error: "unknown task" }, 404];
    if (row.answer) return [{ ok: true, duplicate: true }, 200];
    Object.assign(row, {
      layout: body.layout, position: body.position ?? "", answer: body.answer,
      correct: "", time_ms: body.time_ms ?? "", answered_at: now(),   // correct: filled in by score.py
    });
    const answered = rows.filter(r => r.answer).length;
    rows.forEach(r => { r.answered = answered; });
    return [{ ok: true }, 200];
  }

  function finishSession(body) {
    if (!rows) return [{ error: "unknown participant" }, 404];
    const session = { practice_ms: body.practice_ms ?? "", tasks_ms: body.tasks_ms ?? "", total_ms: body.total_ms ?? "",
                      status: "completed", finished_at: now() };
    rows.forEach(r => Object.assign(r, session));
    result = { name: fileName, csv: toCsv(rows), number: NUMBER, id: rows[0].participant_id };
    try { localStorage.setItem(STORE, JSON.stringify(result)); } catch (err) { /* private mode: download only */ }
    download();
    return [{ ok: true }, 200];
  }

  // Like Python's csv.DictWriter: quote a value only if it contains a comma, a quote or a line break; CRLF lines.
  function toCsv(rs) {
    const cell = v => {
      const s = v === undefined || v === null ? "" : String(v);
      return /[",\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
    };
    return [FIELDS, ...rs.map(r => FIELDS.map(f => r[f]))].map(line => line.map(cell).join(",")).join("\r\n") + "\r\n";
  }

  function download() {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([result.csv], { type: "text/csv" }));
    a.download = result.name;
    document.body.appendChild(a);
    a.click();
    a.remove();
  }

  window.fetch = async (url, options = {}) => {
    const body = options.body ? JSON.parse(options.body) : {};
    const track = /^\/api\/(tasks|practice)\/(code|text)$/.exec(url);
    if (track && track[1] === "tasks") {
      return reply(DATA[track[2]]);   // already without the answer key (removed by build.py)
    }
    if (track) return reply(DATA.practice[track[2]]);
    if (url === "/api/participants") return reply(createParticipant(body));
    if (url === "/api/responses") return reply(...saveResponse(body));
    if (url === "/api/finish") return reply(...finishSession(body));
    return reply({ error: "not found" }, 404);
  };

  // --- page changes: fixed number, instructions for sending the file back, download button at the end ---
  const number = $("#participant-number");
  number.value = TEST ? (NUMBER % 2 === 1 ? "test1" : "test2") : String(NUMBER);
  number.readOnly = true;
  number.nextElementSibling.textContent = "Your number is already filled in.";
  const note = document.createElement("p");
  note.innerHTML = "Please use a laptop or desktop computer. At the end, a results file (<code>.csv</code>) is "
    + "downloaded to your computer. Please send this file to the person who gave you this page.";
  $("#screen-welcome .field").before(note);

  const again = document.createElement("button");
  again.textContent = "Download the file again";
  again.hidden = true;
  again.addEventListener("click", download);
  $("#screen-done .muted").before(again);

  function showResult() {
    $("#done-saved").innerHTML = `One last step: the file <code>${result.name}</code> has been downloaded to your `
      + "computer (usually into the Downloads folder). Please send this file to the person who gave you this page.";
    $("#done-number").textContent = result.number;
    $("#done-id").textContent = result.id;
    again.hidden = false;
  }
  // app.js writes its own text on the done screen; replace it once the screen is shown.
  new MutationObserver(() => { if (result && $("#screen-done").classList.contains("active")) showResult(); })
    .observe($("#screen-done"), { attributes: true, attributeFilter: ["class"] });

  // Already finished in this browser: show the done screen again instead of a second session.
  if (!TEST) {
    try { result = JSON.parse(localStorage.getItem(STORE)); } catch (err) { result = null; }
    if (result) document.addEventListener("DOMContentLoaded", () => show("done"));   // show() is in app.js
  }
})();
