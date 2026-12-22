// build.py adds the data above this script, as two lists called clients and tools

const BLUE = "var(--up)";
const RED = "var(--down)";
const GREY = "var(--mut)";

const byId = (id) => document.getElementById(id);
const sum = (values) => values.reduce((total, v) => total + v, 0);
const margin = (year) => (year.profit / year.revenue) * 100;
const safe = (text) => text.replace(/&/g, "&amp;");

function median(values) {
  const sorted = [...values].sort((a, b) => a - b);
  const middle = sorted.length / 2;
  return sorted.length % 2 ? sorted[Math.floor(middle)] : (sorted[middle - 1] + sorted[middle]) / 2;
}

// Formatting: $1.3M, 24.5% and +6.1
const minus = (v) => (v < 0 ? "−" : "");
const percent = (v, digits = 1) => `${minus(v)}${Math.abs(v).toFixed(digits)}%`;
const points = (v) => `${minus(v) || "+"}${Math.abs(v).toFixed(1)}`;

function money(v) {
  const size = Math.abs(v);
  if (size < 1e6) return `${minus(v)}$${(size / 1e3).toFixed(0)}K`;
  const millions = (size / 1e6).toFixed(size < 1e7 ? 2 : 1);
  return `${minus(v)}$${millions.replace(/(\.\d)0$/, "$1")}M`;
}

// Compare each client's first and latest reported year
for (const client of clients) {
  const reported = client.years.filter((y) => !y.projected);
  client.first = reported[0];
  client.latest = reported[reported.length - 1];
  client.projection = client.years.find((y) => y.projected);
  client.change = margin(client.latest) - margin(client.first);
  const yearsApart = client.latest.year - client.first.year;
  client.growth = ((client.latest.revenue / client.first.revenue) ** (1 / yearsApart) - 1) * 100;
}
clients.sort((a, b) => b.change - a.change);

function showNumbers(id, items) {
  byId(id).innerHTML = items.map(([number, label]) => `<div><b>${number}</b><span>${label}</span></div>`).join("");
}

function showHeadlines() {
  const before = sum(clients.map((c) => c.first.revenue));
  const after = sum(clients.map((c) => c.latest.revenue));
  showNumbers("headlines", [
    [`${(after / before).toFixed(1)}×`, `combined revenue, from ${money(before)} to ${money(after)}`],
    [percent(median(clients.map((c) => c.growth)), 0), "median revenue growth a year"],
    [`${clients.filter((c) => c.change > 0).length} of ${clients.length}`, "clients with a higher margin than when they started"],
    [`${points(median(clients.map((c) => c.change)))} pts`, "median change in margin, so close to flat"],
  ]);
}

function showProjections() {
  const group = clients.filter((c) => c.projection);
  const add = (years) => ({ revenue: sum(years.map((y) => y.revenue)), profit: sum(years.map((y) => y.profit)) });
  const before = add(group.map((c) => c.latest));
  const after = add(group.map((c) => c.projection));
  const higher = group.filter((c) => margin(c.projection) > margin(c.latest));
  showNumbers("projections", [
    [`${money(before.revenue)} to ${money(after.revenue)}`, "revenue, 2022 reported to 2023 projected"],
    [`${money(before.profit)} to ${money(after.profit)}`, "profit"],
    [`${percent(margin(before))} to ${percent(margin(after))}`, "combined margin"],
    [`${higher.length} of ${group.length}`, "clients projected to raise margin"],
  ]);
}

// Puts a chart on the page. Each <g> in it is one row or bar with its own tooltip.
function showChart(box, height, label, shapes, tooltips) {
  box.innerHTML = `<svg height="${height}" role="img" aria-label="${label}">${shapes}</svg><div class="tip" hidden></div>`;
  const tip = box.querySelector(".tip");
  const hide = () => (tip.hidden = true);

  box.querySelectorAll("g").forEach((group, i) => {
    const show = (event) => {
      const frame = box.getBoundingClientRect();
      const target = group.getBoundingClientRect();
      const x = (event.clientX ?? target.left + target.width / 2) - frame.left;
      const y = (event.clientY ?? target.top + target.height / 2) - frame.top;
      tip.innerHTML = tooltips[i];
      tip.hidden = false;
      tip.style.left = `${Math.max(0, Math.min(x + 12, box.clientWidth - tip.offsetWidth))}px`;
      tip.style.top = `${y + 16}px`;
    };
    for (const name of ["pointermove", "pointerdown", "focus"]) group.addEventListener(name, show);
    for (const name of ["pointerleave", "blur"]) group.addEventListener(name, hide);
  });
}

