// ----- Vedic Astrology App: Frontend -----

const $ = (sel) => document.querySelector(sel);

const SIGN_GLYPH = {
  Aries: "♈", Taurus: "♉", Gemini: "♊", Cancer: "♋",
  Leo: "♌", Virgo: "♍", Libra: "♎", Scorpio: "♏",
  Sagittarius: "♐", Capricorn: "♑", Aquarius: "♒", Pisces: "♓",
};

const PLANET_ABBR = {
  Sun: "Su", Moon: "Mo", Mars: "Ma", Mercury: "Me",
  Jupiter: "Ju", Venus: "Ve", Saturn: "Sa",
  Rahu: "Ra", Ketu: "Ke", Lagna: "Asc",
};

let lastResult = null;

// ---------- Place resolution ----------
$("#resolve-place").addEventListener("click", async () => {
  const q = $("#place").value.trim();
  if (!q) return;
  $("#place-status").textContent = "Resolving…";
  try {
    const r = await fetch(`/api/geocode?q=${encodeURIComponent(q)}`);
    if (!r.ok) throw new Error((await r.json()).detail);
    const data = await r.json();
    $("#latitude").value = data.latitude.toFixed(6);
    $("#longitude").value = data.longitude.toFixed(6);
    if (!$("#timezone").value && data.timezone) $("#timezone").value = data.timezone;
    $("#place-status").textContent = `${data.display_name} · TZ: ${data.timezone || "auto"}`;
  } catch (e) {
    $("#place-status").textContent = `Error: ${e.message}`;
  }
});

// ---------- Form submit ----------
$("#birth-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const body = {
    name: fd.get("name") || "Native",
    date: fd.get("date"),
    time: fd.get("time"),
    place: fd.get("place"),
    latitude: fd.get("latitude") ? parseFloat(fd.get("latitude")) : null,
    longitude: fd.get("longitude") ? parseFloat(fd.get("longitude")) : null,
    timezone: fd.get("timezone") || null,
    lang: fd.get("lang") || "en",
    gender: fd.get("gender") || "unspecified",
  };
  $("#submit-btn").disabled = true;
  $("#submit-btn").textContent = body.lang === "en" ? "Computing…" : "Computing & translating…";
  try {
    const r = await fetch("/api/chart", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (!r.ok) throw new Error((await r.json()).detail);
    lastResult = await r.json();
    renderResults(lastResult);
  } catch (e) {
    alert("Error: " + e.message);
  } finally {
    $("#submit-btn").disabled = false;
    $("#submit-btn").textContent = "Generate Chart";
  }
});

// ---------- Re-translate when language changes (after first submit) ----------
$("#lang").addEventListener("change", () => {
  if (lastResult) {
    // Trigger a re-submit of the existing form so we get the new language
    $("#birth-form").requestSubmit();
  }
});

// ---------- Re-render when gender changes (after first submit) ----------
$("#gender").addEventListener("change", () => {
  if (lastResult) {
    $("#birth-form").requestSubmit();
  }
});

// ---------- Rendering ----------
function renderResults(data) {
  $("#results").classList.remove("hidden");
  // Right-to-left languages (Arabic) need dir="rtl" on the results container
  const lang = (data.input && data.input.language) || "en";
  $("#results").setAttribute("dir", lang === "ar" ? "rtl" : "ltr");
  renderSummary(data);
  renderPlanets(data);
  renderPredictions(data);
  renderLifeStory(data);
  renderDashas(data);
  renderVargaTabs(data);
  $("#results").scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderLifeStory(data) {
  if (!data.life_story) { $("#life-story").innerHTML = ""; return; }
  $("#life-story").innerHTML = data.life_story.map(item => `
    <div class="life-story-item">
      <div class="life-story-code">${item.code} · ${item.varga_name}</div>
      <p>${mdInline(item.paragraph)}</p>
    </div>
  `).join("");
}

function mdInline(s) {
  return s
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.+?)\*/g, "<em>$1</em>")
    .replace(/_(.+?)_/g, "<em>$1</em>");
}

function renderDetailed(selector, detailed) {
  if (!detailed) { $(selector).innerHTML = ""; return; }
  const html = detailed.sections.map(sec => `
    <section class="deep-section">
      <h3>${mdInline(sec.title)}</h3>
      ${sec.subtitle ? `<div class="deep-sub">${mdInline(sec.subtitle)}</div>` : ""}
      ${sec.paragraphs.map(p => `<p>${mdInline(p)}</p>`).join("")}
    </section>
  `).join("");
  $(selector).innerHTML = html;
}

