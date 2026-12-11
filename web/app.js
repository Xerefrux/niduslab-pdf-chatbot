const form = document.querySelector("#ask-form");
const questionInput = document.querySelector("#question");
const askButton = document.querySelector("#ask-button");
const answerPanel = document.querySelector("#answer-panel");
const statusEl = document.querySelector("#status");
const charCount = document.querySelector("#char-count");

function escapeHtml(value) {
  const entities = {
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  };
  return String(value).replace(/[&<>"']/g, (character) => entities[character]);
}

function formatAnswer(text) {
  return escapeHtml(text).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
}

async function requestJson(url, options = {}, timeoutMs = 15000) {
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(url, {
      ...options,
      signal: controller.signal,
    });
    let payload = {};

    try {
      payload = await response.json();
    } catch {
      payload = {};
    }

    if (!response.ok) {
      const message = payload.detail || `The request failed (${response.status}).`;
      throw new Error(message);
    }

    return payload;
  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error("The request took too long. Check the local server and try again.");
    }
    throw error;
  } finally {
    window.clearTimeout(timeoutId);
  }
}

function updateCharacterCount() {
  charCount.textContent = `${questionInput.value.length} / 1200`;
}

function setStatus(message, state) {
  statusEl.textContent = message;
  statusEl.dataset.state = state;
}

function showLoading() {
  answerPanel.innerHTML = `
    <div class="empty-state">
      <h3>Searching the reference book</h3>
      <p>Checking the text, tables, figures and formulas.</p>
    </div>
  `;
}

function renderSource(source) {
  const title = source.label || source.type;
  const location = `PDF page ${source.page} · ${source.section}`;
  const canPreview = ["table", "figure"].includes(source.type) && source.label;

  if (!canPreview) {
    return `
      <div class="source-label">
        <b>${escapeHtml(title)}</b>
        <span>${escapeHtml(location)}</span>
      </div>
    `;
  }

  return `
    <button
      class="source-chip"
      type="button"
      data-type="${escapeHtml(source.type)}"
      data-label="${escapeHtml(source.label)}"
      aria-pressed="false"
    >
      <b>${escapeHtml(title)}</b>
      <span>${escapeHtml(location)}</span>
    </button>
  `;
}

function tableHtml(record) {
  const heading = `${record.label}: ${record.caption}`;
  const head = record.columns
    .map((column) => `<th scope="col">${escapeHtml(column)}</th>`)
    .join("");
  const body = record.rows
    .map((row) => `<tr>${row.map((cell) => `<td>${escapeHtml(cell)}</td>`).join("")}</tr>`)
    .join("");

  return `
    <div class="detail">
      <h4>${escapeHtml(heading)}</h4>
      <div class="table-scroll" role="region" tabindex="0" aria-label="${escapeHtml(heading)}">
        <table>
          <caption>${escapeHtml(record.caption)}</caption>
          <thead><tr>${head}</tr></thead>
          <tbody>${body}</tbody>
        </table>
      </div>
    </div>
  `;
}

function figureHtml(record) {
  return `
    <div class="detail">
      <h4>${escapeHtml(`${record.label}: ${record.caption}`)}</h4>
      <p>${escapeHtml(record.description)}</p>
    </div>
  `;
}

async function loadSourceDetail(source) {
  if (!source.label || !["table", "figure"].includes(source.type)) {
    return null;
  }

  const url = `/source/${encodeURIComponent(source.type)}/${encodeURIComponent(source.label)}`;
  return requestJson(url, {}, 10000);
}

async function showSourceDetail(source, selectedButton) {
  const detailElement = answerPanel.querySelector("#source-detail");
  if (!detailElement) return;

  answerPanel.querySelectorAll(".source-chip").forEach((button) => {
    button.setAttribute("aria-pressed", String(button === selectedButton));
  });
  detailElement.innerHTML = '<p class="source-loading">Loading source details</p>';

  try {
    const detail = await loadSourceDetail(source);
    if (!detail) {
      detailElement.innerHTML = '<p class="source-unavailable">There is no separate preview for this source.</p>';
      return;
    }

    detailElement.innerHTML = source.type === "table"
      ? tableHtml(detail)
      : figureHtml(detail);
  } catch (error) {
    detailElement.innerHTML = `<p class="source-unavailable">${escapeHtml(error.message || "Could not load this source.")}</p>`;
  }
}

function renderAnswer(payload) {
  const sources = Array.isArray(payload.sources) ? payload.sources : [];
  const kind = sources.length ? "Source found" : "No source found";
  const sourcesHtml = sources.length
    ? `
      <section class="sources" aria-labelledby="sources-title">
        <h4 id="sources-title">Book sources</h4>
        <div class="source-list">${sources.map(renderSource).join("")}</div>
        <div class="source-detail" id="source-detail"></div>
      </section>
    `
    : '<p class="source-unavailable">The book did not provide a source for this question.</p>';

  answerPanel.innerHTML = `
    <div class="result-head">
      <h3>Answer</h3>
      <span class="result-kind">${kind}</span>
    </div>
    <div class="answer-text">${formatAnswer(payload.answer)}</div>
    ${sourcesHtml}
  `;

  const buttons = [...answerPanel.querySelectorAll(".source-chip")];
  buttons.forEach((button) => {
    button.addEventListener("click", () => {
      const source = sources.find((item) => (
        item.type === button.dataset.type && item.label === button.dataset.label
      ));
      if (source) void showSourceDetail(source, button);
    });
  });

  if (buttons.length) {
    const firstSource = sources.find((source) => (
      source.type === buttons[0].dataset.type && source.label === buttons[0].dataset.label
    ));
    if (firstSource) void showSourceDetail(firstSource, buttons[0]);
  }
}

questionInput.addEventListener("input", updateCharacterCount);
updateCharacterCount();

document.querySelectorAll("[data-question]").forEach((button) => {
  button.addEventListener("click", () => {
    questionInput.value = button.dataset.question;
    updateCharacterCount();
    questionInput.focus();
  });
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (askButton.disabled) return;

  const question = questionInput.value.trim();
  if (!question) {
    questionInput.focus();
    return;
  }

  askButton.disabled = true;
  askButton.textContent = "Searching";
  askButton.setAttribute("aria-busy", "true");
  showLoading();

  try {
    const payload = await requestJson(
      "/ask",
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      },
      60000,
    );
    renderAnswer(payload);
  } catch (error) {
    answerPanel.innerHTML = `
      <div class="error" role="alert">${escapeHtml(error.message || "The request could not be completed.")}</div>
    `;
  } finally {
    askButton.disabled = false;
    askButton.removeAttribute("aria-busy");
    askButton.textContent = "Ask question";
  }
});

async function refreshHealth() {
  try {
    const health = await requestJson("/health", {}, 5000);
    if (health.status !== "ok") {
      setStatus("Search index not ready", "error");
      return;
    }
    setStatus(`Index ready · ${health.indexed_chunks} chunks`, "ready");
  } catch {
    setStatus("API unavailable", "error");
  }
}

void refreshHealth();