function drawMargins() {
  const box = byId("margins");
  const width = box.clientWidth;
  const narrow = width < 620; // on a phone, names sit above the lines
  const left = narrow ? 8 : 285;
  const right = narrow ? 14 : 70;
  const rowHeight = narrow ? 50 : 35;
  const height = clients.length * rowHeight + 30;
  const x = (value) => left + ((value + 14) / 40) * (width - left - right); // axis runs from -14% to 26%

  const grid = [-10, 0, 10, 20].map((value) => `
    <line x1="${x(value)}" x2="${x(value)}" y1="0" y2="${height - 26}" stroke="${value ? "var(--line)" : GREY}"/>
    <text class="m" x="${x(value)}" y="${height - 8}" text-anchor="middle">${percent(value, 0)}</text>`);

  const rows = clients.map((c, i) => {
    const top = i * rowHeight;
    const y = top + (narrow ? 34 : 18);
    const textY = narrow ? top + 17 : y + 5;
    const start = x(margin(c.first));
    const end = x(margin(c.latest));
    const color = c.change > 0 ? BLUE : RED;
    return `<g tabindex="0" aria-label="${safe(c.name)}: ${percent(margin(c.first))} to ${percent(margin(c.latest))}">
      <rect x="0" y="${top}" width="${width}" height="${rowHeight}" fill="transparent"/>
      <text x="0" y="${textY}">${safe(c.name)}</text>
      <text x="${width}" y="${textY}" text-anchor="end">${points(c.change)}</text>
      <line x1="${start}" x2="${end}" y1="${y}" y2="${y}" stroke="${color}" stroke-width="3"/>
      <circle cx="${start}" cy="${y}" r="5.5" fill="var(--bg)" stroke="${GREY}" stroke-width="2"/>
      <circle cx="${end}" cy="${y}" r="7" fill="${color}" stroke="var(--bg)" stroke-width="2"/>
    </g>`;
  });

  const describe = (y) => `${y.year}: ${percent(margin(y))} margin on ${money(y.revenue)}`;
  const tooltips = clients.map((c) => `${safe(c.name)}<br>${describe(c.first)}<br>${describe(c.latest)}`);
  showChart(box, height, "First and latest profit margin for each client", [...grid, ...rows].join(""), tooltips);
}

// field is "revenue" or "profit", which is also the id of the chart's box
function drawBars(field) {
  const box = byId(field);
  const { years } = clients[byId("client").value];
  const values = years.map((y) => y[field]);
  const highest = Math.max(0, ...values);
  const lowest = Math.min(0, ...values);
  const height = 230;
  const top = 24;
  const bottom = lowest < 0 ? 48 : 26; // leaves room for labels under losses
  const y = (value) => top + ((highest - value) / (highest - lowest)) * (height - top - bottom);
  const column = box.clientWidth / years.length;
  const barWidth = Math.min(64, column - 10);

  const bars = years.map((year, i) => {
    const value = year[field];
    const barTop = Math.min(y(value), y(0));
    const barHeight = Math.max(1, Math.abs(y(value) - y(0)));
    const middle = (i + 0.5) * column;
    const look = year.projected
      ? `fill="none" stroke="${GREY}" stroke-width="2" stroke-dasharray="5 4"`
      : `fill="${value < 0 ? RED : BLUE}"`;
    return `<g>
      <rect x="${i * column}" y="0" width="${column}" height="${height}" fill="transparent"/>
      <rect x="${middle - barWidth / 2}" y="${barTop}" width="${barWidth}" height="${barHeight}" rx="3" ${look}/>
      <text x="${middle}" y="${value < 0 ? barTop + barHeight + 17 : barTop - 7}" text-anchor="middle">${money(value)}</text>
      <text class="m" x="${middle}" y="${height - 6}" text-anchor="middle">${year.year}</text>
    </g>`;
  });

  const zeroLine = `<line x1="0" x2="${box.clientWidth}" y1="${y(0)}" y2="${y(0)}" stroke="${GREY}"/>`;
  const tooltips = years.map((year) => `${year.year}${year.projected ? " projected" : ""}
    <br>Revenue ${money(year.revenue)}<br>Profit ${money(year.profit)}<br>Margin ${percent(margin(year))}`);
  showChart(box, height, `${field} by year`, bars.join("") + zeroLine, tooltips);
}

function drawClient() {
  drawBars("revenue");
  drawBars("profit");
}

function fillClientMenu() {
  const menu = byId("client");
  menu.innerHTML = clients.map((c, i) => `<option value="${i}">${safe(c.name)}</option>`).join("");
  menu.value = clients.findIndex((c) => c.name === "Malek Service Company");
  menu.addEventListener("change", drawClient);
}

function showTools() {
  const most = Math.max(...tools.map((t) => t.roles));
  byId("tools").innerHTML = tools.map((t) => `<div class="bar"><span>${t.name}</span>
    <div><i class="${t.team}" style="width:${(t.roles / most) * 85}%"></i>${t.roles}</div></div>`).join("");
}

function fillTable() {
  byId("results").tBodies[0].innerHTML = clients.map((c) => {
    const cells = [
      `<a href="${c.url}">${safe(c.name)}</a>`,
      `${c.first.year}–${c.latest.year}`,
      money(c.first.revenue),
      money(c.latest.revenue),
      percent(c.growth, 0),
      percent(margin(c.first)),
      percent(margin(c.latest)),
      points(c.change),
    ];
    return `<tr>${cells.map((cell) => `<td>${cell}</td>`).join("")}</tr>`;
  }).join("");
}

showHeadlines();
showProjections();
fillClientMenu();
showTools();
fillTable();

// Draws the charts now, and again whenever the page changes width
let lastWidth = 0;
new ResizeObserver(([entry]) => {
  if (entry.contentRect.width === lastWidth) return;
  lastWidth = entry.contentRect.width;
  drawMargins();
  drawClient();
}).observe(byId("margins"));
