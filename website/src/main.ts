import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Atom { s: string; x: number; y: number }
interface Graph { id: string; nodes: Atom[]; edges: [number, number][] }
interface Pair { i: number; j: number; ged: number; seconds: number; sim: number; a: Graph; b: Graph }
interface Run { seed: number; mode: string; val_mse: number }
type Data = StudyData & { pairs: Pair[]; runs: Run[]; saved_pair: number; labels_sha256: string };

const PREFS = "study-093-bench";
const SVG = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends Element = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>, text?: string): SVGElementTagNameMap[K] {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function molecule(g: Graph): SVGSVGElement {
  const xs = g.nodes.map((n) => n.x), ys = g.nodes.map((n) => n.y);
  const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
  const W = 160, H = 120, pad = 16;
  const k = Math.min((W - 2 * pad) / Math.max(maxX - minX, 0.01), (H - 2 * pad) / Math.max(maxY - minY, 0.01), 30);
  const sx = (x: number) => W / 2 + (x - (minX + maxX) / 2) * k;
  const sy = (y: number) => H / 2 - (y - (minY + maxY) / 2) * k;
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, class: "mol", role: "img" });
  const counts: Record<string, number> = {};
  g.nodes.forEach((n) => { counts[n.s] = (counts[n.s] || 0) + 1; });
  const formula = Object.entries(counts).sort().map(([s, c]) => (c > 1 ? `${s}${c}` : s)).join(" ");
  svg.setAttribute("aria-label", `${g.id}: ${g.nodes.length} atoms (${formula}), ${g.edges.length} bonds`);
  for (const [a, b] of g.edges) svg.append(el("line", { x1: sx(g.nodes[a].x), y1: sy(g.nodes[a].y), x2: sx(g.nodes[b].x), y2: sy(g.nodes[b].y), class: "bond" }));
  for (const n of g.nodes) {
    if (n.s === "C") { svg.append(el("circle", { cx: sx(n.x), cy: sy(n.y), r: 2.5, class: "carbon" })); continue; }
    svg.append(el("circle", { cx: sx(n.x), cy: sy(n.y), r: 8, class: "atom-bg" }));
    svg.append(el("text", { x: sx(n.x), y: sy(n.y), class: n.s === "O" ? "atom oxygen" : "atom" }, n.s));
  }
  return svg;
}

function drawPair(target: HTMLElement, p: Pair): void {
  target.replaceChildren();
  for (const g of [p.a, p.b]) {
    const wrap = document.createElement("div");
    wrap.className = "mol-cell";
    const name = document.createElement("p");
    name.className = "mono small";
    name.textContent = g.id;
    wrap.append(molecule(g), name);
    target.append(wrap);
  }
}

function drawTally(target: HTMLElement, ged: number, shown = ged): void {
  target.replaceChildren();
  for (let i = 0; i < ged; i++) {
    const s = document.createElement("span");
    s.className = i < shown ? "stroke on" : "stroke";
    if (i % 5 === 4) s.classList.add("group-end");
    target.append(s);
  }
}

function pairLabel(p: Pair): string {
  return `${p.a.id} and ${p.b.id}, GED ${p.ged}`;
}

function evidence(target: HTMLElement, p: Pair): void {
  const rows: [string, string][] = [
    ["Graphs", `${p.a.id} (${p.a.nodes.length} atoms) and ${p.b.id} (${p.b.nodes.length} atoms)`],
    ["Exact GED", `${p.ged} edits`],
    ["Similarity label", `${p.sim.toFixed(4)} = exp(-${p.ged} / ${((p.a.nodes.length + p.b.nodes.length) / 2).toFixed(1)})`],
    ["Solver time", `${p.seconds.toFixed(2)} s`],
    ["Split", "validation, kept (solved within the time limit)"],
  ];
  target.replaceChildren(...rows.flatMap(([k, v]) => {
    const dt = document.createElement("dt"); dt.textContent = k;
    const dd = document.createElement("dd"); dd.textContent = v;
    return [dt, dd];
  }));
}

function chart(svg: SVGSVGElement, runs: Run[]): void {
  svg.replaceChildren();
  const left = 120, right = 620, top = 24, row = 64;
  const max = Math.ceil(Math.max(...runs.map((r) => r.val_mse)) * 1000 / 2) * 2;
  const x = (v: number) => left + (v * 1000 / max) * (right - left);
  for (let t = 0; t <= max; t += 2) {
    svg.append(el("line", { x1: x(t / 1000), x2: x(t / 1000), y1: top - 8, y2: top + row * 3 - 24, class: "grid" }));
    svg.append(el("text", { x: x(t / 1000), y: top + row * 3, class: "tick" }, String(t)));
  }
  svg.append(el("text", { x: right, y: top + row * 3 + 22, class: "axis-label" }, "validation mse x 10^-3"));
  for (const seed of [0, 1, 2]) {
    const y = top + seed * row + 12;
    svg.append(el("text", { x: 8, y: y + 4, class: "row-label" }, `seed ${seed}`));
    const these = runs.filter((r) => r.seed === seed);
    svg.append(el("line", { x1: x(Math.min(...these.map((r) => r.val_mse))), x2: x(Math.max(...these.map((r) => r.val_mse))), y1: y, y2: y, class: "span" }));
    for (const r of these) {
      const cls = r.mode === "mean" ? "dot mean" : r.mode === "s1" ? "dot s1" : "dot full";
      svg.append(el("circle", { cx: x(r.val_mse), cy: y, r: 6, class: cls }));
      svg.append(el("text", { x: x(r.val_mse), y: r.mode === "s1" ? y + 22 : y - 12, class: "dot-label" }, (r.val_mse * 1000).toFixed(2)));
    }
  }
}

