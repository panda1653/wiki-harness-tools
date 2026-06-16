const pagesEl = document.querySelector("#pages");
const contentEl = document.querySelector("#content");
const metaEl = document.querySelector("#meta");
const searchEl = document.querySelector("#search");
const resultsEl = document.querySelector("#results");

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
}

function renderMarkdown(md) {
  const lines = md.split(/\r?\n/);
  let html = "";
  let inList = false;
  for (const line of lines) {
    if (line.startsWith("# ")) html += `<h1>${escapeHtml(line.slice(2))}</h1>`;
    else if (line.startsWith("## ")) html += `<h2>${escapeHtml(line.slice(3))}</h2>`;
    else if (line.startsWith("### ")) html += `<h3>${escapeHtml(line.slice(4))}</h3>`;
    else if (line.startsWith("- ")) {
      if (!inList) { html += "<ul>"; inList = true; }
      html += `<li>${escapeHtml(line.slice(2))}</li>`;
    } else {
      if (inList) { html += "</ul>"; inList = false; }
      if (line.trim()) html += `<p>${escapeHtml(line)}</p>`;
    }
  }
  if (inList) html += "</ul>";
  return html;
}

async function loadPages() {
  const res = await fetch("/api/pages");
  const data = await res.json();
  pagesEl.innerHTML = data.pages.map(p => `<a href="#" data-path="${p.path}">${escapeHtml(p.title)}</a>`).join("");
  pagesEl.querySelectorAll("a").forEach(a => a.addEventListener("click", event => {
    event.preventDefault();
    loadPage(a.dataset.path);
  }));
}

async function loadPage(path = "index.md") {
  const res = await fetch(`/api/page?path=${encodeURIComponent(path)}`);
  const data = await res.json();
  metaEl.textContent = data.path;
  contentEl.innerHTML = renderMarkdown(data.content || "Page not found.");
}

async function search(q) {
  const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`);
  const data = await res.json();
  resultsEl.innerHTML = data.results.map(r => `
    <a href="#" data-path="${r.path}">${escapeHtml(r.title)}</a>
    <p class="snippet">${escapeHtml(r.snippet || "")}</p>
  `).join("");
  resultsEl.querySelectorAll("a").forEach(a => a.addEventListener("click", event => {
    event.preventDefault();
    loadPage(a.dataset.path);
  }));
}

searchEl.addEventListener("input", () => search(searchEl.value));
loadPages();
loadPage();

