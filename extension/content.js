// aicheck content script: finds LinkedIn feed posts, asks the background to score them, adds a badge.
(() => {
  const POST_SEL = ['[role="listitem"][componentkey]', ".feed-shared-update-v2", '[data-urn^="urn:li:activity"]'];
  const TEXT_SEL = ['[data-testid="expandable-text-box"]', ".update-components-text", ".feed-shared-inline-show-more-text"];
  const REACTION = /(likes|loves|celebrates|supports|finds .* (funny|insightful)|is curious about|commented on|reposted|reacted to|follows)\b/i;
  const MIN_FULL = 75, MIN_LOW = 40, CUTS = [0.05, 0.30];
  const state = new Map(); // post element -> {status, score, words, verdict, author, snippet}
  let enabled = true, showShort = true;

  const words = t => (t.match(/\b\w+\b/g) || []).length;

  function postText(el) {
    let best = "";
    for (const sel of TEXT_SEL) {
      el.querySelectorAll(sel).forEach(b => {
        const t = (b.innerText || b.textContent || "").replace(/…\s*(see )?more\s*$/i, "").trim();
        if (words(t) > words(best)) best = t;
      });
      if (best) break;
    }
    return best;
  }

  function author(el) {
    const lines = (el.innerText || "").split("\n").map(s => s.trim()).filter(Boolean);
    let i = lines[0] === "Feed post" ? 1 : 0;
    if (lines[i] && REACTION.test(lines[i])) i++;
    return (lines[i] || "").slice(0, 60);
  }

  function findPosts() {
    const out = new Set();
    for (const sel of POST_SEL) document.querySelectorAll(sel).forEach(e => {
      if (e.querySelector(TEXT_SEL.join(","))) out.add(e);
    });
    // drop posts nested inside other posts (reshares)
    return [...out].filter(e => ![...out].some(o => o !== e && o.contains(e)));
  }

  const verdictOf = (s, w) => w < MIN_LOW ? "short" : s >= CUTS[1] ? "likely AI" : s >= CUTS[0] ? "can't tell" : "likely human";
  const COLOR = { "likely AI": "#E60023", "can't tell": "#64748b", "likely human": "#0d9488", short: "#94a3b8", pending: "#cbd5e1", error: "#f59e0b" };

  function gauge(score) {
    const x = v => Math.round(Math.min(v, 1) * 56);
    return `<svg class="aic-g" width="60" height="8" viewBox="0 0 60 8" aria-hidden="true">
      <rect x="2" y="2" width="${x(CUTS[0])}" height="4" fill="#0d9488" opacity=".45"/>
      <rect x="${2 + x(CUTS[0])}" y="2" width="${x(CUTS[1]) - x(CUTS[0])}" height="4" fill="#64748b" opacity=".4"/>
      <rect x="${2 + x(CUTS[1])}" y="2" width="${56 - x(CUTS[1])}" height="4" fill="#E60023" opacity=".35"/>
      <rect x="${Math.max(1, 2 + x(score) - 1)}" y="0" width="2" height="8" fill="#0f172a"/></svg>`;
  }

  function badge(el, st) {
    let b = el.querySelector(":scope .aic-badge");
    const box = el.querySelector(TEXT_SEL.join(","));
    if (!b) {
      b = document.createElement("div");
      b.className = "aic-badge";
      (box && box.parentElement ? box.parentElement : el).insertBefore(b, box || el.firstChild);
    }
    const v = st.status === "done" ? st.verdict : st.status;
    const low = st.status === "done" && st.words < MIN_FULL && v !== "short";
    b.dataset.v = v;
    b.classList.toggle("aic-low", low);
    el.classList.toggle("aic-ai", v === "likely AI");
    el.style.setProperty("--aic-c", COLOR[v] || "#cbd5e1");
    if (v === "pending") {
      b.innerHTML = `<span class="aic-dot aic-pulse"></span><span class="aic-v">checking</span>`;
    } else if (v === "error") {
      b.innerHTML = `<span class="aic-dot"></span><span class="aic-v">aicheck: ${st.error}</span>`;
    } else if (v === "short") {
      b.innerHTML = `<span class="aic-dot"></span><span class="aic-v">short</span><span class="aic-s">${st.words}w</span>`;
      b.title = `Only ${st.words} words. The model needs 75+.`;
    } else {
      b.innerHTML = `<span class="aic-dot"></span><span class="aic-v">${v}</span><span class="aic-s">${st.score.toFixed(2)}</span>${gauge(st.score)}${low ? '<span class="aic-lc">low confidence</span>' : ""}`;
      b.title = `aicheck score ${st.score.toFixed(3)} on ${st.words} words` + (low ? ". Under 75 words, so treat as a rough read." : "");
    }
    b.style.display = (!enabled || (v === "short" && !showShort)) ? "none" : "";
  }

  function score(el) {
    if (state.has(el) || !enabled) return;
    const text = postText(el);
    const w = words(text);
    const st = { status: "pending", words: w, author: author(el), snippet: text.slice(0, 90) };
    state.set(el, st);
    if (w < MIN_LOW) { Object.assign(st, { status: "done", verdict: "short", score: null }); return badge(el, st); }
    badge(el, st);
    chrome.runtime.sendMessage({ type: "score", text }, res => {
      if (chrome.runtime.lastError || !res) { Object.assign(st, { status: "error", error: "extension reloaded, refresh page" }); }
      else if (!res.ok) { Object.assign(st, { status: "error", error: res.error }); }
      else Object.assign(st, { status: "done", score: res.score, verdict: verdictOf(res.score, w) });
      badge(el, st);
    });
  }

  const io = new IntersectionObserver(entries => {
    entries.forEach(e => { if (e.isIntersecting) { io.unobserve(e.target); score(e.target); } });
  }, { rootMargin: "800px 0px" });

  const seen = new WeakSet();
  function scan() {
    findPosts().forEach(p => { if (!seen.has(p)) { seen.add(p); io.observe(p); } });
  }

  let pending = false;
  new MutationObserver(() => {
    if (pending) return;
    pending = true;
    setTimeout(() => { pending = false; scan(); }, 400);
  }).observe(document.body, { childList: true, subtree: true });

  chrome.storage.local.get(["enabled", "showShort"]).then(s => {
    enabled = s.enabled !== false; showShort = s.showShort !== false; scan();
  });
  chrome.storage.onChanged.addListener(ch => {
    if (ch.enabled) enabled = ch.enabled.newValue !== false;
    if (ch.showShort) showShort = ch.showShort.newValue !== false;
    if (ch.password || ch.server || ch.cache) [...state.entries()].forEach(([el, st]) => {
      if (st.status === "error" || (ch.cache && !ch.cache.newValue)) { el.querySelector(".aic-badge")?.remove(); state.delete(el); seen.delete(el); }
    });
    state.forEach((st, el) => badge(el, st));
    scan();
  });

  chrome.runtime.onMessage.addListener((msg, sender, reply) => {
    if (msg.type === "stats") {
      const rows = [];
      state.forEach((st, el) => { if (el.isConnected) rows.push({ ...st, id: rows.length }); });
      reply({ found: findPosts().length, rows });
    }
    if (msg.type === "scrollTo") {
      let i = 0;
      state.forEach((st, el) => { if (el.isConnected && i++ === msg.id) { el.scrollIntoView({ behavior: "smooth", block: "center" }); el.classList.add("aic-flash"); setTimeout(() => el.classList.remove("aic-flash"), 1600); } });
      reply({ ok: true });
    }
  });
})();