function render(data: Data): void {
  const claims = new Map(data.claims.map((c) => [c.id, c.text]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((n) => { n.textContent = claims.get(n.dataset.claim!) ?? ""; });
  $("#evidence-list").replaceChildren(...data.claims.map((c) => {
    const li = document.createElement("li");
    li.innerHTML = `<span class="mono">${c.id}</span> `;
    li.append(c.text);
    return li;
  }));

  const pairs = data.pairs;
  const saved = pairs[data.saved_pair];
  drawPair($("#saved-mols"), saved);
  drawTally($("#saved-tally"), saved.ged);
  $("#saved-cap").textContent = `Saved example: validation pair ${pairLabel(saved)}, similarity label ${saved.sim.toFixed(4)}. Each stroke is one edit.`;

  const selA = $<HTMLSelectElement>("#pair-a"), selB = $<HTMLSelectElement>("#pair-b");
  for (const sel of [selA, selB]) sel.replaceChildren(...pairs.map((p, k) => new Option(pairLabel(p), String(k))));
  const prefs = readPrefs(PREFS, { a: data.saved_pair, b: Math.min(1, pairs.length - 1) });
  const valid = (k: unknown, d: number) => (Number.isInteger(k) && (k as number) >= 0 && (k as number) < pairs.length ? (k as number) : d);
  selA.value = String(valid(prefs.a, data.saved_pair));
  selB.value = String(valid(prefs.b, 1));

  let playback: Playback | undefined;
  const playBtn = $<HTMLButtonElement>("#play"), pauseBtn = $<HTMLButtonElement>("#pause"), resetBtn = $<HTMLButtonElement>("#reset");
  const playState = $("#playstate");
  const motionUI = () => { const hide = reducedMotion.matches; playBtn.hidden = hide; pauseBtn.hidden = hide; resetBtn.hidden = hide; playState.hidden = hide; };
  motionUI();
  reducedMotion.addEventListener("change", motionUI);

  const update = () => {
    const a = pairs[Number(selA.value)], b = pairs[Number(selB.value)];
    drawPair($("#a-mols"), a); drawPair($("#b-mols"), b);
    drawTally($("#a-tally"), a.ged); drawTally($("#b-tally"), b.ged);
    evidence($("#evidence-a"), a); evidence($("#evidence-b"), b);
    const d = b.ged - a.ged;
    $("#compare").textContent = d === 0
      ? `Both pairs need ${a.ged} edits; similarity labels ${a.sim.toFixed(4)} and ${b.sim.toFixed(4)} differ only through atom counts.`
      : `Pair B needs ${Math.abs(d)} ${d > 0 ? "more" : "fewer"} edits than pair A (${b.ged} against ${a.ged}); similarity label ${b.sim.toFixed(4)} against ${a.sim.toFixed(4)}.`;
    writePrefs(PREFS, { a: Number(selA.value), b: Number(selB.value) });
    playback = new Playback(a.ged + 1, 450, (i) => drawTally($("#a-tally"), a.ged, i), (s) => { playState.textContent = s; });
    playState.textContent = "paused";
  };
  selA.addEventListener("change", update);
  selB.addEventListener("change", update);
  update();
  playBtn.addEventListener("click", () => { if (playback) { playback.reset(); playback.play(); } });
  pauseBtn.addEventListener("click", () => playback?.pause());
  resetBtn.addEventListener("click", () => { playback?.reset(); drawTally($("#a-tally"), pairs[Number(selA.value)].ged); });

  $("#export").addEventListener("click", () => {
    const a = pairs[Number(selA.value)], b = pairs[Number(selB.value)];
    const rec = (p: Pair) => ({ i: p.i, j: p.j, graph_a: p.a.id, graph_b: p.b.id, n_i: p.a.nodes.length, n_j: p.b.nodes.length, ged: p.ged, sim: p.sim });
    downloadJson(`study-093-pair-comparison.json`, { labels_sha256: data.labels_sha256, split: "val", pairs: [rec(a), rec(b)], ged_difference: b.ged - a.ged }, data, ["C5", "C6"]);
  });

  chart($<SVGSVGElement>("#mse-chart"), data.runs);
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  if (!retrying) errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.pairs) || !data.pairs.length || !Array.isArray(data.runs)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
