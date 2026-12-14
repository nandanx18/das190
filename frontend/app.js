// If opened via file:// or a different port, fallback to localhost:5000
const API_BASE =
  window.location.origin && window.location.origin.startsWith("http")
    ? window.location.origin
    : "http://127.0.0.1:5000";

const searchInput = document.getElementById("search-input");
const clearBtn = document.getElementById("clear-btn");
const suggestionsList = document.getElementById("suggestions-list");
const searchMeta = document.getElementById("search-meta");
const connectionStatus = document.getElementById("connection-status");
const trieStats = document.getElementById("trie-stats");
const insertForm = document.getElementById("insert-form");
const newWordInput = document.getElementById("new-word-input");
const newFreqInput = document.getElementById("new-freq-input");
const insertFeedback = document.getElementById("insert-feedback");

let activeController = null;

async function refreshStats() {
  try {
    const res = await fetch(`${API_BASE}/api/stats`);
    if (!res.ok) throw new Error("Stats endpoint failed");
    const data = await res.json();

    connectionStatus.textContent = "Backend Connected";
    connectionStatus.className = "badge badge-online";
    trieStats.textContent = `Words: ${data.total_words} | Nodes: ${data.total_nodes}`;
  } catch (err) {
    connectionStatus.textContent = "Backend Offline";
    connectionStatus.className = "badge badge-offline";
    trieStats.textContent = "Start backend/server.py on port 5000";
  }
}

function renderSuggestions(query, suggestions) {
  suggestionsList.innerHTML = "";

  if (!query) {
    searchMeta.textContent = "";
    return;
  }

  if (!suggestions || suggestions.length === 0) {
    searchMeta.textContent = `No matches found for "${query}".`;
    return;
  }

  searchMeta.textContent = `Showing ${suggestions.length} match(es) for "${query}"`;

  for (const item of suggestions) {
    const li = document.createElement("li");

    const wordSpan = document.createElement("span");
    wordSpan.className = "word-match";
    const prefixPart = item.word.slice(0, query.length);
    const restPart = item.word.slice(query.length);
    wordSpan.innerHTML = `<strong>${prefixPart}</strong>${restPart}`;

    const freqSpan = document.createElement("span");
    freqSpan.className = "freq-pill";
    freqSpan.textContent = `freq: ${item.frequency}`;

    li.appendChild(wordSpan);
    li.appendChild(freqSpan);

    li.addEventListener("click", () => {
      searchInput.value = item.word;
      suggestionsList.innerHTML = "";
      searchMeta.textContent = `Selected: "${item.word}"`;
    });

    suggestionsList.appendChild(li);
  }
}

searchInput.addEventListener("input", async (e) => {
  const query = e.target.value.trim();

  if (activeController) {
    activeController.abort();
  }

  if (!query) {
    renderSuggestions("", []);
    return;
  }

  activeController = new AbortController();

  try {
    const url = `${API_BASE}/api/autocomplete?q=${encodeURIComponent(query)}&limit=10`;
    const res = await fetch(url, { signal: activeController.signal });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);

    const data = await res.json();
    renderSuggestions(query.toLowerCase(), data.suggestions);
  } catch (err) {
    if (err.name !== "AbortError") {
      searchMeta.textContent = "Error reaching backend API. Is server.py running?";
    }
  }
});

clearBtn.addEventListener("click", () => {
  searchInput.value = "";
  renderSuggestions("", []);
  searchInput.focus();
});

insertForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const word = newWordInput.value.trim();
  const frequency = parseInt(newFreqInput.value, 10) || 1;

  if (!word) return;

  try {
    const res = await fetch(`${API_BASE}/api/insert`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ word, frequency }),
    });
    const data = await res.json();

    if (!res.ok) {
      insertFeedback.textContent = data.error || "Failed to insert word.";
      return;
    }

    insertFeedback.textContent = `${data.message} (Total words: ${data.total_words})`;
    newWordInput.value = "";
    await refreshStats();

    if (searchInput.value.trim()) {
      searchInput.dispatchEvent(new Event("input"));
    }
  } catch (err) {
    insertFeedback.textContent = "Cannot connect to backend server.";
  }
});

// Initialize connection check on load
refreshStats();
