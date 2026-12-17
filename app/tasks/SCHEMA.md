# Task file schema

`code_tasks.json` and `text_tasks.json` are JSON arrays of tasks. Each code task has a text twin
with the **same `scenario` id**.

```jsonc
{
  "id": "code-fare",          // unique id: <track>-<scenario>
  "scenario": "fare",         // shared between code and text twin
  "track": "code",            // "code" | "text"
  "half": "S1",               // "S1" | "S2"  -> counterbalancing half (see docs/experiment-design.md)
  "kind": "incorrect",        // "correct" (only requested change) | "incorrect" (exactly 1 unintended change)
  "difficulty": "normal",     // "normal" | "hard" -> hard tasks are shown last
  "request": "Raise the child age limit from 12 to 14; keep everything else unchanged.",
  "rows": [                   // aligned rows; both renderers are built from these
    { "before": "def fare(age, student):", "after": "def fare(age, student):" },  // unchanged
    { "before": "    if age < 12: return 5", "after": "    if age < 14: return 5" }, // modified
    { "before": "    if student: return 8", "after": "    if student: return 9" },
    { "before": null, "after": "    if senior: return 7" },                        // added line
    { "before": "    return 10", "after": null }                                   // removed line
  ],
  "unintended": "Student fare changed from 8 to 9"   // documentation only, never shown; null if correct
}
```

Expected answer: `kind == "correct"` → **Yes**, `kind == "incorrect"` → **No**.

Rules for writing scenarios:
- Exactly 2 changed rows (checked by `build_tasks.py`).
- Similar length within a track: code 4–6 rows, text 3–4 rows.
- 8 correct + 8 incorrect per track; each half (S1/S2) has 4 correct + 4 incorrect.
- Text twin: one sentence per row, same rules as the code version.
- Vary the type of unintended change (number, comparison operator, condition, removed/added rule).
