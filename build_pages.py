"""Generate G7 demographic pages + index from JSON data in data/."""
import json, os, pathlib

ROOT = pathlib.Path(__file__).parent.resolve()
DATA = ROOT / "data"

COUNTRIES = [
    ("usa", "United States"),
    ("uk", "United Kingdom"),
    ("canada", "Canada"),
    ("france", "France"),
    ("germany", "Germany"),
    ("italy", "Italy"),
    ("japan", "Japan"),
]

ACCENT = {
    "usa": "#1f4e79",
    "uk": "#8c1d40",
    "canada": "#c8102e",
    "france": "#0055a4",
    "germany": "#1c1c1c",
    "italy": "#0e7a4a",
    "japan": "#bc002d",
}

def nav_html(current_slug):
    items = []
    for slug, name in COUNTRIES:
        if slug == current_slug:
            items.append(f'<span class="nav-item nav-current">{name}</span>')
        else:
            items.append(f'<a class="nav-item" href="{slug}.html">{name}</a>')
    return (
        '<nav class="topnav">'
        '<a href="index.html" class="nav-home">Demographics ◇ G7</a>'
        '<div class="nav-links">' + "".join(items) + '</div>'
        '</nav>'
    )


PAGE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__ — Demographic Trends</title>
<link rel="preconnect" href="https://cdn.jsdelivr.net">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  :root {
    --accent: __ACCENT__;
    --ink: #1a1a1a;
    --muted: #6b6b6b;
    --rule: #e5e5e0;
    --bg: #fbfaf7;
    --card: #ffffff;
    --proj: #c9c2b5;
  }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; background: var(--bg); color: var(--ink); }
  body {
    font-family: -apple-system, "Helvetica Neue", Arial, sans-serif;
    font-size: 16px; line-height: 1.55;
  }
  h1, h2, h3 { font-family: "Iowan Old Style", "Georgia", "Times New Roman", serif; font-weight: 600; letter-spacing: -0.01em; }
  a { color: var(--accent); text-decoration: none; }
  a:hover { text-decoration: underline; }

  .topnav {
    display: flex; align-items: center; justify-content: space-between;
    padding: 14px 32px; border-bottom: 1px solid var(--rule);
    background: var(--card); position: sticky; top: 0; z-index: 10;
    flex-wrap: wrap; gap: 12px;
  }
  .nav-home { font-family: "Iowan Old Style", Georgia, serif; font-size: 17px; color: var(--ink); }
  .nav-links { display: flex; gap: 4px; flex-wrap: wrap; }
  .nav-item {
    padding: 6px 12px; font-size: 13.5px; color: var(--muted);
    border-radius: 3px;
  }
  a.nav-item:hover { background: #f1eee7; color: var(--ink); text-decoration: none; }
  .nav-current { color: var(--accent); font-weight: 600; }

  .wrap { max-width: 1100px; margin: 0 auto; padding: 48px 32px 80px; }
  .kicker { text-transform: uppercase; letter-spacing: 0.14em; font-size: 12px; color: var(--accent); font-weight: 600; margin-bottom: 14px; }
  h1.title { font-size: 56px; line-height: 1.05; margin: 0 0 18px; }
  .deck { font-size: 19px; color: #3a3a3a; max-width: 720px; margin-bottom: 36px; }

  .kpi-row {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 1px; background: var(--rule);
    border-top: 1px solid var(--rule); border-bottom: 1px solid var(--rule);
    margin: 40px 0;
  }
  .kpi { background: var(--card); padding: 22px 18px; }
  .kpi-label { font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.1em; color: var(--muted); }
  .kpi-value { font-family: "Iowan Old Style", Georgia, serif; font-size: 30px; margin-top: 6px; }
  .kpi-sub { font-size: 13px; color: var(--muted); margin-top: 2px; }

  .section { margin: 56px 0 0; }
  h2.section-title { font-size: 28px; margin: 0 0 6px; }
  .section-sub { color: var(--muted); font-size: 15px; margin-bottom: 22px; max-width: 700px; }

  .chart-card { background: var(--card); border: 1px solid var(--rule); padding: 22px 24px 18px; border-radius: 2px; }
  .chart-wrap { position: relative; height: 360px; }
  .chart-wrap.tall { height: 460px; }

  .pyramid-controls { display: flex; align-items: center; gap: 14px; margin-bottom: 16px; flex-wrap: wrap; }
  .pyramid-controls label { font-size: 13px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.08em; }
  .pyramid-controls input[type="range"] { flex: 1; min-width: 240px; accent-color: var(--accent); }
  .pyramid-year { font-family: "Iowan Old Style", Georgia, serif; font-size: 24px; min-width: 72px; text-align: right; color: var(--accent); }
  .pyramid-meta { font-size: 13px; color: var(--muted); margin-top: 4px; }

  .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
  @media (max-width: 800px) {
    .grid-2 { grid-template-columns: 1fr; }
    h1.title { font-size: 40px; }
    .wrap { padding: 32px 20px 60px; }
  }

  .note { font-size: 12px; color: var(--muted); margin-top: 10px; font-style: italic; }
  footer { margin-top: 80px; padding-top: 24px; border-top: 1px solid var(--rule); font-size: 13px; color: var(--muted); }
</style>
</head>
<body>
__NAV__
<div class="wrap">
  <div class="kicker">Country profile · G7 demographic series</div>
  <h1 class="title">__TITLE__</h1>
  <p class="deck">A snapshot of how the population of __ARTICLE____TITLE__ has been reshaped since 1950 — and where UN projections expect it to go by 2100. Drawn from the UN's <em>World Population Prospects 2024</em> revision.</p>

  <div class="kpi-row" id="kpis"></div>

  <div class="section">
    <h2 class="section-title">Population, 1950–2100</h2>
    <p class="section-sub">Total population in millions. The shaded segment after __SPLIT_YEAR__ shows the UN's medium-variant projection.</p>
    <div class="chart-card"><div class="chart-wrap"><canvas id="popChart"></canvas></div></div>
  </div>

  <div class="section">
    <h2 class="section-title">Age pyramid</h2>
    <p class="section-sub">Drag the slider to watch the population structure shift across a century and a half.</p>
    <div class="chart-card">
      <div class="pyramid-controls">
        <label for="yearSlider">Year</label>
        <input type="range" id="yearSlider" min="0" max="0" value="0" step="1">
        <div class="pyramid-year" id="yearLabel">—</div>
      </div>
      <div class="pyramid-meta" id="pyramidMeta"></div>
      <div class="chart-wrap tall"><canvas id="pyramidChart"></canvas></div>
    </div>
  </div>

  <div class="section">
    <h2 class="section-title">Births, deaths and growth</h2>
    <p class="section-sub">Crude birth and death rates per 1,000 people. Where the two lines cross is where natural population change flips sign.</p>
    <div class="chart-card"><div class="chart-wrap"><canvas id="vitalChart"></canvas></div></div>
  </div>

  <div class="grid-2 section">
    <div>
      <h2 class="section-title" style="font-size:22px">Total fertility rate</h2>
      <p class="section-sub">Average children per woman. The 2.1 line marks rough replacement level.</p>
      <div class="chart-card"><div class="chart-wrap"><canvas id="fertilityChart"></canvas></div></div>
    </div>
    <div>
      <h2 class="section-title" style="font-size:22px">Life expectancy &amp; median age</h2>
      <p class="section-sub">Years at birth (left axis) and years (right axis).</p>
      <div class="chart-card"><div class="chart-wrap"><canvas id="lifeChart"></canvas></div></div>
    </div>
  </div>

  <footer>
    Source: United Nations, Department of Economic and Social Affairs, Population Division (2024). <em>World Population Prospects 2024</em>. Values from 1950 to __SPLIT_YEAR__ are estimates; later years are the medium-variant projection.
  </footer>
</div>

<script id="country-data" type="application/json">__DATA_JSON__</script>
<script>
(function(){
  const data = JSON.parse(document.getElementById('country-data').textContent);
  const accent = getComputedStyle(document.documentElement).getPropertyValue('--accent').trim();
  const projColor = '#c9c2b5';
  const ink = '#1a1a1a';
  const muted = '#6b6b6b';
  Chart.defaults.font.family = '-apple-system, "Helvetica Neue", Arial, sans-serif';
  Chart.defaults.color = ink;
  Chart.defaults.borderColor = 'rgba(0,0,0,0.06)';

  const ind = data.indicators;
  const years = ind.map(d => d.year);
  const splitIndex = ind.findIndex(d => d.variant !== 'E');
  const splitYear = splitIndex >= 0 ? ind[splitIndex].year : 2024;

  // --- KPIs (current year = today's reference year, fall back to 2024) ---
  const currentYear = 2024;
  const cur = ind.find(d => d.year === currentYear) || ind[ind.length - 1];
  const yr1950 = ind[0];
  const yr2100 = ind[ind.length - 1];
  function fmtPop(thousands) {
    const m = thousands / 1000;
    if (m >= 100) return m.toFixed(1) + 'M';
    return m.toFixed(2) + 'M';
  }
  function fmtN(n, digits) { return n.toLocaleString(undefined, {maximumFractionDigits: digits||1, minimumFractionDigits: digits||1}); }
  const kpis = [
    {label: 'Population, ' + currentYear, value: fmtPop(cur.pop), sub: (cur.pop/yr1950.pop).toFixed(2) + '× the 1950 total'},
    {label: 'Median age', value: fmtN(cur.medianAge, 1), sub: 'years'},
    {label: 'Fertility rate', value: fmtN(cur.fertility, 2), sub: 'births per woman'},
    {label: 'Life expectancy', value: fmtN(cur.lifeExp, 1), sub: 'years at birth'},
    {label: 'Projected, 2100', value: fmtPop(yr2100.pop), sub: ((yr2100.pop/cur.pop - 1) * 100).toFixed(1) + '% vs. today'},
  ];
  document.getElementById('kpis').innerHTML = kpis.map(k =>
    `<div class="kpi"><div class="kpi-label">${k.label}</div><div class="kpi-value">${k.value}</div><div class="kpi-sub">${k.sub}</div></div>`
  ).join('');

  // --- Helper: split a series into estimate vs projection (overlapping point for continuity) ---
  function splitSeries(values) {
    const est = values.map((v,i) => i <= splitIndex ? v : null);
    const proj = values.map((v,i) => i >= splitIndex - 1 && i >= splitIndex - 0 ? v : null);
    // Just use null masking for projection
    const projOnly = values.map((v,i) => i >= splitIndex ? v : null);
    // make estimate include splitIndex (the first projection year) so lines connect
    return { est: est, proj: projOnly };
  }

  // --- Population chart ---
  const popMillions = ind.map(d => d.pop / 1000);
  const popSplit = splitSeries(popMillions);
  new Chart(document.getElementById('popChart'), {
    type: 'line',
    data: {
      labels: years,
      datasets: [
        { label: 'Estimate', data: popSplit.est, borderColor: accent, backgroundColor: accent + '22', fill: true, tension: 0.25, pointRadius: 0, borderWidth: 2 },
        { label: 'Projection', data: popSplit.proj, borderColor: accent, borderDash: [4,4], backgroundColor: projColor + '55', fill: true, tension: 0.25, pointRadius: 0, borderWidth: 2 },
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      plugins: {
        legend: { position: 'bottom', labels: { boxWidth: 12, font: { size: 12 } } },
        tooltip: {
          callbacks: {
            label: ctx => ' ' + ctx.dataset.label + ': ' + ctx.parsed.y.toFixed(2) + 'M'
          }
        }
      },
      scales: {
        x: { ticks: { maxTicksLimit: 10, color: muted }, grid: { display: false } },
        y: { title: { display: true, text: 'Population (millions)', color: muted }, ticks: { color: muted }, grid: { color: '#eeeae0' } }
      }
    }
  });

  // --- Vitals chart (birth vs death rate) ---
  new Chart(document.getElementById('vitalChart'), {
    type: 'line',
    data: {
      labels: years,
      datasets: [
        { label: 'Birth rate', data: ind.map(d => d.birthRate), borderColor: '#2a8a5c', backgroundColor: 'transparent', tension: 0.25, pointRadius: 0, borderWidth: 2 },
        { label: 'Death rate', data: ind.map(d => d.deathRate), borderColor: '#b34a3a', backgroundColor: 'transparent', tension: 0.25, pointRadius: 0, borderWidth: 2 },
        { label: 'Pop. growth (%)', data: ind.map(d => d.growth), borderColor: accent, backgroundColor: 'transparent', tension: 0.25, pointRadius: 0, borderWidth: 1.5, yAxisID: 'y1', borderDash: [3,3] },
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      plugins: { legend: { position: 'bottom', labels: { boxWidth: 12, font: { size: 12 } } } },
      scales: {
        x: { ticks: { maxTicksLimit: 10, color: muted }, grid: { display: false } },
        y: { title: { display: true, text: 'per 1,000 people', color: muted }, ticks: { color: muted }, grid: { color: '#eeeae0' } },
        y1: { position: 'right', title: { display: true, text: 'growth (%)', color: muted }, ticks: { color: muted }, grid: { display: false } }
      }
    }
  });

  // --- Fertility chart ---
  new Chart(document.getElementById('fertilityChart'), {
    type: 'line',
    data: {
      labels: years,
      datasets: [
        { label: 'Fertility rate', data: ind.map(d => d.fertility), borderColor: accent, backgroundColor: accent + '15', tension: 0.25, pointRadius: 0, borderWidth: 2, fill: true },
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ' ' + ctx.parsed.y.toFixed(2) + ' children/woman' } },
        annotation: false
      },
      scales: {
        x: { ticks: { maxTicksLimit: 8, color: muted }, grid: { display: false } },
        y: {
          title: { display: true, text: 'children per woman', color: muted },
          ticks: { color: muted },
          grid: { color: '#eeeae0' },
          suggestedMin: 1, suggestedMax: 4
        }
      }
    },
    plugins: [{
      id: 'replacementLine',
      afterDraw(chart) {
        const {ctx, chartArea: a, scales: s} = chart;
        const y = s.y.getPixelForValue(2.1);
        if (y < a.top || y > a.bottom) return;
        ctx.save();
        ctx.strokeStyle = '#999';
        ctx.setLineDash([3,3]);
        ctx.beginPath(); ctx.moveTo(a.left, y); ctx.lineTo(a.right, y); ctx.stroke();
        ctx.fillStyle = '#666'; ctx.font = '11px sans-serif';
        ctx.fillText('replacement (2.1)', a.left + 8, y - 5);
        ctx.restore();
      }
    }]
  });

  // --- Life expectancy + median age ---
  new Chart(document.getElementById('lifeChart'), {
    type: 'line',
    data: {
      labels: years,
      datasets: [
        { label: 'Life expectancy', data: ind.map(d => d.lifeExp), borderColor: accent, backgroundColor: 'transparent', tension: 0.25, pointRadius: 0, borderWidth: 2, yAxisID: 'y' },
        { label: 'Median age', data: ind.map(d => d.medianAge), borderColor: '#a36a00', backgroundColor: 'transparent', tension: 0.25, pointRadius: 0, borderWidth: 2, yAxisID: 'y1', borderDash: [4,3] },
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      interaction: { mode: 'index', intersect: false },
      plugins: { legend: { position: 'bottom', labels: { boxWidth: 12, font: { size: 12 } } } },
      scales: {
        x: { ticks: { maxTicksLimit: 8, color: muted }, grid: { display: false } },
        y: { title: { display: true, text: 'life expectancy (yrs)', color: muted }, ticks: { color: muted }, grid: { color: '#eeeae0' } },
        y1: { position: 'right', title: { display: true, text: 'median age (yrs)', color: muted }, ticks: { color: muted }, grid: { display: false } }
      }
    }
  });

  // --- Age pyramid ---
  const pyramidYears = Object.keys(data.pyramid).map(Number).sort((a,b)=>a-b);
  const ageLabels = data.ageGroups;
  const slider = document.getElementById('yearSlider');
  const yearLabel = document.getElementById('yearLabel');
  const meta = document.getElementById('pyramidMeta');
  slider.max = pyramidYears.length - 1;
  // default to 2024 if available, else middle
  let defaultIdx = pyramidYears.indexOf(2020);
  if (defaultIdx < 0) defaultIdx = Math.floor(pyramidYears.length / 2);
  slider.value = defaultIdx;

  let pyramidChart;
  function renderPyramid(idx) {
    const yr = pyramidYears[idx];
    const p = data.pyramid[yr];
    const male = p.male.map(v => -v);
    const female = p.female.map(v => v);
    yearLabel.textContent = yr;
    const total = (p.male.reduce((a,b)=>a+b,0) + p.female.reduce((a,b)=>a+b,0));
    const variant = yr <= splitYear ? 'estimate' : 'projection';
    meta.textContent = `Total population ${(total/1000).toFixed(2)}M — ${variant}.`;
    if (!pyramidChart) {
      pyramidChart = new Chart(document.getElementById('pyramidChart'), {
        type: 'bar',
        data: {
          labels: ageLabels,
          datasets: [
            { label: 'Male', data: male, backgroundColor: accent, borderWidth: 0 },
            { label: 'Female', data: female, backgroundColor: '#c98a8a', borderWidth: 0 },
          ]
        },
        options: {
          indexAxis: 'y',
          responsive: true, maintainAspectRatio: false,
          plugins: {
            legend: { position: 'bottom', labels: { boxWidth: 12 } },
            tooltip: {
              callbacks: {
                label: ctx => ' ' + ctx.dataset.label + ': ' + Math.abs(ctx.parsed.x).toFixed(0) + 'k'
              }
            }
          },
          scales: {
            x: {
              stacked: false,
              ticks: { color: muted, callback: v => Math.abs(v).toLocaleString() },
              title: { display: true, text: 'thousands', color: muted },
              grid: { color: '#eeeae0' }
            },
            y: { ticks: { color: muted }, grid: { display: false }, reverse: true }
          }
        }
      });
    } else {
      pyramidChart.data.datasets[0].data = male;
      pyramidChart.data.datasets[1].data = female;
      pyramidChart.update('none');
    }
  }
  slider.addEventListener('input', e => renderPyramid(parseInt(e.target.value, 10)));
  renderPyramid(defaultIdx);
})();
</script>
</body>
</html>
"""


INDEX_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>G7 Demographics — Country profiles</title>
<style>
  :root { --ink: #1a1a1a; --muted: #6b6b6b; --rule: #e5e5e0; --bg: #fbfaf7; --card: #ffffff; }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; background: var(--bg); color: var(--ink); }
  h1, h2 { font-family: "Iowan Old Style", Georgia, "Times New Roman", serif; font-weight: 600; letter-spacing: -0.01em; }
  a { color: inherit; text-decoration: none; }

  .topnav { padding: 14px 32px; border-bottom: 1px solid var(--rule); background: var(--card); font-family: "Iowan Old Style", Georgia, serif; font-size: 17px; }
  .wrap { max-width: 1100px; margin: 0 auto; padding: 56px 32px 80px; }
  .kicker { text-transform: uppercase; letter-spacing: 0.14em; font-size: 12px; color: #1f4e79; font-weight: 600; margin-bottom: 14px; }
  h1 { font-size: 56px; margin: 0 0 18px; line-height: 1.05; }
  .deck { font-size: 19px; color: #3a3a3a; max-width: 720px; margin-bottom: 48px; }

  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 1px; background: var(--rule); border: 1px solid var(--rule); }
  .card { background: var(--card); padding: 28px 24px; transition: background 0.15s; display: block; }
  .card:hover { background: #f3efe4; }
  .card .country { font-family: "Iowan Old Style", Georgia, serif; font-size: 26px; margin-bottom: 6px; }
  .card .accent { display: inline-block; width: 32px; height: 3px; margin-bottom: 14px; }
  .card .blurb { font-size: 14px; color: var(--muted); line-height: 1.5; }
  .card .arrow { display: inline-block; margin-top: 14px; font-size: 13px; color: var(--ink); font-weight: 600; text-transform: uppercase; letter-spacing: 0.08em; }

  footer { margin-top: 80px; padding-top: 24px; border-top: 1px solid var(--rule); font-size: 13px; color: var(--muted); }
</style>
</head>
<body>
<nav class="topnav">Demographics ◇ G7</nav>
<div class="wrap">
  <div class="kicker">Series · Population in the wealthy democracies</div>
  <h1>The demographic shape of the G7.</h1>
  <p class="deck">Seven short, interactive profiles drawn from the UN's <em>World Population Prospects 2024</em> revision. Each page tracks population, age structure, fertility, mortality and life expectancy from 1950 through 2100. Pick a country to start.</p>

  <div class="grid">
__CARDS__
  </div>

  <footer>Data: United Nations Department of Economic and Social Affairs, Population Division (2024). All figures shown after 2024 are medium-variant projections.</footer>
</div>
</body>
</html>
"""

BLURBS = {
    "usa": "Slower growth, deeper aging — but propped up by sustained immigration.",
    "uk": "A mid-sized population still inching upward as births fall and longevity rises.",
    "canada": "Among the fastest-growing rich-world populations, almost entirely via migration.",
    "france": "The Western European outlier — fertility nearer replacement, growth holding on.",
    "germany": "A textbook of population aging: shrinking workforce, rising median age.",
    "italy": "Europe's sharpest demographic decline: ultra-low fertility, a shrinking workforce.",
    "japan": "The frontier of aging — already past peak, with the steepest contraction ahead.",
}


def main():
    out_dir = ROOT  # write directly to the project folder
    out_dir.mkdir(exist_ok=True)

    cards = []
    for slug, name in COUNTRIES:
        blurb = BLURBS[slug]
        accent = ACCENT[slug]
        cards.append(
            f'    <a class="card" href="{slug}.html">'
            f'<div class="accent" style="background:{accent}"></div>'
            f'<div class="country">{name}</div>'
            f'<div class="blurb">{blurb}</div>'
            f'<div class="arrow">View profile →</div>'
            f'</a>'
        )

    index_html = INDEX_TEMPLATE.replace("__CARDS__", "\n".join(cards))
    (out_dir / "index.html").write_text(index_html)

    for slug, name in COUNTRIES:
        with open(DATA / f"{slug}.json") as f:
            payload = f.read()
        # determine split year from data
        data_obj = json.loads(payload)
        split_year = next((d["year"] for d in data_obj["indicators"] if d["variant"] != "E"), 2024)
        article = "the " if name in ("United States", "United Kingdom") else ""
        html = (
            PAGE_TEMPLATE
            .replace("__ARTICLE__", article)
            .replace("__TITLE__", name)
            .replace("__ACCENT__", ACCENT[slug])
            .replace("__NAV__", nav_html(slug))
            .replace("__SPLIT_YEAR__", str(split_year))
            .replace("__DATA_JSON__", payload)
        )
        (out_dir / f"{slug}.html").write_text(html)
        print(f"wrote {slug}.html ({len(html)} bytes)")

    print("wrote index.html")

if __name__ == "__main__":
    main()
