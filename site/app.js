const $ = (id) => document.getElementById(id);
const FEATURES = [
  ["yearly_return", "Return a year", "%"],
  ["volatility", "Volatility", "%"],
  ["largest_fall", "Largest fall", "%"],
  ["worst_month", "Worst month", "%"],
  ["market_link", "Market link", ""],
];
const START = 118632; // the fund shown first, if it is in the sample

// Builds an element. Text is always set as text, never as HTML.
function make(tag, attributes = {}, ...children) {
  const svg = ["svg", "g", "line", "circle", "text"].includes(tag);
  const element = svg ? document.createElementNS("http://www.w3.org/2000/svg", tag) : document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
  element.append(...children);
  return element;
}

const show = (value, unit) => `${value.toFixed(unit ? 1 : 2)}${unit}`.replace(/^-(?=[0.]+%?$)/, "").replace("-", "−");
const row = (head, cells) => make("tr", {}, make("th", { scope: "row" }, head), ...cells.map((cell) => make("td", {}, cell)));
const headings = (names) => make("thead", {}, make("tr", {}, ...names.map((name) => make("th", { scope: "col" }, name))));

function drawChart(data, choose) {
  const width = 720, height = 500, left = 64, right = 24, top = 14, bottom = 58;
  const xMax = Math.ceil(Math.max(...data.funds.map((fund) => fund.volatility)) / 2.5) * 2.5;
  const returns = data.funds.map((fund) => fund.yearly_return);
  const yMin = Math.min(0, Math.floor(Math.min(...returns) / 5) * 5), yMax = Math.ceil(Math.max(...returns) / 5) * 5;
  const x = (value) => left + (value / xMax) * (width - left - right);
  const y = (value) => height - bottom - ((value - yMin) / (yMax - yMin)) * (height - top - bottom);
  const chart = make("svg", { viewBox: `0 0 ${width} ${height}`, role: "img", "aria-label": "Volatility and return of every fund. The same figures are in the table at the end of the page." });
  for (let value = yMin; value <= yMax; value += 5) {
    chart.append(make("line", { class: "grid", x1: left, x2: width - right, y1: y(value), y2: y(value) }),
      make("text", { x: left - 8, y: y(value) + 5, "text-anchor": "end" }, `${value}%`.replace("-", "−")));
  }
  for (let value = 0; value <= xMax; value += 5) chart.append(make("text", { x: x(value), y: height - bottom + 22, "text-anchor": "middle" }, `${value}%`));
  chart.append(make("text", { x: width - right, y: height - 6, "text-anchor": "end" }, "Volatility: how much the price jumps around"),
    make("text", { x: left + 6, y: top + 12 }, "Return a year"));

  const dots = new Map(data.funds.map((fund) => [fund.code, make("circle", { class: "dot", r: 5, cx: x(fund.volatility), cy: y(fund.yearly_return) })]));
  const layer = make("g", {}, ...dots.values());
  chart.append(layer);
  const tip = make("div", { class: "tip", hidden: "" });
  $("chart").append(chart, tip);

  // The dots are small, so the nearest one within reach is used.
  function nearest(event) {
    const box = chart.getBoundingClientRect(), size = width / box.width;
    const px = (event.clientX - box.left) * size, py = (event.clientY - box.top) * size;
    let best = null, distance = 24 * Math.max(1, size);
    for (const fund of data.funds) {
      const away = Math.hypot(x(fund.volatility) - px, y(fund.yearly_return) - py);
      if (away < distance) [best, distance] = [fund, away];
    }
    return best;
  }
  let near = null;
  function hover(fund) {
    if (near) dots.get(near.code).classList.remove("near");
    near = fund;
    tip.hidden = !fund;
    if (!fund) return;
    dots.get(fund.code).classList.add("near");
    tip.replaceChildren(make("strong", {}, fund.name), make("br"), `${fund.category}. Return ${show(fund.yearly_return, "%")}, volatility ${show(fund.volatility, "%")}`);
    const scale = chart.clientWidth / width, spot = x(fund.volatility) * scale;
    tip.style.left = `${Math.max(0, Math.min(spot - tip.offsetWidth / 2, chart.clientWidth - tip.offsetWidth))}px`;
    const above = y(fund.yearly_return) * scale - tip.offsetHeight - 12;
    tip.style.top = `${above > 0 ? above : y(fund.yearly_return) * scale + 14}px`;
  }
  chart.addEventListener("pointermove", (event) => { if (event.pointerType === "mouse") hover(nearest(event)); });
  chart.addEventListener("pointerleave", () => hover(null));
  chart.addEventListener("click", (event) => { const fund = near ?? nearest(event); if (fund) choose(fund); });

  return (chosen) => {
    for (const fund of data.funds) {
      const dot = dots.get(fund.code);
      dot.setAttribute("class", `dot${fund.group === chosen.group ? " same" : ""}`);
      dot.setAttribute("r", 5);
      if (fund.group === chosen.group) layer.append(dot);
    }
    const dot = dots.get(chosen.code);
    dot.setAttribute("class", "dot chosen");
    dot.setAttribute("r", 8);
    layer.append(dot);
  };
}

