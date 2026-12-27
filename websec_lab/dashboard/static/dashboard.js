"use strict";

const $ = (id) => document.getElementById(id);
const publicDemo = document.documentElement.dataset.mode === "public";
const source = {
  assessment: publicDemo ? "./data/assessment.json" : "/api/assessment",
  report: publicDemo ? "./data/security-assessment.md" : "/api/report"
};
const pages = {
  overview: "Overview",
  findings: "Findings",
  remediation: "Remediation",
  results: "Assessment results",
  reports: "Reports"
};
const severityLevels = ["critical", "high", "medium", "low", "info", "unrated"];
const outcomes = ["resolved", "persistent", "regression", "unchanged", "inconclusive"];
const language = "en-GB";
let reportData = null;
let requestNumber = 0;
let viewNumber = 0;

function el(tag, className = "", ...children) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  for (const child of children.flat()) {
    if (child === null || child === undefined) continue;
    node.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return node;
}
function titleCase(value) {
  return String(value).replaceAll("_", " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
}
function dateTime(value) {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "Unavailable" : new Intl.DateTimeFormat(
    language, { dateStyle: "medium", timeStyle: "short", timeZoneName: undefined }
  ).format(date);
}
function pill(value) {
  const allowed = ["pass", "fail", "error", "not_applicable", ...outcomes, ...severityLevels];
  const kind = allowed.includes(value) ? value : "unrated";
  return el("span", "pill pill-" + kind, titleCase(value || "unrated"));
}
function link(text, href, className = "panel-link") {
  const a = el("a", className, text);
  a.href = href;
  return a;
}
function heading(parent, title, description, data, overview = false) {
  const summary = data.summary;
  const stats = overview
    ? el("div", "date-box", el("strong", "", `${summary.total_checks} checks evaluated`),
        summary.regressions === 0 ? "No regressions" : `${summary.regressions} regressions`,
        summary.inconclusive ? el("div", "", `${summary.inconclusive} inconclusive`) : null)
    : el("div", "date-box", "Retest recorded (local time)", el("strong", "", dateTime(data.retest_at)));
  parent.append(el("div", "page-header",
    el("div", "heading-group", el("h1", "", title), el("p", "subtitle", description)),
    stats
  ));
}
function panel(title, subtitle, action) {
  const box = el("section", "panel");
  box.append(el("div", "panel-head",
    el("div", "", el("h2", "", title), subtitle ? el("p", "", subtitle) : null),
    action
  ));
  return box;
}
function metric(label, number, note, className = "") {
  return el("div", "metric",
    el("div", "metric-label", label),
    el("div", "metric-value " + className, number),
    el("div", "metric-note", note)
  );
}
function findings(data) {
  return data.checks.filter(({ before, after }) => before.status === "fail" || after.status === "fail");
}
function severity(item) {
  const assessment = item.after.status === "fail" ? item.after : item.before;
  return assessment.severity || "unrated";
}
function counts(data, phase) {
  const checks = data.checks.map((item) => item[phase]);
  const pass = checks.filter((check) => check.status === "pass").length;
  const fail = checks.filter((check) => check.status === "fail").length;
  return { pass, fail, other: checks.length - pass - fail, total: checks.length };
}
function traceNode(status, resolved = false) {
  const safe = ["pass", "fail", "error", "not_applicable"].includes(status) ? status : "error";
  const mark = safe === "pass" ? "✓" : safe === "fail" ? "×" : safe === "error" ? "!" : "–";
  const node = el("span", "trace-node node-" + (resolved ? "resolved" : safe), mark);
  node.setAttribute("aria-hidden", "true");
  return node;
}
function traceLegend(data) {
  const row = el("div", "trace-legend");
  const entries = [["Passed", "pass", false], ["Failed", "fail", false], ["Resolved", "pass", true]];
  const statuses = data.checks.flatMap(({ before, after }) => [before.status, after.status]);
  if (statuses.includes("error")) entries.push(["Error", "error", false]);
  if (statuses.includes("not_applicable")) entries.push(["Not applicable", "not_applicable", false]);
  for (const [label, status, resolved] of entries) {
    row.append(el("span", "trace-legend-item", traceNode(status, resolved), label));
  }
  return row;
}
function traceTotal(label, c) {
  return el("div", "trace-total", el("div", "trace-label", label),
    el("span", "trace-number", `${c.pass} / ${c.total} `, el("em", "", "passed")));
}
function assessmentTrace(data) {
  const section = el("section", "trace-panel");
  section.append(el("div", "panel-head", el("h2", "", "Assessment trace"), traceLegend(data)));
  const chart = el("div", "trace-chart");
  chart.append(el("div", "trace-columns", el("div"), traceTotal("Baseline", counts(data, "before")), traceTotal("Retest", counts(data, "after"))));
  const order = { unchanged: 0, resolved: 1, persistent: 2, regression: 3, inconclusive: 4 };
  const ordered = [...data.checks].sort((a,b) => (order[a.outcome] ?? 9) - (order[b.outcome] ?? 9));
  for (const item of ordered) {
    const row = el("button", "trace-row outcome-" + (outcomes.includes(item.outcome) ? item.outcome : "inconclusive"),
      el("span", "trace-id", item.before.check_id),
      el("span", "trace-track", traceNode(item.before.status)),
      el("span", "trace-finish", traceNode(item.after.status, item.outcome === "resolved"))
    );
    row.type = "button";
    row.title = item.before.title + " · " + titleCase(item.outcome);
    row.setAttribute("aria-label", `${item.before.check_id}: ${item.before.title}; baseline ${titleCase(item.before.status)}, retest ${titleCase(item.after.status)}, ${titleCase(item.outcome)}. View details.`);
    row.addEventListener("click", () => showDetails(item));
    chart.append(row);
  }
  section.append(chart);
  return section;
}
function findingProfile(data) {
  const summary = data.summary;
  const section = el("section", "finding-profile", el("h2", "", "Finding profile"));
  section.append(el("div", "profile-headline",
    el("div", "profile-number", String(summary.resolved).padStart(2, "0")),
    el("div", "profile-copy", el("strong", "", "Findings resolved"), el("span", "", `${summary.retest_findings} remaining`))
  ));
  const baseline = data.checks.filter(({ before }) => before.status === "fail");
  const values = severityLevels.map(level => ({ level, count: baseline.filter(({ before }) => (before.severity || "unrated") === level).length }));
  const maxCount = Math.max(0, ...values.map(({ count }) => count));
  const slots = Math.min(12, Math.max(6, maxCount));
  const distribution = el("div", "profile-distribution", el("div", "eyebrow", "Baseline severity distribution"));
  for (const {level, count} of values) {
    if (level === "unrated" && !count) continue;
    const dots = el("div", "dot-group rank-" + level);
    dots.setAttribute("aria-hidden", "true");
    const filled = maxCount > slots ? Math.round(count / maxCount * slots) : count;
    for (let i = 0; i < slots; i++) dots.append(el("span", "rank-dot" + (i < filled ? " filled" : "")));
    distribution.append(el("div", "severity-row", titleCase(level), el("strong", "", count), dots));
  }
  if (maxCount > slots) distribution.append(el("p", "profile-note", "Dot lengths are scaled; numbers show exact counts."));
  section.append(distribution);
  return section;
}
function showDetails(item) {
  $("detail-title").textContent = item.before.title;
  const details = el("dl", "scope-data");
  for (const [label, value] of [
    ["Check identifier", item.before.check_id],
    ["Endpoint", item.before.endpoint],
    ["Category", item.before.category],
    ["Reference", item.before.reference],
    ["Baseline severity", item.before.severity ? titleCase(item.before.severity) : "Not rated"],
    ["Retest severity", item.after.severity ? titleCase(item.after.severity) : "Not rated"]
  ]) {
    details.append(el("div", "", el("dt", "", label), el("dd", "", value)));
  }
  $("detail-body").replaceChildren(details, evidenceCard(item, false));
  $("detail").showModal();
}
function detailButton(item) {
  const button = el("button", "register-open", "+");
  button.type = "button";
  button.title = "View details";
  button.setAttribute("aria-label", "View details for " + item.before.check_id);
  button.addEventListener("click", () => showDetails(item));
  return button;
}
function dataTable(items, showSeverity = false) {
  if (!items.length) return el("p", "empty", "No checks match the selected criteria.");
  const columns = ["", "Check", "Endpoint", ...(showSeverity ? ["Severity"] : []), "Baseline → Retest", "Outcome"];
  const head = el("thead", "", el("tr", "", columns.map((col, i) => {
    const th = el("th", i === 0 ? "register-action" : "", col);
    th.scope = "col";
    if (i === 0) th.setAttribute("aria-label", "Details");
    return th;
  })));
  const body = el("tbody");
  for (const item of items) {
    const before = item.before;
    body.append(el("tr", "",
      el("td", "register-action", detailButton(item)),
      el("td", "", el("div", "check-heading", el("span", "mono", before.check_id), el("span", "check-name", before.title)), el("div", "check-sub", before.reference)),
      el("td", "mono", before.endpoint),
      showSeverity ? el("td", "", pill(severity(item))) : null,
      el("td", "", el("div", "register-transition", pill(before.status), el("span", "register-arrow", "→"), pill(item.after.status))),
      el("td", "", pill(item.outcome))
    ));
  }
  return el("div", "table-wrap", el("table", "", head, body));
}
function overview(root, data) {
  heading(root, "Assessment overview", data.target + " · " + dateTime(data.retest_at), data, true);
  root.append(el("div", "editorial-grid", assessmentTrace(data), findingProfile(data)));
  const table = panel("Finding register", null, link("View all findings →", "#findings"));
  table.className = "finding-register";
  const items = findings(data);
  table.append(items.length ? dataTable(items.slice(0, 5), true) : el("p", "empty", "No failed checks in either recorded assessment."));
  root.append(table);
}
function control(label, input, className = "") {
  return el("label", "control " + className, label, input);
}
function selectBox(options) {
  const select = el("select");
  for (const [value, label] of options) {
    const option = el("option", "", label);
    option.value = value;
    select.append(option);
  }
  return select;
}
function matchesSearch(item, query) {
  return [item.before.check_id, item.before.title, item.before.endpoint, item.before.category, item.before.reference]
    .join(" ").toLowerCase().includes(query);
}
function findingReading(item) {
  if (!item) return el("p", "empty", "No finding matches the selected filters. Change or clear the filters to review its evidence.");
  const before = item.before;
  const header = el("div", "reading-header",
    el("div", "", el("span", "reading-ident", before.check_id), el("h3", "", before.title)),
    pill(item.outcome));
  const metadata = el("dl", "scope-data");
  for (const [label, value] of [
    ["Endpoint", before.endpoint],
    ["OWASP reference", before.reference],
    ["Category", before.category],
    ["Finding severity", titleCase(severity(item))]
  ]) {
    metadata.append(el("div", "", el("dt", "", label), el("dd", "", value)));
  }
  return el("div", "", header, metadata, evidenceCard(item, false));
}
function findingsDossier(root, data) {
  heading(root, "Security findings", "Review observed failures, severity, and supporting evidence.", data);
  const items = findings(data);
  const search = el("input");
  search.type = "search";
  search.placeholder = "Search ID, title, endpoint, category…";
  const outcome = selectBox([["", "All outcomes"], ...outcomes.map((item) => [item, titleCase(item)])]);
  const risk = selectBox([["", "All severities"], ...severityLevels.map((item) => [item, titleCase(item)])]);
  const filter = el("div", "filters", control("Search findings", search, "search"),
    control("Outcome", outcome), control("Severity", risk));
  const count = el("p", "count-line");
  count.setAttribute("aria-live", "polite");
  const list = el("div", "file-entries");
  list.setAttribute("role", "group");
  list.setAttribute("aria-label", "Finding files");
  const reading = el("section", "dossier-reading");
  reading.setAttribute("aria-label", "Selected finding evidence");
  const fileList = el("aside", "dossier-file-list", el("p", "file-list-heading", "Finding register"), list);
  let selectedId = null;
  let visible = [];
  let buttons = new Map();

  function selectItem(item) {
    selectedId = item ? item.before.check_id : null;
    for (const [id, button] of buttons) button.setAttribute("aria-pressed", String(id === selectedId));
    reading.replaceChildren(findingReading(item));
  }

  function applyFilters() {
    const query = search.value.trim().toLowerCase();
    visible = items.filter(item => (!query || matchesSearch(item, query))
      && (!outcome.value || item.outcome === outcome.value)
      && (!risk.value || severity(item) === risk.value));
    count.textContent = `${visible.length} of ${items.length} findings`;
    const retained = visible.find(item => item.before.check_id === selectedId) || visible[0] || null;
    buttons = new Map();
    const entries = visible.map(item => {
      const button = el("button", "file-entry",
        el("span", "mono", item.before.check_id),
        el("span", "file-direction", "›"),
        el("span", "file-title", item.before.title),
        el("span", "file-status", pill(severity(item)), pill(item.outcome))
      );
      button.type = "button";
      button.setAttribute("aria-label", `Review ${item.before.check_id}: ${item.before.title}`);
      button.addEventListener("click", () => selectItem(item));
      buttons.set(item.before.check_id, button);
      return button;
    });
    list.replaceChildren(...(entries.length ? entries : [el("p", "empty", "No matching findings.")]));
    selectItem(retained);
  }
  search.addEventListener("input", applyFilters);
  outcome.addEventListener("change", applyFilters);
  risk.addEventListener("change", applyFilters);
  const section = panel("Finding dossier", null);
  section.className += " finding-dossier";
  section.append(filter, count, el("div", "dossier-split", fileList, reading));
  root.append(section);
  applyFilters();
}
function filteredTable(root, data, mode) {
  const onlyFindings = mode === "findings";
  heading(root, onlyFindings ? "Security findings" : "Assessment results",
    onlyFindings ? "Review observed failures, severity, and supporting evidence." : "Inspect every evaluated security requirement.", data);
  const items = onlyFindings ? findings(data) : data.checks;
  const search = el("input");
  search.type = "search";
  search.placeholder = "Search ID, title, endpoint, category…";
  const outcome = selectBox([["", "All outcomes"], ...outcomes.map((item) => [item, titleCase(item)])]);
  const second = onlyFindings
    ? selectBox([["", "All severities"], ...severityLevels.map((item) => [item, titleCase(item)])])
    : selectBox([["", "All retest statuses"], ...["pass", "fail", "error", "not_applicable"].map((item) => [item, titleCase(item)])]);
  const filter = el("div", "filters", control("Search checks", search, "search"),
    control("Outcome", outcome), control(onlyFindings ? "Severity" : "Retest status", second));
  const count = el("p", "count-line");
  count.setAttribute("aria-live", "polite");
  const table = el("div");
  function applyFilters() {
    const query = search.value.trim().toLowerCase();
    const filtered = items.filter((item) => {
      const field = [item.before.check_id, item.before.title, item.before.endpoint, item.before.category, item.before.reference].join(" ").toLowerCase();
      return (!query || field.includes(query))
        && (!outcome.value || item.outcome === outcome.value)
        && (!second.value || (onlyFindings ? severity(item) : item.after.status) === second.value);
    });
    count.textContent = `${filtered.length} of ${items.length} ${onlyFindings ? "findings" : "checks"}`;
    table.replaceChildren(dataTable(filtered, onlyFindings));
  }
  search.addEventListener("input", applyFilters);
  outcome.addEventListener("change", applyFilters);
  second.addEventListener("change", applyFilters);
  const section = panel(onlyFindings ? "Finding inventory" : "Check catalog", null);
  section.append(filter, count, table);
  root.append(section);
  applyFilters();
}
function evidenceCard(item, includeHeader = true) {
  const card = el("div", "remediation-card");
  if (includeHeader) {
    card.append(el("div", "remediation-head",
      el("div", "", el("span", "mono", item.before.check_id + " · " + item.before.reference), el("h3", "", item.before.title)),
      pill(item.outcome)
    ));
  } else {
    card.append(el("div", "remediation-head", el("h3", "", "Assessment comparison"), pill(item.outcome)));
  }
  card.append(el("div", "evidence-grid",
    el("section", "evidence", el("div", "evidence-label", "Baseline evidence", pill(item.before.status)), el("p", "", item.before.evidence)),
    el("section", "evidence", el("div", "evidence-label", "Retest evidence", pill(item.after.status)), el("p", "", item.after.evidence))
  ));
  card.append(el("p", "recommendation", el("strong", "", "Recommended remediation: "), item.after.status === "fail" ? item.after.recommendation : item.before.recommendation));
  return card;
}
function remediation(root, data) {
  heading(root, "Remediation validation", "Compare original evidence with recorded retest observations.", data);
  const s = data.summary;
  root.append(el("div", "metrics",
    metric("Resolved", s.resolved, "Fail → pass", "good-text"),
    metric("Persistent", s.persistent, "Fail → fail", s.persistent ? "bad-text" : ""),
    metric("Regressions", s.regressions, "Pass → fail", s.regressions ? "bad-text" : ""),
    metric("Inconclusive", s.inconclusive, "Requires further review", s.inconclusive ? "warning-text" : "")
  ));
  const section = panel("Remediation evidence", "Findings and inconclusive comparisons");
  const list = el("div", "outcome-list");
  const items = data.checks.filter((item) => item.outcome !== "unchanged");
  const selector = selectBox([["", "All remediation outcomes"], ...outcomes.filter((x) => x !== "unchanged").map((x) => [x, titleCase(x)])]);
  function render() {
    const selected = items.filter((item) => !selector.value || item.outcome === selector.value);
    list.replaceChildren(...(selected.length ? selected.map((item) => evidenceCard(item)) : [el("p", "empty", "No comparisons match this outcome.")]));
  }
  section.append(el("div", "filters", control("Outcome", selector)), list);
  selector.addEventListener("change", render);
  root.append(section);
  render();
}
async function reports(root, data, viewToken) {
  heading(root, "Assessment reports", "Export the recorded findings and remediation comparison.", data);
  const section = panel("Security assessment report", "Generated from the recorded baseline and retest reports");
  const json = link("↓ Download comparison JSON", source.assessment, "button secondary");
  json.download = "comparison.json";
  const markdown = link("↓ Download Markdown", source.report, "button primary");
  markdown.download = "security-assessment.md";
  section.append(el("div", "report-actions", markdown, json));
  const metadata = el("dl", "scope-data",
    el("div", "", el("dt", "", "Baseline recorded (local time)"), el("dd", "", dateTime(data.baseline_at))),
    el("div", "", el("dt", "", "Retest recorded (local time)"), el("dd", "", dateTime(data.retest_at))));
  const preview = el("pre", "report-preview", "Loading report preview…");
  section.append(metadata, preview);
  root.append(section);
  try {
    const response = await fetch(source.report, { cache: "no-store" });
    if (!response.ok) throw new Error("Report unavailable");
    const text = await response.text();
    if (viewToken === viewNumber) preview.textContent = text;
  } catch {
    if (viewToken === viewNumber) preview.textContent = "The report preview could not be loaded. Refresh the assessment data and try again.";
  }
}
function currentPage() {
  const key = location.hash.slice(1);
  return Object.prototype.hasOwnProperty.call(pages, key) ? key : "overview";
}
function renderPage() {
  if (!reportData) return;
  const viewToken = ++viewNumber;
  const page = currentPage();
  for (const a of $("navigation").querySelectorAll("[data-page]")) {
    if (a.dataset.page === page) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  }
  if ($("detail").open) $("detail").close();
  const content = $("content");
  content.replaceChildren();
  if (page === "overview") overview(content, reportData);
  else if (page === "findings") findingsDossier(content, reportData);
  else if (page === "results") filteredTable(content, reportData, page);
  else if (page === "remediation") remediation(content, reportData);
  else if (page === "reports") reports(content, reportData, viewToken);
}
function setConnection(kind, text) {
  $("connection").className = "connection " + kind;
  $("connection").querySelector("span").textContent = text;
}
function updateIndex(data) {
  const values = data ? {
    "index-overview": `${counts(data, "before").pass} → ${counts(data, "after").pass} passed`,
    "index-findings": `${findings(data).length} observed`,
    "index-remediation": `${data.summary.resolved} resolved`,
    "index-results": `${data.summary.total_checks} checks`
  } : {};
  for (const id of ["index-overview", "index-findings", "index-remediation", "index-results"]) {
    const node = $(id);
    node.hidden = !data;
    node.textContent = data ? values[id] : "";
  }
}
async function loadAssessment() {
  const request = ++requestNumber;
  reportData = null;
  updateIndex(null);
  ++viewNumber;
  $("refresh").disabled = true;
  $("state").hidden = false;
  $("state").className = "state";
  $("state").textContent = "Loading baseline and retest reports…";
  $("content").hidden = true;
  $("content").replaceChildren();
  if ($("detail").open) $("detail").close();
  setConnection("", "Loading reports");
  try {
    const response = await fetch(source.assessment, { cache: "no-store" });
    if (!response.ok) throw new Error("HTTP " + response.status);
    const data = await response.json();
    if (!data.summary || !Array.isArray(data.checks) || !data.checks.length) throw new Error("Invalid assessment");
    if (request !== requestNumber) return;
    reportData = data;
    updateIndex(data);
    $("state").hidden = true;
    $("content").hidden = false;
    setConnection("ready", publicDemo ? "Public demo" : "Local lab");
    renderPage();
  } catch {
    if (request !== requestNumber) return;
    reportData = null;
    updateIndex(null);
    $("content").hidden = true;
    $("state").hidden = false;
    $("state").className = "state error";
    $("state").textContent = publicDemo
      ? "The published assessment data could not be loaded. Select Refresh data to retry."
      : "Assessment data is unavailable. Check that the baseline and retest JSON reports exist and are compatible, then select Refresh data.";
    setConnection("error", "Reports unavailable");
  } finally {
    if (request === requestNumber) $("refresh").disabled = false;
  }
}
$("refresh").addEventListener("click", loadAssessment);
$("close-detail").addEventListener("click", () => $("detail").close());
window.addEventListener("hashchange", () => { renderPage(); window.scrollTo(0, 0); });
loadAssessment();
