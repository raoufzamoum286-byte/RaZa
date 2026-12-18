const editor = document.getElementById("code-editor");
const gutter = document.getElementById("line-gutter");
const cursorPos = document.getElementById("cursor-pos");
const lineCount = document.getElementById("line-count");
const sampleSelect = document.getElementById("sample-select");
const analyzeBtn = document.getElementById("analyze-btn");
const clearBtn = document.getElementById("clear-btn");
const retryBtn = document.getElementById("retry-btn");
const statusBanner = document.getElementById("status-banner");
const statusText = document.getElementById("status-text");
const errorPanel = document.getElementById("error-panel");
const errorList = document.getElementById("error-list");
const phaseLex = document.getElementById("phase-lex");
const phaseSyn = document.getElementById("phase-syn");
const phaseSem = document.getElementById("phase-sem");
const tokensBody = document.getElementById("tokens-body");
const tokensEmpty = document.getElementById("tokens-empty");
const countTokens = document.getElementById("count-tokens");
const astOutput = document.getElementById("ast-output");
const syntaxEmpty = document.getElementById("syntax-empty");
const symbolsBody = document.getElementById("symbols-body");
const symbolsEmpty = document.getElementById("symbols-empty");
const countSymbols = document.getElementById("count-symbols");
const tabButtons = document.querySelectorAll(".tab-btn");
const tabPanels = document.querySelectorAll(".tab-panel");

let samplesMap = {};
let uiState = "idle";

function updateGutter() {
  const total = editor.value.split("\n").length;
  const nums = [];
  for (let i = 1; i <= total; i += 1) {
    nums.push(String(i));
  }
  gutter.textContent = nums.join("\n");
  lineCount.textContent = total === 1 ? "1 line" : `${total} lines`;
}

function updateCursor() {
  const before = editor.value.slice(0, editor.selectionStart);
  const lines = before.split("\n");
  const line = lines.length;
  const col = lines[lines.length - 1].length + 1;
  cursorPos.textContent = `line ${line}, col ${col}`;
}

function jumpToLine(targetLine) {
  const lines = editor.value.split("\n");
  const clamped = Math.max(1, Math.min(targetLine, lines.length));
  let start = 0;
  for (let i = 0; i < clamped - 1; i += 1) {
    start += lines[i].length + 1;
  }
  const end = start + lines[clamped - 1].length;
  editor.focus();
  editor.setSelectionRange(start, end);
  updateCursor();
}

function setPhasePill(el, name, status) {
  el.textContent = `${name}: ${status}`;
  el.classList.remove("phase-pass", "phase-fail");
  if (status === "pass") {
    el.classList.add("phase-pass");
  } else if (status === "fail") {
    el.classList.add("phase-fail");
  }
}

function setUiState(nextState, message) {
  uiState = nextState;
  analyzeBtn.disabled = nextState === "analyzing";
  analyzeBtn.textContent = nextState === "analyzing" ? "analyzing..." : "analyze";
  retryBtn.classList.toggle("hidden", nextState !== "network_error");
  statusBanner.classList.remove("status-idle", "status-valid", "status-error");

  if (nextState === "valid") {
    statusBanner.classList.add("status-valid");
  } else if (nextState === "errors" || nextState === "network_error") {
    statusBanner.classList.add("status-error");
  } else {
    statusBanner.classList.add("status-idle");
  }

  statusText.textContent = message;
}

function clearResults() {
  tokensBody.replaceChildren();
  symbolsBody.replaceChildren();
  errorList.replaceChildren();
  astOutput.textContent = "";
  astOutput.classList.add("hidden");
  errorPanel.classList.add("hidden");
  tokensEmpty.classList.remove("hidden");
  syntaxEmpty.classList.remove("hidden");
  symbolsEmpty.classList.remove("hidden");
  countTokens.textContent = "0";
  countSymbols.textContent = "0";
  setPhasePill(phaseLex, "lexical", "-");
  setPhasePill(phaseSyn, "syntax", "-");
  setPhasePill(phaseSem, "semantic", "-");
}

function renderTokens(tokens) {
  tokensBody.replaceChildren();
  countTokens.textContent = String(tokens.length);
  tokensEmpty.classList.toggle("hidden", tokens.length > 0);

  for (const tok of tokens) {
    const tr = document.createElement("tr");
    for (const val of [tok.line, tok.column, tok.type, tok.value]) {
      const td = document.createElement("td");
      td.textContent = String(val);
      tr.appendChild(td);
    }
    tokensBody.appendChild(tr);
  }
}