function showDetail(data, fund, byCode, choose) {
  const usual = data.categories.find((category) => category.name === fund.category).usual;
  const note = usual === fund.group
    ? `Most ${fund.category} funds in this sample are in the same group.`
    : `This is unusual. Most ${fund.category} funds in this sample are in “${usual}”.`;
  const table = make("table", {}, headings(["", "This fund", "Middle of group"]),
    make("tbody", {}, ...FEATURES.map(([key, name, unit]) => row(name, [show(fund[key], unit), show(data.middle[fund.group][key], unit)]))));
  const similar = make("ul", {}, ...fund.similar.map((code) => {
    const other = byCode.get(code), button = make("button", { type: "button" }, make("strong", {}, other.name), make("span", {}, other.category));
    button.addEventListener("click", () => choose(other));
    return make("li", {}, button);
  }));
  $("detail").replaceChildren(make("h3", {}, fund.name),
    make("p", { class: "group" }, `Official category: ${fund.category}`, make("br"), "Group: ", make("strong", {}, fund.group)),
    make("p", {}, note), table, make("h4", {}, "Funds that behaved most like it"), similar);
}

function fillTables(data) {
  const count = (category, group) => data.funds.filter((fund) => fund.category === category && fund.group === group).length;
  $("matrix").append(headings(["Official category", ...data.groups]), make("tbody", {}, ...data.categories.map(({ name }) => {
    const line = row(name, data.groups.map((group) => String(count(name, group) || "")));
    const cells = [...line.querySelectorAll("td")];
    const total = cells.reduce((sum, cell) => sum + Number(cell.textContent), 0);
    cells.forEach((cell) => {
      const share = Number(cell.textContent) / total;
      cell.style.background = share ? `color-mix(in srgb, #1f4e8c ${Math.round(35 + 65 * share)}%, white)` : "var(--mist)";
      if (share > 0.5) cell.style.color = "white";
    });
    return line;
  })));
  $("unusual").textContent = `${data.unusual} of the ${data.funds.length} funds landed away from most of their category.`;
  $("lasting").append(headings(["", "Link between halves"]), make("tbody", {}, ...FEATURES.filter(([key]) => key in data.lasting)
    .map(([key, name]) => row(name, [show(data.lasting[key], "")]))));
  $("scores").append(headings(["Method", "Choosing year", "Final test"]), make("tbody", {}, ...data.scores
    .map((score) => row(score.method, [show(score.choosing, "%"), score.final === null ? "Not tested" : show(score.final, "%")]))));
  $("all").append(headings(["Fund", "Official category", "Group", ...FEATURES.map(([, name]) => name)]), make("tbody", {}, ...data.funds
    .map((fund) => row(fund.name, [fund.category, fund.group, ...FEATURES.map(([key, , unit]) => show(fund[key], unit))]))));
}

function start(data) {
  const byCode = new Map(data.funds.map((fund) => [fund.code, fund]));
  const byName = new Map(data.funds.map((fund) => [fund.name.toLowerCase(), fund]));
  const input = $("fund"), hint = $("hint");
  $("count").textContent = `${data.funds.length} Indian mutual`;
  $("dates").textContent = `${data.from} to ${data.to}`;
  $("names").append(...data.funds.map((fund) => make("option", { value: fund.name })));

  const highlight = drawChart(data, choose);
  function choose(fund, remember = true) {
    highlight(fund);
    showDetail(data, fund, byCode, choose);
    input.value = "";
    hint.textContent = "";
    if (remember) history.replaceState(null, "", `#${fund.code}`);
  }
  const matches = () => {
    const words = input.value.toLowerCase().split(/\s+/).filter(Boolean);
    return words.length ? data.funds.filter((fund) => words.every((word) => fund.name.toLowerCase().includes(word))) : [];
  };
  input.addEventListener("input", () => {
    const exact = byName.get(input.value.trim().toLowerCase());
    if (exact) return choose(exact);
    const found = matches().length;
    hint.textContent = !input.value.trim() ? "" : found ? `${found} ${found === 1 ? "fund matches" : "funds match"}. Pick one from the list, or press Enter for the first.` : "No fund in this sample has that name. Try fewer words.";
  });
  $("search").addEventListener("submit", (event) => { event.preventDefault(); const [first] = matches(); if (first) choose(first); });
  const linked = () => byCode.get(Number(location.hash.slice(1)));
  addEventListener("hashchange", () => { const fund = linked(); if (fund) choose(fund, false); });
  fillTables(data);
  choose(linked() ?? byCode.get(START) ?? data.funds[0], false);
}

fetch("funds.json").then((response) => {
  if (!response.ok) throw new Error(response.status);
  return response.json();
}).then(start).catch((error) => {
  console.error(error);
  $("problem").hidden = false;
  $("problem").textContent = "The fund data could not be loaded. Refresh the page to try again.";
});
