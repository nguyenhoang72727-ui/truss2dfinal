"use strict";
/* Mỗi cửa sổ công cụ là một "section" chọn bằng hash: tools.html#manual ... */
const SECTIONS = {
  tolerances: { title: "tw.tolerances_title", tabs: ["settings"], apply: true },
  manual: { title: "tb.manual", tabs: ["manual-input", "manual"], apply: true },
  verification: { title: "tb.verification", tabs: ["summary", "residual", "balance", "matrix"] },
  results: { title: "tw.results_title", tabs: ["stress", "displacements", "stiffness"] },
  force: { title: "tb.force", tabs: ["plot"] },
};
const LOCAL_TITLES = { settings: "tb.tolerances", "manual-input": "tw.reference_input", plot: "tb.force" };

const Workbench = {
  report: null, method: "auto", manual: [], settings: {}, ticket: 0, timer: null,
  defaults: { residual_atol: 1e-6, residual_rtol: 1e-9, manual_atol: 1e-3, manual_rtol: 1e-4, condition_limit: 1e7, moment_atol: 1e-6 },
  $(id) { return document.getElementById(id); },

  tr(key, params) { return this.source().t(key, params); },
  applyLanguage() {
    this.lang = this.source().lang;
    document.title = this.tr(this.sec.title);
    this.$("tools-title").textContent = document.title;
    this.$("calculate").textContent = this.tr("tw.apply");
  },

  source() {
    if (!window.opener || window.opener.closed) throw new Error("Keep the main application open.");
    return window.opener.App;
  },
  notify(text, error = false) { this.$("tool-status").textContent = text; this.$("tool-status").className = error ? "error" : ""; },

  loadOwned() {
    const truss = this.source().truss;
    this.method = truss.analysis_method || "auto";
    this.manual = structuredClone(truss.manual || []);
    this.settings = { ...this.defaults, ...truss.verification_settings };
  },

  async init() {
    const parent = this.source();
    const key = location.hash.slice(1);
    this.key = SECTIONS[key] ? key : "verification";
    this.sec = SECTIONS[this.key];
    this.active = this.sec.tabs[0];
    this.applyLanguage();
    this.loadOwned();
    const apply = this.$("calculate");
    apply.hidden = !this.sec.apply;
    apply.onclick = () => this.analyze(true);
    parent.toolWindows = parent.toolWindows || {};
    parent.toolWindows[this.key] = window;
    window.addEventListener("message", (event) => {
      if (event.origin !== location.origin || event.source !== window.opener ||
          !["truss-changed", "truss-replaced", "truss-language"].includes(event.data)) return;
      if (event.data === "truss-language") {
        this.applyLanguage();
        this.analyze(false);
        return;
      }
      if (event.data === "truss-replaced") this.loadOwned();
      this.invalidate();
      clearTimeout(this.timer); this.timer = setTimeout(() => this.analyze(false), 400);
    });
    await this.analyze(false);
  },

  invalidate() {
    this.ticket++; this.report = null;
    this.$("calculate").disabled = true;
    this.notify(this.tr("tw.stale"));
    if (!["manual-input", "settings"].includes(this.active)) this.$("tool-content").replaceChildren();
  },

  /* Dữ liệu gửi đi: mô hình của cửa sổ chính; chỉ ghi đè phần mà cửa sổ này sở hữu. */
  data() {
    const base = structuredClone(this.source().truss);
    if (this.key === "tolerances") { base.analysis_method = this.method; base.verification_settings = { ...this.settings }; }
    if (this.key === "manual") base.manual = structuredClone(this.manual);
    return base;
  },

  async analyze(apply) {
    const ticket = ++this.ticket;
    try {
      const data = this.data();
      if (apply) await this.source().replaceFromTools(data, true, true);
      const report = await Api.post(`/api/tools/analyze?lang=${encodeURIComponent(this.lang)}`, data);
      if (ticket !== this.ticket) return false;
      this.report = report;
      this.$("calculate").disabled = !report.valid;
      this.notify([this.tr(`status.${report.analysis.status}`), `${this.tr("tw.reliable")}: ${report.analysis.reliable}`, ...report.issues].join("\n"), !report.analysis.reliable);
    } catch (e) {
      if (ticket === this.ticket) { this.report = null; this.notify(e.message, true); }
      return false;
    }
  },

  render() {
    const tabs = this.$("tool-tabs"); tabs.replaceChildren();
    tabs.hidden = this.sec.tabs.length < 2;
    for (const key of this.sec.tabs) {
      const button = document.createElement("button");
      button.textContent = LOCAL_TITLES[key] ? this.tr(LOCAL_TITLES[key]) : this.report?.tables?.[key]?.title || key;
      button.setAttribute("aria-selected", String(key === this.active));
      button.onclick = () => { this.active = key; this.render(); };
      tabs.append(button);
    }
    const root = this.$("tool-content"); root.replaceChildren();
    if (this.active === "manual-input") return this.renderManual(root);
    if (this.active === "settings") return this.renderSettings(root);
    if (this.active === "plot") {
      if (!this.plotSvg) {
        this.plotSvg = document.createElementNS(SVG_NS, "svg"); this.plotSvg.id = "force-canvas";
        this.plotRenderer = new Renderer(this.plotSvg, null);
      }
      root.append(this.plotSvg); this.plotRenderer.show(this.report?.scene || null); return;
    }
    const data = this.report?.tables[this.active]; if (!data) return;
    const table = document.createElement("table"); const header = table.createTHead().insertRow();
    for (const label of data.columns) { const cell = document.createElement("th"); cell.textContent = label; header.append(cell); }
    const body = table.createTBody();
    for (const row of data.rows) { const tr = body.insertRow(); for (const value of row) tr.insertCell().textContent = value === null ? "N/A" : String(value); }
    root.append(table);
  },

  renderManual(root) {
    const note = document.createElement("p");
    note.textContent = this.tr("tw.settings_note");
    root.append(note);
    const table = document.createElement("table"); const columns = ["kind", "id", "axis", "value", "unit"];
    const header = table.createTHead().insertRow(); for (const c of columns) header.insertCell().textContent = c;
    const body = table.createTBody();
    this.manual.forEach((row, index) => {
      const tr = body.insertRow();
      for (const key of columns) {
        const input = document.createElement("input"); input.type = "text"; input.value = row[key] ?? "";
        input.setAttribute("aria-label", `${key} ${index + 1}`);
        input.oninput = () => { row[key] = input.value; this.$("calculate").disabled = false; };
        tr.insertCell().append(input);
      }
      const del = document.createElement("button"); del.textContent = "×";
      del.onclick = () => { this.manual.splice(index, 1); this.$("calculate").disabled = false; this.render(); };
      tr.insertCell().append(del);
    });
    root.append(table);
    const add = document.createElement("button"); add.textContent = this.tr("tw.add_reference");
    add.onclick = () => { this.manual.push({ kind: "member", id: "", axis: "", value: "", unit: "N" }); this.$("calculate").disabled = false; this.render(); };
    root.append(add);
  },

  renderSettings(root) {
    const methodLabel = document.createElement("label"), methodText = document.createElement("span"), methodSelect = document.createElement("select");
    methodText.textContent = this.tr("tw.method");
    for (const method of ["auto", "equilibrium", "stiffness"]) methodSelect.add(new Option(method, method, false, method === this.method));
    methodSelect.onchange = () => { this.method = methodSelect.value; this.$("calculate").disabled = false; };
    methodLabel.append(methodText, methodSelect); root.append(methodLabel);
    for (const [key, value] of Object.entries(this.settings)) {
      const label = document.createElement("label"), span = document.createElement("span"), input = document.createElement("input");
      span.textContent = key + (key === "moment_atol" ? " (N m)" : key.endsWith("atol") ? " (N)" : "");
      input.type = "text"; input.value = value;
      input.oninput = () => {
        const raw = input.value.trim().replace(",", ".");
        this.settings[key] = raw !== "" && Number.isFinite(Number(raw)) ? Number(raw) : null;
        this.$("calculate").disabled = false;
      };
      label.append(span, input); root.append(label);
    }
    const note = document.createElement("p"); note.textContent = "manual_atol: 0.001 N = 0.000001 kN. Apply with the Apply button."; root.append(note);
  },
};
Workbench.init().catch((e) => Workbench.notify(e.message, true));