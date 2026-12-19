"""URL Shortener - Python running in the browser with PyScript."""

import json
from datetime import datetime
from urllib.parse import urlparse

from pyodide.http import pyfetch
from pyscript import document, when, window

HISTORY_KEY = "url_history"
API_URL = "https://tinyurl.com"
API_TOKEN = "YOUR_TINYURL_API_TOKEN"


# ---------- History (stored in the browser's localStorage) ----------

def get_history() -> list:
    raw = window.localStorage.getItem(HISTORY_KEY)
    return json.loads(raw) if raw else []


def save_history(items: list) -> None:
    window.localStorage.setItem(HISTORY_KEY, json.dumps(items))


def render_history() -> None:
    box = document.querySelector("#history")
    box.innerHTML = ""

    items = get_history()
    if not items:
        empty = document.createElement("div")
        empty.className = "empty"
        empty.textContent = "No history yet."
        box.appendChild(empty)
        return

    for item in items:
        row = document.createElement("div")
        row.className = "history-item"

        date = document.createElement("div")
        date.className = "date"
        date.textContent = item["date"]

        original = document.createElement("div")
        original.className = "original"
        original.textContent = item["original"]

        link = document.createElement("a")
        link.href = item["short"]
        link.target = "_blank"
        link.textContent = item["short"]

        row.appendChild(date)
        row.appendChild(original)
        row.appendChild(link)
        box.appendChild(row)


# ---------- Helpers ----------

def is_valid_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def show_message(text: str, kind: str = "") -> None:
    message = document.querySelector("#message")
    message.textContent = text
    message.className = kind


# ---------- Event handlers ----------

async def shorten(event=None):
    button = document.querySelector("#shorten-btn")
    url = document.querySelector("#url-input").value.strip()

    if not is_valid_url(url):
        show_message("✖ Invalid URL. Include http:// or https://", "error")
        return

    button.disabled = True
    show_message("Shortening...")

    try:
        response = await pyfetch(
            API_URL,
            method="POST",
            headers={
                "Authorization": f"Bearer {API_TOKEN}",
                "Content-Type": "application/json",
            },
            body=json.dumps({"url": url, "domain": "tinyurl.com"}),
        )
        data = await response.json()
        short_url = data.get("data", {}).get("tiny_url")

        if not short_url:
            errors = data.get("errors", ["Unknown error"])
            show_message("✖ " + ", ".join(errors), "error")
            return

        history = get_history()
        history.insert(0, {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "original": url,
            "short": short_url,
        })
        save_history(history)

        copied = await window.copyText(short_url)
        suffix = " (copied to clipboard)" if copied else ""
        show_message(f"✔ {short_url}{suffix}", "success")
        render_history()

    except Exception as error:
        show_message(f"✖ Something went wrong: {error}", "error")
    finally:
        button.disabled = False


@when("click", "#shorten-btn")
async def on_shorten_click(event):
    await shorten(event)


@when("keydown", "#url-input")
async def on_enter(event):
    if event.key == "Enter":
        await shorten(event)


@when("click", "#clear-btn")
def on_clear_click(event):
    save_history([])
    render_history()
    show_message("✔ History cleared.", "success")


# ---------- Start up ----------

render_history()
document.querySelector("#loader").classList.add("hidden")
