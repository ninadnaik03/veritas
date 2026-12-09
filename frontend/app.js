const root = document.querySelector("#root");
let view = "overview",
  examples = [],
  last = null,
  baseline = null,
  bench = null,
  failures = null;
let form = {
  response_id: "demo",
  response: "Acme reported revenue of 18 million euros in 2025.",
  sources: [
    {
      id: "annual",
      title: "Annual report",
      text: "Acme reported revenue of 8 million euros in 2025.",
    },
  ],
};
const esc = (s) =>
  String(s ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const json = (x) => JSON.stringify(x, null, 2);
async function api(path, options) {
  const r = await fetch(path, options);
  const data = await r.json();
  if (!r.ok)
    throw Error(
      data.detail instanceof Array
        ? data.detail.map((x) => x.msg).join("; ")
        : data.detail || r.statusText,
    );
  return data;
}
function nav(v) {
  view = v;
  document
    .querySelectorAll("nav button")
    .forEach((b) => b.classList.toggle("active", b.dataset.view === v));
  render();
}
document
  .querySelectorAll("nav button")
  .forEach((b) => (b.onclick = () => nav(b.dataset.view)));
function heading(k, title, lead) {
  return `<div class="kicker">${esc(k)}</div><h1>${esc(title)}</h1><p class="lead">${esc(lead)}</p>`;
}
function stat(n, label) {
  return `<div class="stat"><b>${esc(n)}</b><small>${esc(label)}</small></div>`;
}
function sourceEditor() {
  return form.sources
    .map(
      (s, i) =>
        `<div class="panel"><div class="actions"><strong>Source ${i + 1}</strong><button class="danger remove" data-i="${i}">Remove</button></div><label>Source ID</label><input class="sid" data-i="${i}" value="${esc(s.id)}"><label>Title</label><input class="stitle" data-i="${i}" value="${esc(s.title || "")}"><label>Document text</label><textarea class="stext" data-i="${i}">${esc(s.text)}</textarea></div>`,
    )
    .join("");
}
function readForm() {
  const response = document.querySelector("#response");
  if (response) form.response = response.value;
  document
    .querySelectorAll(".sid")
    .forEach((x) => (form.sources[+x.dataset.i].id = x.value));
  document
    .querySelectorAll(".stitle")
    .forEach((x) => (form.sources[+x.dataset.i].title = x.value));
  document
    .querySelectorAll(".stext")
    .forEach((x) => (form.sources[+x.dataset.i].text = x.value));
}
function highlighted(p) {
  const s = form.sources.find((x) => x.id === p.source_id)?.text;
  if (!s || s.slice(p.start, p.end) !== p.text) return esc(p.text);
  return `${esc(s.slice(Math.max(0, p.start - 90), p.start))}<mark>${esc(p.text)}</mark>${esc(s.slice(p.end, p.end + 90))}`;
}
function resultView(r) {
  if (!r) return "";
  return `<div class="stats">${stat(r.counts.SUPPORTED, "Supported")}${stat(r.counts.CONTRADICTED, "Contradicted")}${stat(r.counts.INSUFFICIENT, "Insufficient")}${stat((r.grounding_rate * 100).toFixed(0) + "%", "Grounding rate*")}</div><p class="muted">*Share of extracted claims supported by supplied sources; not a guarantee of real-world truth.</p><div class="actions"><button id="export">Export JSON</button><span class="mono">Result hash ${esc(r.result_hash.slice(0, 20))}… · ${esc(r.latency_ms)} ms</span></div>${r.claims.map((c, i) => `<section class="panel"><span class="chip ${c.verdict}">${c.verdict}</span><h2>${i + 1}. ${esc(c.claim.text)}</h2><p>${esc(c.explanation)} <span class="mono">${esc(c.reason_code)}</span></p><p class="muted">Original span: ${esc(c.claim.start)}–${esc(c.claim.end)} · ${esc(c.claim.method)} · ${esc(c.claim.warnings.join(", "))}</p>${c.evidence.map((e) => `<div class="evidence"><div><span class="chip ${e.relation === "SUPPORTS" ? "SUPPORTED" : e.relation === "CONTRADICTS" ? "CONTRADICTED" : "INSUFFICIENT"}">${esc(e.relation)}</span> <span class="mono">${esc(e.passage.source_id)} · ${esc(e.passage.start)}–${esc(e.passage.end)}</span></div><p>${highlighted(e.passage)}</p><details><summary>Scores and rules</summary><pre>${esc(json({ retrieval: e.retrieval, nli: e.nli, rule: e.rule }))}</pre></details></div>`).join("")}<details><summary>Decision trace</summary><pre>${esc(json(c.decision_trace))}</pre></details></section>`).join("")}<h2>Evidence graph</h2><div class="graph">${r.claims
    .map(
      (c) =>
        `<div class="node">Claim<br>${esc(c.claim.text)}</div><div class="arrow">→</div>${c.evidence
          .slice(0, 2)
          .map(
            (e) =>
              `<div class="node">${esc(e.relation)}<br>${esc(e.passage.source_id)}</div>`,
          )
          .join("")}`,
    )
    .join(
      "",
    )}</div><details><summary>Full provenance graph JSON</summary><pre>${esc(json(r.graph))}</pre></details>`;
}
function bindResults(r) {
  document.querySelector("#export")?.addEventListener("click", () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(
      new Blob([json(r)], { type: "application/json" }),
    );
    a.download = "veritas-result.json";
    a.click();
    URL.revokeObjectURL(a.href);
  });
}
function render() {
  if (view === "overview") {
    root.innerHTML = `<section class="hero"><div class="hero-copy"><div class="kicker">NINAD NAIK / APPLIED AI ENGINEERING</div><h1>When an answer sounds certain, <em>what does the evidence say?</em></h1><p class="lead">VERITAS breaks an answer into claims and checks each against the sources you provide. It shows the passage behind every decision and says when the evidence is insufficient.</p><div class="actions"><button class="primary" onclick="nav('playground')">Try the verifier ↗</button><button class="link-button" onclick="document.querySelector('#question').scrollIntoView()">Read the project ↓</button></div><p class="hero-note">CPU inference · Source relative · Source-relative verification</p></div><div class="flow-panel" aria-label="Verification pipeline diagram"><div class="flow-top"><span>VERITAS / PIPELINE</span><span>01—04</span></div><div class="flow-list"><div class="flow-step"><span>01</span><strong>LLM response</strong><small>Input text</small></div><div class="flow-step"><span>02</span><strong>Atomic claims</strong><small>Original spans retained</small></div><div class="flow-step"><span>03</span><strong>Source evidence</strong><small>Hybrid retrieval + NLI</small></div><div class="flow-step"><span>04</span><strong>Auditable verdicts</strong><small>Support · contradiction · abstention</small></div></div><div class="flow-bottom"><span>PRETRAINED · CPU · REPRODUCIBLE</span><span>VERSION 0.1</span></div></div></section><div id="headline"></div><section id="question" class="editorial-section"><div class="section-label"><span>01 / THE QUESTION</span><span>START HERE</span></div><div class="section-split"><h2>Fluent answers are easy. Evidence is harder.</h2><div><p>An answer can sound convincing while quietly changing a number, citing the wrong source, or combining facts that were never established together.</p><p>VERITAS asks a narrower question: <strong>does the supplied text actually support this claim?</strong> When it cannot justify support or contradiction, it abstains.</p></div></div><div class="feature-grid"><div class="feature"><span class="feature-number">01</span><h3>One claim at a time</h3><p>Simple compound responses are split into inspectable factual statements.</p></div><div class="feature"><span class="feature-number">02</span><h3>Evidence with provenance</h3><p>Retrieved passages keep their source identity and exact text offsets.</p></div><div class="feature"><span class="feature-number">03</span><h3>Room for uncertainty</h3><p>Weak or conflicting evidence leads to an insufficient verdict.</p></div></div></section><section class="editorial-section"><div class="section-label"><span>02 / HOW IT WORKS</span><span>INSPECT THE PIPELINE</span></div><div class="section-split"><h2>Every verdict has a trace.</h2><p>The verifier combines lexical and semantic retrieval with a local inference model. Conservative factual rules check numbers and locations. The result shows the evidence, scores, rules, and reason code.</p></div><div class="pipeline"><div class="pipeline-item"><b>01 · Extract</b><small>Claims and original spans</small></div><div class="pipeline-item"><b>02 · Index</b><small>Exact source passages</small></div><div class="pipeline-item"><b>03 · Retrieve</b><small>BM25 + MiniLM</small></div><div class="pipeline-item"><b>04 · Verify</b><small>DeBERTa NLI + rules</small></div><div class="pipeline-item"><b>05 · Explain</b><small>Verdict and provenance</small></div></div><div class="actions"><button class="primary" onclick="nav('playground')">Open playground ↗</button><button class="link-button" onclick="nav('benchmark')">See measured results ↗</button></div></section>`;
    Promise.all([
      api("/api/v1/benchmark/summary"),
      api("/api/v1/benchmark/confirmation/summary"),
      api("/api/v1/benchmark/hardening/summary"),
    ])
      .then(([x, c, hrun]) => {
        const h = document.querySelector("#headline");
        if (!h) return;
        h.innerHTML = `<div class="stats">${stat(x.dev_count + x.test_count + c.count, "Synthetic claims total")}${stat(x.dev_count + " + " + x.test_count, "Development + original test")}${stat(c.count, "Additional test claims")}${stat((hrun.experiments.full.macro_f1 * 100).toFixed(1) + "%", "Latest exploratory F1")}</div><p class="muted">Latest result reuses the second synthetic set after fixes. Zero observed false supports does not establish zero risk. <a href="#" onclick="event.preventDefault();nav('benchmark')">Inspect the evaluation ↗</a></p>`;
      })
      .catch(() => {});
    return;
  }
  if (view === "playground") {
    root.innerHTML =
      heading(
        "Interactive verification",
        "Playground",
        "Run VERITAS on a response and its source documents. Hosted runs may take longer on the first request.",
      ) +
      `<div class="grid"><div><div class="panel"><label>Example</label><select id="example"><option value="">Custom input</option>${examples.map((x, i) => `<option value="${i}">${esc(x.name)}</option>`).join("")}</select><label>LLM response</label><textarea id="response">${esc(form.response)}</textarea><div class="actions"><button id="add">Add source</button><button class="primary" id="verify">Verify response</button></div></div><div id="sources">${sourceEditor()}</div></div><div><div id="status"></div><div id="results">${resultView(last)}</div></div></div>`;
    document.querySelector("#example").onchange = (e) => {
      if (e.target.value === "") return;
      form = JSON.parse(JSON.stringify(examples[+e.target.value]));
      last = null;
      render();
    };
    document.querySelector("#add").onclick = () => {
      readForm();
      form.sources.push({ id: `source-${form.sources.length + 1}`, text: "" });
      render();
    };
    document.querySelectorAll(".remove").forEach(
      (b) =>
        (b.onclick = () => {
          readForm();
          form.sources.splice(+b.dataset.i, 1);
          render();
        }),
    );
    document.querySelector("#verify").onclick = async () => {
      readForm();
      const status = document.querySelector("#status");
      status.innerHTML =
        "<p>Running retrieval and NLI… a cold start may take longer.</p>";
      try {
        last = await api("/api/v1/verify", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(form),
        });
        status.innerHTML = "";
        document.querySelector("#results").innerHTML = resultView(last);
        bindResults(last);
      } catch (e) {
        status.innerHTML = `<div class="error">${esc(e.message)}</div>`;
      }
    };
    bindResults(last);
    return;
  }
  if (view === "benchmark") {
    root.innerHTML =
      heading(
        "Measured evaluation",
        "Benchmark explorer",
        "Two synthetic sets, kept separate so their results can be compared honestly.",
      ) + '<div id="bench">Loading…</div>';
    Promise.all([
      api("/api/v1/benchmark/summary"),
      api("/api/v1/benchmark/results"),
      api("/api/v1/benchmark/analysis"),
      api("/api/v1/benchmark/confirmation/summary"),
      api("/api/v1/benchmark/confirmation/results"),
      api("/api/v1/benchmark/hardening/summary"),
      api("/api/v1/benchmark/hardening/results"),
    ])
      .then(([s, rows, a, c, crows, hrun, hrows]) => {
        bench = { s, rows, c, crows, hrun, hrows };
        let html = `<div class="stats">${stat(s.test_count + s.dev_count + c.count, "Total synthetic claims")}${stat(s.dev_count, "Development")}${stat(s.test_count, "Original test")}${stat(c.count, "New confirmation")}</div>`;
        html += `<div class="panel"><div class="kicker">LATEST / EXPLORATORY RERUN</div><h2>After final rule fixes</h2><p>The same 150 confirmation claims were reused. The historical first pass and corrected run remain below. This score is not independent validation; the 10 remaining errors are inspectable in the sample selector.</p><div class="stats">${stat((hrun.experiments.full.macro_f1 * 100).toFixed(1) + "%", "Macro F1")}${stat((hrun.experiments.full.accuracy * 100).toFixed(1) + "%", "Accuracy")}${stat(hrun.failures.length, "Incorrect verdicts")}${stat("0 / " + hrun.experiments.full.false_support_denominator, "Observed false supports")}</div></div>`;
        html += `<div class="panel"><div class="kicker">SECOND SET / CORRECTED RERUN</div><h2>Confirmation on new cases</h2><p>${c.count} additional claims in ${c.family_count} families. Longer sources, distractors, conflicting revisions, and seven domains. First pass macro F1 was ${(c.initial_full_macro_f1 * 100).toFixed(1)}%; it exposed a numeric rule bug. The corrected rerun below is exploratory. Both sets are synthetic and author-created.</p><div class="stats">${stat((c.experiments.full.macro_f1 * 100).toFixed(1) + "%", "Corrected macro F1")}${stat((c.experiments.full.false_support_rate * 100).toFixed(1) + "%", "False support")}${stat((c.experiments.full.accuracy * 100).toFixed(1) + "%", "Accuracy")}${stat(c.failures.length, "Incorrect verdicts")}</div><table><tr><th>System</th><th>Macro F1</th><th>False support</th><th>Mean latency</th></tr>${Object.entries(
          c.experiments,
        )
          .map(
            ([name, m]) =>
              `<tr><td>${esc(name)}</td><td>${(m.macro_f1 * 100).toFixed(1)}%</td><td>${(m.false_support_rate * 100).toFixed(1)}%</td><td>${m.latency_ms.mean.toFixed(0)} ms</td></tr>`,
          )
          .join(
            "",
          )}</table><details><summary>Confusion matrix and domain breakdown</summary><pre>${esc(json({ labels: c.experiments.full.labels, matrix: c.experiments.full.confusion_matrix, domains: Object.fromEntries(Object.entries(c.per_domain_full).map(([d, m]) => [d, { count: m.count, macro_f1: m.macro_f1, false_support_rate: m.false_support_rate }])) }))}</pre></details></div>`;
        html += `<div class="kicker">ORIGINAL SET / EXPLORATORY</div><div class="stats">${stat(s.test_count, "Test claims")}${stat(s.dev_count, "Development claims")}${stat((s.experiments.full.macro_f1 * 100).toFixed(1) + "%", "Full macro F1")}${stat((s.experiments.full.false_support_rate * 100).toFixed(1) + "%", "False support")}</div>`;
        html += `<div class="panel"><h2>Original-set comparisons</h2><table><tr><th>System</th><th>Accuracy</th><th>Macro F1</th><th>False support</th><th>Latency mean*</th></tr>${Object.entries(
          s.experiments,
        )
          .map(
            ([k, v]) =>
              `<tr><td>${esc(k)}</td><td>${(v.accuracy * 100).toFixed(1)}%</td><td>${(v.macro_f1 * 100).toFixed(1)}%</td><td>${(v.false_support_rate * 100).toFixed(1)}%</td><td>${v.latency_ms.mean.toFixed(0)} ms</td></tr>`,
          )
          .join(
            "",
          )}</table><p class="muted">*The lexical baseline's recorded latency includes retrieval and NLI execution even though its prediction uses only lexical relevance.</p></div>`;
        html += `<div class="panel"><h2>Original-set confusion matrix</h2><pre>${esc(json({ labels: s.experiments.full.labels, matrix: s.experiments.full.confusion_matrix }))}</pre><p>Retrieval Recall@K ${(s.experiments.full.retrieval_recall_at_k * 100).toFixed(1)}% · MRR ${a.retrieval_mrr.toFixed(3)} · family bootstrap macro F1 interval ${(a.bootstrap.macro_f1_95pct[0] * 100).toFixed(1)}–${(a.bootstrap.macro_f1_95pct[1] * 100).toFixed(1)}%</p></div>`;
        html += `<div class="panel"><h2>Selective risk and coverage</h2><table><tr><th>Score threshold</th><th>Coverage</th><th>Risk</th></tr>${a.risk_coverage.map((x) => `<tr><td>${x.threshold}</td><td>${(x.coverage * 100).toFixed(1)}%</td><td>${x.selective_risk === null ? "—" : (x.selective_risk * 100).toFixed(1) + "%"}</td></tr>`).join("")}</table><p class="muted">NLI softmax scores are uncalibrated; this is a descriptive sensitivity analysis.</p></div>`;
        html += `<div class="panel"><h2>Inspect samples</h2><label>Dataset</label><select id="dataset"><option value="hardening">Latest rerun (150)</option><option value="confirmation">Archived corrected run (150)</option><option value="original">Original test (120)</option></select><label>Filter</label><select id="filter"><option>All</option><option>Correct</option><option>Incorrect</option></select><div id="samples"></div></div>`;
        document.querySelector("#bench").innerHTML = html;
        const show = () => {
          let f = document.querySelector("#filter").value;
          const selectedSet = document.querySelector("#dataset").value;
          const sampleRows =
            selectedSet === "hardening"
              ? hrows
              : selectedSet === "confirmation"
                ? crows
                : rows;
          document.querySelector("#samples").innerHTML = sampleRows
            .filter(
              (r) =>
                f === "All" || (f === "Correct") === (r.gold === r.prediction),
            )
            .map(
              (r) =>
                `<details><summary>${esc(r.sample_id)} · ${esc(r.perturbation || "")} · gold ${esc(r.gold)} · predicted ${esc(r.prediction)}</summary><p>${esc(r.result.claims[0]?.claim.text || "")}</p><pre>${esc(json(r.result.claims[0]?.evidence.slice(0, 2) || []))}</pre></details>`,
            )
            .join("");
        };
        document.querySelector("#filter").onchange = show;
        document.querySelector("#dataset").onchange = show;
        show();
      })
      .catch(
        (e) =>
          (document.querySelector("#bench").innerHTML =
            `<div class="error">${esc(e.message)}</div>`),
      );
    return;
  }
  if (view === "reliability") {
    root.innerHTML =
      heading(
        "Evidence sensitivity",
        "Reliability laboratory",
        "Modify evidence and rerun the same claim through the real verifier.",
      ) +
      `<div class="panel"><label>Transformation</label><select id="trans"><option value="remove">Remove evidence</option><option value="number">Change numerical value</option><option value="conflict">Inject conflicting source</option><option value="irrelevant">Add irrelevant text</option><option value="reorder">Reorder sources</option><option value="date">Change year</option></select><div class="actions"><button class="primary" id="runlab">Run before and after</button></div></div><div id="lab"></div>`;
    document.querySelector("#runlab").onclick = async () => {
      let box = document.querySelector("#lab");
      box.textContent = "Running both verifications…";
      try {
        let x = JSON.parse(JSON.stringify(examples[0] || form)),
          t = document.querySelector("#trans").value;
        if (t === "reorder")
          x.sources.push({
            id: "irrelevant",
            text: "The cafeteria serves tea on Fridays.",
          });
        let a = await api("/api/v1/verify", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(x),
        });
        if (t === "remove")
          x.sources[0].text =
            "The annual report contains general corporate information.";
        if (t === "number")
          x.sources[0].text = x.sources[0].text.replace(
            "8 million",
            "18 million",
          );
        if (t === "conflict")
          x.sources.push({
            id: "conflict",
            text: "Acme reported revenue of 18 million euros in 2025.",
          });
        if (t === "irrelevant")
          x.sources[0].text += " The cafeteria serves tea on Fridays.";
        if (t === "reorder") x.sources.reverse();
        if (t === "date")
          x.sources[0].text = x.sources[0].text.replace("2025", "2024");
        let b = await api("/api/v1/verify", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(x),
        });
        let expected = {
          remove: "INSUFFICIENT",
          number: "SUPPORTED",
          conflict: "INSUFFICIENT",
          irrelevant: "CONTRADICTED",
          reorder: "CONTRADICTED",
          date: "INSUFFICIENT",
        }[t];
        box.innerHTML = `<div class="grid"><div class="panel"><h2>Before</h2><span class="chip ${a.claims[0].verdict}">${a.claims[0].verdict}</span><pre>${esc(json(a.claims[0].evidence.map((e) => ({ text: e.passage.text, nli: e.nli, rule: e.rule }))))}</pre></div><div class="panel"><h2>After</h2><span class="chip ${b.claims[0].verdict}">${b.claims[0].verdict}</span><pre>${esc(json(b.claims[0].evidence.map((e) => ({ text: e.passage.text, nli: e.nli, rule: e.rule }))))}</pre></div></div><p>Transformation: ${esc(t)} · Expected ${esc(expected)} · Observed ${esc(b.claims[0].verdict)} · ${b.claims[0].verdict === expected ? "PASS" : "FAIL"}</p>`;
      } catch (e) {
        box.innerHTML = `<div class="error">${esc(e.message)}</div>`;
      }
    };
    return;
  }
  if (view === "failures") {
    root.innerHTML =
      heading(
        "Open failures",
        "Failure analysis",
        "Archived and current mismatches are shown separately, with decision traces.",
      ) + '<div id="fails">Loading…</div>';
    Promise.all([
      api("/api/v1/benchmark/failures"),
      api("/api/v1/benchmark/confirmation/results"),
      api("/api/v1/benchmark/hardening/results"),
    ])
      .then(([original, corrected, latest]) => {
        const groups = [
          ["Original exploratory run", original],
          [
            "Archived corrected run",
            corrected.filter((r) => r.gold !== r.prediction),
          ],
          [
            "Latest exploratory rerun",
            latest.filter((r) => r.gold !== r.prediction),
          ],
        ];
        document.querySelector("#fails").innerHTML = groups
          .map(
            ([label, rows]) =>
              `<h2>${esc(label)} · ${rows.length} errors</h2>` +
              rows
                .map(
                  (r) =>
                    `<section class="panel"><span class="mono">${esc(r.sample_id)} · ${esc(r.domain)} · ${esc(r.perturbation || "")}</span><h2>${esc(r.result.claims[0]?.claim.text)}</h2><p>Gold: <b>${esc(r.gold)}</b> · Predicted: <b>${esc(r.prediction)}</b></p><details><summary>Evidence and decision trace</summary><pre>${esc(json({ evidence: r.result.claims[0]?.evidence.slice(0, 2), trace: r.result.claims[0]?.decision_trace }))}</pre></details><p class="muted">Inspect source and scores to distinguish NLI, retrieval, and extraction errors.</p></section>`,
                )
                .join(""),
          )
          .join("");
      })
      .catch(
        (e) =>
          (document.querySelector("#fails").innerHTML =
            `<div class="error">${esc(e.message)}</div>`),
      );
    return;
  }
  if (view === "repro") {
    root.innerHTML =
      heading(
        "Local reproducibility",
        "Reproducibility",
        "Versioned inputs, fixed seed, model revision, and canonical result hashing support repeatable runs within a fixed environment.",
      ) +
      `<div class="panel"><h2>Commands</h2><pre>uv sync --extra dev --frozen\nuv run python scripts/download_models.py\nuv run python scripts/final_audit.py\nuv run pytest -q\nuv run uvicorn veritas.api:app --host 127.0.0.1 --port 8000</pre><p>Full benchmark scripts overwrite saved artifacts; copy them before rerunning. Historical code revisions are unavailable. NLI scores are uncalibrated. Result hashes exclude latency.</p><div id="metadata"></div></div>`;
    api("/api/v1/benchmark/summary")
      .then(
        (s) =>
          (document.querySelector("#metadata").innerHTML =
            `<h2>Measured run</h2><pre>${esc(json({ dataset: s.dataset, models: s.models, platform: s.platform, duration_s: s.duration_s }))}</pre>`),
      )
      .catch(() => {});
    return;
  }
}
api("/api/v1/examples")
  .then((x) => {
    examples = x;
    if (view === "playground") render();
  })
  .catch(() => {});
nav("overview");
