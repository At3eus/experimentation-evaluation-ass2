// Diff renderers. Both layouts MUST use the same fonts, colors and spacing,
// so that the only difference between treatments is the arrangement.
//
// Input: task.rows = [{ before: string|null, after: string|null }, ...]
//   before === after      -> unchanged line
//   before !== after      -> modified line (shown as removed + added)
//   before === null       -> added line
//   after  === null       -> removed line

function escapeHtml(s) {
  return s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}

// Treatment A: one column, "-" removed lines followed by "+" added lines.
function renderUnified(rows) {
  const lines = [];
  for (const { before, after } of rows) {
    if (before !== null && before === after) {
      lines.push(`<div class="line same"><span class="sign"> </span>${escapeHtml(before)}</div>`);
      continue;
    }
    if (before !== null) lines.push(`<div class="line del"><span class="sign">-</span>${escapeHtml(before)}</div>`);
    if (after !== null) lines.push(`<div class="line add"><span class="sign">+</span>${escapeHtml(after)}</div>`);
  }
  // TODO(app): group consecutive modified rows like GitHub does (all "-" lines, then all "+" lines)?
  //            Decide as a team and keep it identical across all tasks.
  return `<div class="diff unified">${lines.join("")}</div>`;
}

// Treatment B: two columns, BEFORE on the left and AFTER on the right, with line numbers.
function renderSideBySide(rows) {
  let nBefore = 0, nAfter = 0;
  const cells = rows.map(({ before, after }) => {
    const changed = before !== after;
    const left = before === null
      ? `<div class="cell empty"></div>`
      : `<div class="cell ${changed ? "del" : "same"}"><span class="num">${++nBefore}</span>${escapeHtml(before)}</div>`;
    const right = after === null
      ? `<div class="cell empty"></div>`
      : `<div class="cell ${changed ? "add" : "same"}"><span class="num">${++nAfter}</span>${escapeHtml(after)}</div>`;
    return left + right;
  });
  return `<div class="diff side-by-side">
    <div class="head">Before</div><div class="head">After</div>
    ${cells.join("")}
  </div>`;
}

function renderDiff(task, layout) {
  return layout === "unified" ? renderUnified(task.rows) : renderSideBySide(task.rows);
}
