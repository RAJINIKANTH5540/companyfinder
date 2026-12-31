const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const money = v => "₹" + Number(v).toLocaleString("en-IN");
const date = v => new Date(v).toLocaleDateString("en-IN", {day: "numeric", month: "short", year: "numeric", timeZone: "UTC"});
const EXAMPLES = ["chandika textile", "Everline Foods", "U91543WB1991PTC100411"];
let latest = 0, shown = 0, total = 0, timer;

const row = c => `<li>
  <div class="top"><h2>${esc(c.name)}</h2><span class="status ${esc(c.status.split(" ")[0])}">${esc(c.status)}</span></div>
  ${c.matched ? `<p class="note"><strong>Matched on:</strong> ${esc(c.matched)}</p>` : ""}
  ${c.old_names.length ? `<p class="soft">Formerly ${c.old_names.map(esc).join(", ")}</p>` : ""}
  ${c.same_name > 1 ? `<p class="note">${c.same_name} companies share this name. Check the number, state and date.</p>` : ""}
  <dl><div><dt>State</dt><dd>${esc(c.state)}</dd></div>
  <div><dt>Incorporated</dt><dd>${date(c.incorporated)}</dd></div>
  <div><dt>Paid-up capital</dt><dd>${money(c.paid_up_capital_inr)}</dd></div></dl>
  <div class="number"><span>${esc(c.number)}</span><button type="button" data-copy="${esc(c.number)}">Copy number</button></div>
</li>`;

async function getJSON(url) {
  const res = await fetch(url);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error);
  return data;
}

async function run(append = false) {
  const id = ++latest;
  const state = {q: $("q").value.trim(), state: $("state").value, status: $("status").value};
  const used = new URLSearchParams(Object.entries(state).filter(([, v]) => v));
  history.replaceState(null, "", used.size ? "?" + used : location.pathname);
  $("clear").hidden = !(state.state || state.status);
  $("limit").hidden = $("q").value.length < 100;
  $("more").hidden = true;
  if (!append) shown = 0;
  try {
    const d = await getJSON("/api/search?" + new URLSearchParams({...state, offset: shown}));
    if (id !== latest) return;  // a newer search has started
    total = d.total;
    const html = d.results.map(row).join("");
    if (append) $("list").insertAdjacentHTML("beforeend", html);
    else $("list").innerHTML = html;
    shown += d.results.length;
    $("more").hidden = shown >= total;
    $("help").innerHTML = "";
    const count = `${total.toLocaleString("en-IN")} ${total === 1 ? "company" : "companies"}`;
    if (!state.q && !used.size) {
      $("summary").textContent = `Browse all ${count}, or try an example:`;
      $("help").innerHTML = EXAMPLES.map(e => `<button type="button" data-example="${e}">${e}</button>`).join("");
    } else if (total) {
      $("summary").textContent = `${count} found`;
    } else {
      $("summary").textContent = state.q ? `No match for “${state.q}”` : "No companies have these filters";
      const tip = d.hidden_by_filters
        ? `${d.hidden_by_filters} matching result(s) are hidden by your filters. Clear filters to see them.`
        : !state.q ? "Choose a different state or status."
        : "Try fewer words or an older name. A company number has 21 characters.";
      $("help").innerHTML = `<p>${tip}</p>` + (d.suggestions.length ? "<p><strong>Closest names.</strong> These may not be what you want.</p>" : "");
      $("list").innerHTML = d.suggestions.map(row).join("");
    }
  } catch (err) {
    if (id !== latest) return;
    const offline = err instanceof TypeError || err instanceof SyntaxError;
    $("summary").textContent = offline ? "We couldn’t reach the search service." : err.message;
    $("help").innerHTML = offline ? `<button type="button" data-retry>Try again</button>` : "";
    if (!append) $("list").innerHTML = "";
  }
}

document.addEventListener("click", async e => {
  const b = e.target.closest("button");
  if (!b) return;
  if (b.dataset.example) { $("q").value = b.dataset.example; run(); }
  if ("retry" in b.dataset) location.reload();
  if (b.dataset.copy) {
    try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = "Copied"; }
    catch { b.textContent = "Select the number to copy"; }
  }
});
$("q").oninput = () => { clearTimeout(timer); latest++; timer = setTimeout(run, 250); };
$("state").onchange = $("status").onchange = () => run();
$("clear").onclick = () => { $("state").value = $("status").value = ""; run(); };
$("more").onclick = () => run(true);

(async () => {
  const saved = new URLSearchParams(location.search);
  $("q").value = (saved.get("q") || "").slice(0, 100);
  try {
    const f = await getJSON("/api/filters");
    for (const key of ["state", "status"]) {
      for (const v of f[key]) $(key).add(new Option(v, v));
      if (f[key].includes(saved.get(key))) $(key).value = saved.get(key);
    }
  } catch { /* run() below shows the error */ }
  run();
})();