function renderSummary(data) {
  const { input, ayanamsa, lagna, current_dasha } = data;
  const items = [
    ["Name", input.name],
    ["Birth", `${input.date} ${input.time}`],
    ["Place", input.place || `${input.latitude.toFixed(2)}, ${input.longitude.toFixed(2)}`],
    ["Timezone", `${input.timezone} (${input.tz_offset_hours >= 0 ? "+" : ""}${input.tz_offset_hours.toFixed(2)}h)`],
    ["Ayanamsa", `${ayanamsa.name} · ${ayanamsa.value_degrees.toFixed(4)}°`],
    ["Lagna (Asc)", `${SIGN_GLYPH[lagna.sign]} ${lagna.sign} ${lagna.degree_in_sign.toFixed(2)}° · ${lagna.nakshatra} (pada ${lagna.pada})`],
    ["Current Mahadasha", current_dasha ? `${current_dasha.lord} (until ${current_dasha.end.slice(0,10)})` : "—"],
  ];
  $("#summary").innerHTML = items.map(([l, v]) =>
    `<div class="summary-item"><div class="label">${l}</div><div class="value">${v}</div></div>`
  ).join("");
}

function renderPlanets(data) {
  const rows = data.planets.map(p => `
    <tr>
      <td><strong>${p.name}</strong></td>
      <td>${SIGN_GLYPH[p.sign]} ${p.sign}</td>
      <td>${p.degree_in_sign.toFixed(2)}°</td>
      <td>${p.house}</td>
      <td>${p.nakshatra} <small>(${p.nakshatra_pada})</small></td>
      <td>${p.nakshatra_lord}</td>
      <td class="${p.retrograde ? "retro" : ""}">${p.retrograde ? "R" : ""}</td>
      <td class="dignity-${p.dignity.replace(/\s/g,'')}">${p.dignity}</td>
    </tr>
  `).join("");
  $("#planets-table").innerHTML = `
    <thead><tr>
      <th>Planet</th><th>Sign</th><th>Deg</th><th>House</th>
      <th>Nakshatra</th><th>Nak. Lord</th><th>Retro</th><th>Dignity</th>
    </tr></thead><tbody>${rows}</tbody>`;
}

function renderPredictions(data) {
  $("#predictions").innerHTML = data.predictions.map(p => {
    const html = p
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/_(.+?)_/g, "<em>$1</em>");
    return `<p>${html}</p>`;
  }).join("");
}

function renderDashas(data) {
  const rows = data.dashas.map(d => `
    <tr${data.current_dasha && d.lord === data.current_dasha.lord && d.start === data.current_dasha.start ? ' style="background:#2a2d55;"' : ''}>
      <td><strong>${d.lord}</strong></td>
      <td>${d.years}</td>
      <td>${d.start.slice(0,10)}</td>
      <td>${d.end.slice(0,10)}</td>
    </tr>`).join("");
  $("#dasha-table").innerHTML = `
    <thead><tr><th>Mahadasha Lord</th><th>Years</th><th>Start</th><th>End</th></tr></thead>
    <tbody>${rows}</tbody>`;
}

function renderVargaTabs(data) {
  const tabs = data.vargas.map((v, i) =>
    `<button class="varga-tab${i === 0 ? " active" : ""}" data-i="${i}">${v.code}</button>`
  ).join("");
  $("#varga-tabs").innerHTML = tabs;
  $("#varga-tabs").querySelectorAll(".varga-tab").forEach(btn => {
    btn.addEventListener("click", () => {
      $("#varga-tabs").querySelectorAll(".varga-tab").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      const v = data.vargas[parseInt(btn.dataset.i)];
      renderVarga(v, data.chart_extras && data.chart_extras[v.code]);
    });
  });
  renderVarga(data.vargas[0], data.chart_extras && data.chart_extras[data.vargas[0].code]);
}

function renderVarga(v, extras) {
  // Build a 4x4 grid (12 houses + 4 corners as decorative empties).
  // We render houses sequentially in 12 cells, with the lagna marked.
  const cells = v.houses.map((h, idx) => {
    const planets = h.planets
      .map(p => `<span class="planet">${PLANET_ABBR[p.replace("(R)","")] || p}${p.includes("(R)") ? "↺" : ""}</span>`)
      .join(" ");
    const isLagna = idx === 0;
    return `
      <div class="chart-cell${isLagna ? " lagna" : ""}">
        <div class="house-num">H${h.house}</div>
        <div class="sign">${SIGN_GLYPH[h.sign]} ${h.sign.slice(0,3)}</div>
        <div>${planets}</div>
      </div>`;
  }).join("");

  let extrasHtml = "";
  if (extras && extras.sections) {
    extrasHtml = `
      <div class="varga-synthesis">
        <h3 class="varga-synth-title">${v.code} — ${v.name}: Detailed Reading</h3>
        ${extras.sections.map(sec => `
          <section class="deep-section">
            <h4>${mdInline(sec.title)}</h4>
            ${sec.subtitle ? `<div class="deep-sub">${mdInline(sec.subtitle)}</div>` : ""}
            ${sec.paragraphs.map(p => `<p>${mdInline(p)}</p>`).join("")}
          </section>
        `).join("")}
      </div>`;
  }

  $("#varga-display").innerHTML = `
    <div class="varga-meta">
      <strong>${v.code}</strong> — ${v.name} · Lagna: ${SIGN_GLYPH[v.lagna_sign]} ${v.lagna_sign}
    </div>
    <div class="north-chart" style="grid-template-columns:repeat(4,1fr);grid-template-rows:repeat(3,minmax(90px,auto));">
      ${cells}
    </div>
    ${extrasHtml}`;
}
