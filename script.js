// JavaScript helpers that the Python code (main.py) calls via `window`.

// Copy text to the clipboard. Returns true if it worked.
window.copyText = async function (text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch (err) {
    return false;
  }
};