function renderSyntax(astSummary) {
  const hasAst = Boolean(astSummary);
  astOutput.textContent = astSummary || "";
  astOutput.classList.toggle("hidden", !hasAst);
  syntaxEmpty.classList.toggle("hidden", hasAst);
}

function renderSymbols(symbols) {
  symbolsBody.replaceChildren();
  countSymbols.textContent = String(symbols.length);
  symbolsEmpty.classList.toggle("hidden", symbols.length > 0);

  for (const sym of symbols) {
    const tr = document.createElement("tr");
    for (const val of [sym.name, sym.type, sym.line, sym.column]) {
      const td = document.createElement("td");
      td.textContent = String(val);
      tr.appendChild(td);
    }
    symbolsBody.appendChild(tr);
  }
}

function renderErrors(errors) {
  errorList.replaceChildren();
  errorPanel.classList.toggle("hidden", errors.length === 0);

  for (const err of errors) {
    const li = document.createElement("li");
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "error-btn";

    const phase = document.createElement("span");
    phase.className = "error-phase";
    phase.textContent = err.phase;

    const loc = document.createElement("span");
    loc.className = "error-loc";
    loc.textContent = `${err.line}:${err.column}`;

    const msg = document.createElement("span");
    msg.textContent = err.message;

    btn.append(phase, loc, msg);
    btn.addEventListener("click", () => jumpToLine(err.line));
    li.appendChild(btn);
    errorList.appendChild(li);
  }
}

async function runAnalyze() {
  if (uiState === "analyzing") {
    return;
  }

  setUiState("analyzing", "analyzing source code...");

  try {
    const res = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ source: editor.value }),
    });

    if (!res.ok) {
      throw new Error(`server returned ${res.status}`);
    }

    const data = await res.json();
    setPhasePill(phaseLex, "lexical", data.phases.lexical);
    setPhasePill(phaseSyn, "syntax", data.phases.syntax);
    setPhasePill(phaseSem, "semantic", data.phases.semantic);
    renderTokens(data.tokens || []);
    renderSyntax(data.ast_summary || "");
    renderSymbols(data.symbols || []);
    renderErrors(data.errors || []);

    if (data.valid) {
      setUiState("valid", "no lexical, syntax, or semantic errors.");
    } else {
      const count = data.errors.length;
      const label = count === 1 ? "1 error found." : `${count} errors found.`;
      setUiState("errors", label);
    }
  } catch (err) {
    setUiState("network_error", `could not reach analyzer (${err.message}).`);
  }
}

async function loadSamples() {
  try {
    const res = await fetch("/api/samples");
    if (!res.ok) {
      return;
    }
    const data = await res.json();
    for (const item of data.samples || []) {
      samplesMap[item.name] = item.source;
      const opt = document.createElement("option");
      opt.value = item.name;
      opt.textContent = item.label;
      sampleSelect.appendChild(opt);
    }
  } catch (_err) {
    // samples dropdown remains empty if server is unreachable
  }
}

function switchTab(name) {
  for (const btn of tabButtons) {
    const active = btn.dataset.tab === name;
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-selected", String(active));
  }
  for (const panel of tabPanels) {
    panel.classList.toggle("active", panel.id === `panel-${name}`);
  }
}

editor.addEventListener("input", () => {
  updateGutter();
  updateCursor();
});

editor.addEventListener("scroll", () => {
  gutter.scrollTop = editor.scrollTop;
});

editor.addEventListener("click", updateCursor);
editor.addEventListener("keyup", updateCursor);

editor.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
    e.preventDefault();
    runAnalyze();
    return;
  }

  if (e.key === "Tab") {
    e.preventDefault();
    const start = editor.selectionStart;
    const end = editor.selectionEnd;
    editor.value = `${editor.value.slice(0, start)}    ${editor.value.slice(end)}`;
    editor.selectionStart = start + 4;
    editor.selectionEnd = start + 4;
    updateCursor();
  }
});

sampleSelect.addEventListener("change", () => {
  const name = sampleSelect.value;
  if (!name || !(name in samplesMap)) {
    return;
  }
  editor.value = samplesMap[name];
  updateGutter();
  updateCursor();
  runAnalyze();
});

analyzeBtn.addEventListener("click", runAnalyze);
retryBtn.addEventListener("click", runAnalyze);

clearBtn.addEventListener("click", () => {
  editor.value = "";
  sampleSelect.value = "";
  updateGutter();
  updateCursor();
  clearResults();
  setUiState("idle", "write raza code or load a sample, then click analyze.");
  editor.focus();
});

for (const btn of tabButtons) {
  btn.addEventListener("click", () => switchTab(btn.dataset.tab));
}

clearResults();
updateGutter();
updateCursor();
loadSamples();
