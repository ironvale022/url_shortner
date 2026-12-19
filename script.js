const HISTORY_KEY = "url_history";
const API_URL = "https://is.gd/create.php?format=json&url=";

function getHistory() {
  try {
    return JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
  } catch {
    return [];
  }
}

function saveHistory(items) {
  localStorage.setItem(HISTORY_KEY, JSON.stringify(items));
}

function isValidUrl(value) {
  try {
    const url = new URL(value);
    return url.protocol === "http:" || url.protocol === "https:";
  } catch {
    return false;
  }
}

function showMessage(text, kind = "") {
  const message = document.querySelector("#message");
  message.textContent = text;
  message.className = kind;
}

function renderHistory() {
  const box = document.querySelector("#history");
  box.innerHTML = "";

  const items = getHistory();
  if (items.length === 0) {
    const empty = document.createElement("div");
    empty.className = "empty";
    empty.textContent = "No history yet.";
    box.appendChild(empty);
    return;
  }

  for (const item of items) {
    const row = document.createElement("div");
    row.className = "history-item";

    const date = document.createElement("div");
    date.className = "date";
    date.textContent = item.date;

    const original = document.createElement("div");
    original.className = "original";
    original.textContent = item.original;

    const link = document.createElement("a");
    link.href = item.short;
    link.target = "_blank";
    link.rel = "noopener";
    link.textContent = item.short;

    row.append(date, original, link);
    box.appendChild(row);
  }
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    return false;
  }
}

async function shorten() {
  const button = document.querySelector("#shorten-btn");
  const url = document.querySelector("#url-input").value.trim();

  if (!isValidUrl(url)) {
    showMessage("✖ Invalid URL. Include http:// or https://", "error");
    return;
  }

  button.disabled = true;
  showMessage("Shortening...");

  try {
    const response = await fetch(API_URL + encodeURIComponent(url));
    const data = await response.json();
    const shortUrl = data.shorturl;

    if (!shortUrl) {
      showMessage("✖ " + (data.errormessage || "Unknown error"), "error");
      return;
    }

    const history = getHistory();
    history.unshift({
      date: new Date().toLocaleString(),
      original: url,
      short: shortUrl,
    });
    saveHistory(history.slice(0, 50));

    const copied = await copyText(shortUrl);
    showMessage(`✔ ${shortUrl}${copied ? " (copied to clipboard)" : ""}`, "success");
    renderHistory();
  } catch (error) {
    showMessage(`✖ Something went wrong: ${error.message}`, "error");
  } finally {
    button.disabled = false;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  renderHistory();

  document.querySelector("#shorten-btn").addEventListener("click", shorten);
  document.querySelector("#url-input").addEventListener("keydown", (event) => {
    if (event.key === "Enter") shorten();
  });
  document.querySelector("#clear-btn").addEventListener("click", () => {
    saveHistory([]);
    renderHistory();
    showMessage("✔ History cleared.", "success");
  });

  document.querySelector("#loader")?.remove();
});
