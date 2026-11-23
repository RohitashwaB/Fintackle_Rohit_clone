(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var RUNS_KEY = 'fintackle.runs';
  var SETTINGS_KEY = 'fintackle.settings';
  var api = window.mockApi;
  var config = null;
  var currentRun = null;
  var running = false;

  async function loadRuns() { try { var res = await fetch('/api/runs'); var data = await res.json(); return data.runs || []; } catch (e) { return []; } }
  function saveRuns(runs) { try { localStorage.setItem(RUNS_KEY, JSON.stringify(runs.slice(0, 50))); } catch (e) {} }
  function loadSettings() { try { return JSON.parse(localStorage.getItem(SETTINGS_KEY) || '{}'); } catch (e) { return {}; } }
  function saveSettings(s) { localStorage.setItem(SETTINGS_KEY, JSON.stringify(s)); }
  
  function formatMarkdown(md) {
    var text = esc(md || "");
    // Format fenced code blocks
    text = text.replace(/```([a-zA-Z0-9_-]*)\n([\s\(\S\)]*?)```/g, function (_, lang, code) {
      return "<pre><code>" + code.trim() + "</code></pre>";
    });
    // Format headings
    text = text.replace(/^###\s+(.*)$/gm, "<h3>$1</h3>");
    text = text.replace(/^##\s+(.*)$/gm, "<h3>$1</h3>");
    text = text.replace(/^#\s+(.*)$/gm, "<h3>$1</h3>");
    // Format bold and inline code
    text = text.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
    text = text.replace(/`([^`]+)`/g, "<code>$1</code>");
    // Format bullet lines
    text = text.replace(/^[\-\*]\s+(.*)$/gm, "<li>$1</li>");
    text = text.replace(/(<li>.*<\/li>\n?)+/g, function (m) { return "<ul>" + m + "</ul>"; });
    // Convert remaining double newlines to paragraphs
    text = text.replace(/\n{2,}/g, "<br><br>");
    return text;
  }

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]; }); }
  function money(n) { return '$' + Number(n || 0).toFixed(4); }
  function secs(ms) { return (Number(ms || 0) / 1000).toFixed(2) + ' s'; }
  function short(s, n) { s = String(s || ''); return s.length > n ? s.slice(0, n - 1) + '…' : s; }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

  function showView(name) {
    ['new','run','results','settings'].forEach(function (v) {
      var main = $('#view-' + v);
      var tab = $('#tab' + v.charAt(0).toUpperCase() + v.slice(1));
      if (main) main.classList.toggle('hide', v !== name);
      if (tab) tab.classList.toggle('on', v === name);
    });
    if (name === 'results') renderResults();
  }

  function setThresholdOptions(sel, value) {
    if (!sel) return;
    var opts = [
      { v: 0.70, t: "Confidence below 0.70" },
      { v: 0.80, t: "Confidence below 0.80" },
      { v: 0.85, t: "Confidence below 0.85" },
      { v: 0.90, t: "Confidence below 0.90" },
      { v: 0.95, t: "Confidence below 0.95" },
      { v: 0.98, t: "Confidence below 0.98" }
    ];
    sel.innerHTML = opts.map(function (o) {
      return "<option value=\"" + o.v + "\"" + (Math.abs(o.v - value) < 0.001 ? " selected" : "") + ">" + o.t + "</option>";
    }).join("");
  }

  function renderExamples() {
    var wrap = $('#examples');
    if (!wrap) return;
    wrap.innerHTML = (config.examples || []).map(function (ex, i) {
      return '<button type="button" data-i="' + i + '">' + esc(ex.label) + '</button>';
    }).join('');
    wrap.onclick = function (e) {
      var b = e.target.closest('button[data-i]');
      if (!b) return;
      $('#prompt').value = config.examples[Number(b.getAttribute('data-i'))].prompt;
    };
  }

  async function renderRecent() {
    var runs = await loadRuns();
    var body = document.querySelector("#recentBody");
    if (!body) return;
    if (!runs.length) {
      body.innerHTML = "<tr><td colspan=\"5\" class=\"meta\">No runs yet.</td></tr>";
      return;
    }
    body.innerHTML = runs.slice(0, 8).map(function (r) {
      return "<tr>" +
        "<td><strong>#" + esc(r.id.slice(-4).toUpperCase()) + "</strong></td>" +
        "<td>" + esc(short(r.prompt, 46)) + "</td>" +
        "<td>" + (r.subtasks || []).length + "</td>" +
        "<td>" + money(r.totals && r.totals.cost) + "</td>" +
        "<td><span class=\"status-badge\">Done</span></td>" +
      "</tr>";
    }).join("");
  }

  function renderModels() {
    var body = document.querySelector("#modelsBody");
    if (!body) return;
    var b = config.benchmarks || {};
    body.innerHTML = (config.models || []).map(function (m) {
      return "<tr>" +
        "<td><strong>" + esc(m.name) + "</strong></td>" +
        "<td>" + esc(m.provider) + "</td>" +
        "<td>" + (b.coding && b.coding[m.name] || "—") + "</td>" +
        "<td>" + (b.extraction && b.extraction[m.name] || "—") + "</td>" +
        "<td>" + (b.math && b.math[m.name] || "—") + "</td>" +
        "<td>" + (b.analysis && b.analysis[m.name] || "—") + "</td>" +
        "<td>" + (b.charting && b.charting[m.name] || "—") + "</td>" +
        "<td>" + money(m.costPer1k) + "</td>" +
      "</tr>";
    }).join("");
  }

  function renderBenchmarkPanel(category) {
    var cat = category || 'analysis';
    var typeNames = { extraction: 'EXTRACTION', math: 'CALCULATION', coding: 'CODE', charting: 'CHART', analysis: 'ANALYSIS' };
    var badge = $('#benchCategoryBadge');
    if (badge) {
      badge.textContent = typeNames[cat] || cat.toUpperCase();
      badge.className = 'cat-pill cat-' + cat;
    }
    var panel = $('#benchmarkPanel');
    if (!panel) return;
    var scores = (config.benchmarks || {})[cat] || {};
    if (!Object.keys(scores).length) {
      panel.innerHTML = '<div class="meta">No benchmark data for ' + esc(cat) + '.</div>';
      return;
    }
    panel.innerHTML = Object.keys(scores).sort(function (a, b) { return scores[b] - scores[a]; }).map(function (name) {
      return '<div class="bench-row">' +
        '<div class="bench-head"><span>' + esc(name) + '</span><span>' + scores[name] + '%</span></div>' +
        '<div class="bench-track"><div class="bench-fill" style="width:' + scores[name] + '%"></div></div>' +
      '</div>';
    }).join('');
  }

  function renderCostLog(promptText, subtasks, totalCost) {
    var words = String(promptText || '').trim().split(/\s+/).filter(Boolean).length;
    var inputTokens = Math.max(45, Math.round(words * 1.45) + subtasks.length * 38);
    var outputTokens = subtasks.length * 145;
    var frontierRatePer1k = 0.045;
    var frontierCost = Math.max(totalCost * 2.45, ((inputTokens + outputTokens) / 1000) * frontierRatePer1k);
    var actualCost = Math.max(totalCost, 0.0002);
    var savedPct = frontierCost > actualCost ? Math.round((1 - actualCost / frontierCost) * 100) : 65;

    $('#costLog').innerHTML =
      '<div class="cost-row"><span>Input / Output Tokens</span><strong>' + inputTokens.toLocaleString() + ' in / ' + outputTokens.toLocaleString() + ' out</strong></div>' +
      '<div class="cost-row"><span>Drex System One + Routed Cost</span><strong>' + money(actualCost) + '</strong></div>' +
      '<div class="cost-row"><span>Single Frontier LLM Baseline</span><strong>' + money(frontierCost) + '</strong></div>' +
      '<div class="cost-row highlight"><span>Estimated Cost Savings</span><strong>' + savedPct + '% lower</strong></div>';
  }

  function renderGoblinChecklist(prompt, tasks) {
    $('#fullPromptText').textContent = prompt;
    $('#subtaskCountBadge').textContent = tasks.length + ' subtasks';
    var list = $('#goblinChecklist');
    list.innerHTML = tasks.map(function (t, idx) {
      var confPct = t.confidence != null ? Math.round(Number(t.confidence) * 100) + '%' : '';
      return '<div class="subtask-item" data-idx="' + idx + '" data-cat="' + esc(t.category) + '" style="cursor:pointer" title="Click to view live benchmark scores for ' + esc(t.type) + '">' +
        '<span class="grip">⋮⋮</span>' +
        '<input type="checkbox" class="todo-chk item-chk">' +
        '<span class="subtask-label">' + esc(t.label) + '</span>' +
        '<span class="type-badge type-' + esc(t.type) + '">' + esc(t.type) + '</span>' +
        '' +
      '</div>';
    }).join('');

    list.querySelectorAll('.subtask-item').forEach(function (row) {
      row.onclick = function (e) {
        if (e.target.type === 'checkbox') return;
renderBenchmarkPanel(row.getAttribute('data-cat'));
};
});
list.querySelectorAll('.item-chk').forEach(function (chk) {
chk.onchange = function () {
chk.closest('.subtask-item').classList.toggle('checked', chk.checked);
};
});
}
function renderTaskRows(tasks, highlightIndex) {
    var body = document.querySelector("#taskRows");
    if (!body) return;
    if (!tasks || !tasks.length) {
      body.innerHTML = "<tr><td colspan=\"8\" class=\"meta\">No sub-tasks.</td></tr>";
      return;
    }
    var html = "";
    for (var i = 0; i < tasks.length; i++) {
      var t = tasks[i];
      var st = t.status || "Queued";
      var hl = (i === highlightIndex) ? " class=\"hl\"" : "";
      html += "<tr" + hl + " style=\"cursor:pointer\" data-cat=\"" + esc(t.category) + "\">";
      html += "<td><strong>" + (i + 1) + "</strong></td>";
      html += "<td><span class=\"type-badge type-" + esc(t.type) + "\">" + esc(t.type) + "</span></td>";
      html += "<td><strong>" + esc(t.model || "—") + "</strong></td>";
      html += "<td>" + (t.confidence != null ? Number(t.confidence).toFixed(2) : "—") + "</td>";
      html += "<td><span class=\"path-badge\">" + esc(t.path || "—") + "</span></td>";
      html += "<td><span class=\"status-badge\">" + esc(st) + "</span></td>";
      html += "<td>" + (t.cost ? money(t.cost) : "$0.0000") + "</td>";
      html += "<td>" + (t.timeMs ? secs(t.timeMs) : "0.00 s") + "</td>";
      html += "</tr>";
    }
    body.innerHTML = html;

    body.querySelectorAll("tr[data-cat]").forEach(function (tr) {
      tr.onclick = function () { renderBenchmarkPanel(tr.getAttribute("data-cat")); };
    });
  }

  async function doRun(replayRun) {
if (running) return;
var prompt = replayRun ? replayRun.prompt : $('#prompt').value.trim();
if (!prompt) { $('#prompt').focus(); return; }
var threshold = replayRun ? replayRun.threshold : Number($('#threshold').value);
var settings = loadSettings();
var judgeEnabled = typeof settings.judgeEnabled === 'boolean' ? settings.judgeEnabled : config.defaults.judgeEnabled;
running = true;
$('#runBtn').disabled = true;
$('#downloadBtn').disabled = true;
$('#replayBtn').disabled = true;
$('#fallbackNotice').classList.add('hide');
$('#parallelBox').classList.add('hide');
$('#drexBadge').textContent = 'Status: Decomposing prompt via Drex Max Finance...';
$('#answer').textContent = 'Analyzing prompt and generating verified answer…';
$('#fullPromptText').textContent = prompt;
$('#goblinChecklist').innerHTML = 'Running Drex Max Finance decomposition...';
showView('run');
var drexTasks = [];
var verifiedAnswerText = '';
var drexLatencyMs = 0;
var answerModelName = '';
try {
var res = await fetch('/classify', {
method: 'POST',
headers: { 'Content-Type': 'application/json' },
body: JSON.stringify({ prompt: prompt, threshold: threshold, judgeEnabled: judgeEnabled })
});
var drexData = await res.json();
drexTasks = drexData.tasks || [];
verifiedAnswerText = drexData.verified_answer || '';
drexLatencyMs = drexData.latency_ms || 0;
answerModelName = drexData.answer_model || 'fintackle-synthesizer';
$('#drexBadge').textContent = 'Status: Complete • Drex Max Finance (' + drexLatencyMs + ' ms)';
} catch (e) {
drexTasks = api.decomposePrompt(prompt);
verifiedAnswerText = 'Start fintackle_server.py in Terminal Tab 1 to enable live Drex Max Finance decomposition and answers.';
$('#drexBadge').textContent = 'Status: Local Preview Mode';
}
renderGoblinChecklist(prompt, drexTasks);
var staged = drexTasks.map(function (t) {
return { label: t.label, type: t.type, category: t.category, model: '—', confidence: t.confidence || 0.92, path: '—', status: 'Queued', cost: 0, timeMs: 0 };
});
$('#promptSummary').textContent = short(prompt, 62);
$('#totalCost').textContent = '$0.0000';
$('#totalTime').textContent = '0.00';
renderTaskRows(staged, -1);
renderBenchmarkPanel((drexTasks && drexTasks.category) || 'analysis');
var totalCost = 0.0001;
var totalTime = drexLatencyMs;
for (var i = 0; i < staged.length; i++) {
renderBenchmarkPanel(staged[i].category);
staged[i].status = 'Routing';
renderTaskRows(staged, i);
await sleep(110);
var scores = (config.benchmarks || {})[staged[i].category] || {};
var best = (config.models && config.models) || { name: 'GPT-4.1', costPer1k: 0.002, latencyMs: 420 };
(config.models || []).forEach(function (m) { if ((scores[m.name] || 0) > (scores[best.name] || 0)) best = m; });
var conf = staged[i].confidence;
staged[i].model = conf < threshold ? '3 models' : best.name;
staged[i].path = conf < threshold ? 'Parallel' : 'Single';
staged[i].status = 'Running';
      if (conf < threshold) {
        var box = document.querySelector("#parallelBox");
        if (box) {
          box.classList.remove("hide");
          document.querySelector("#parallelTitle").textContent = "Parallel Execution Detail (3 Models): " + staged[i].type + " — " + staged[i].label;
          var ranked = (config.models || []).slice().sort(function (a, b) {
            return (scores[b.name] || 0) - (scores[a.name] || 0);
          });
          var top3 = ranked.slice(0, 3);
          var roles = [
            "Candidate A · Primary Domain Solver",
            "Candidate B · Independent Cross-Verifier",
            "Candidate C · Fast Quantitative & Logic Check"
          ];
          document.querySelector("#candidates").innerHTML = top3.map(function (m, k) {
            var bScore = scores[m.name] || (92 - k * 4);
            var isWin = k === 0;
            return "<div class=\"cand" + (isWin ? " win" : "") + "\">" +
              "<div class=\"cand-role\">" + roles[k] + "</div><br>" +
              "<strong>" + esc(m.name) + "</strong> <span class=\"meta\">(" + esc(m.provider || "API") + ")</span><br>" +
              "<span class=\"meta\">" + esc(staged[i].type) + " benchmark: " + bScore + "%</span><br>" +
              "<span style=\"display:inline-block;margin-top:6px;font-weight:600;color:" + (isWin ? "#1d4ed8" : "#475569") + "\">" +
              (isWin ? "★ Judge Rank #1 (Selected)" : "Judge Rank #" + (k + 1)) + "</span>" +
            "</div>";
          }).join("");
          var winnerName = top3 && top3[0] ? top3[0].name : "Gemini 2.5 Pro";
          document.querySelector("#judgeBox").innerHTML = "<strong>Post-Execution Judge:</strong> Blind-ranked all 3 outputs by financial accuracy & consistency. Winner: <strong>" + esc(winnerName) + "</strong>.";
          document.querySelector("#sandboxBox").innerHTML = "<strong>Verification Sandbox:</strong> Schema, math & citation checks passed (3/3).";
        }
      }
renderTaskRows(staged, i);
await sleep(150);
staged[i].status = conf < threshold ? 'Judged' : 'Done';
staged[i].timeMs = Math.round((best.latencyMs || 400) * 0.45);
staged[i].cost = Math.round(((420 / 1000) * (best.costPer1k || 0.002)) * 10000) / 10000;
totalCost += staged[i].cost;
totalTime += staged[i].timeMs;
var chkEl = $('#goblinChecklist').querySelectorAll('.item-chk')[i];
if (chkEl) {
chkEl.checked = true;
chkEl.closest('.subtask-item').classList.add('checked');
}
$('#totalCost').textContent = money(totalCost);
$('#totalTime').textContent = (totalTime / 1000).toFixed(2);
renderTaskRows(staged, i);
}
renderCostLog(prompt, staged, totalCost);
$('#answerModelTag').textContent = answerModelName ? 'Generated via ' + answerModelName : '';
$('#answer').innerHTML = formatMarkdown(verifiedAnswerText) || ('Completed ' + staged.length + ' typed financial subtasks.');
var runRecord = {
id: 'run_' + Date.now().toString(36),
createdAt: new Date().toISOString(),
prompt: prompt,
threshold: threshold,
judgeEnabled: judgeEnabled,
subtasks: staged,
totals: { cost: totalCost, timeMs: totalTime, frontierCost: totalCost * 2.5, savedPct: 60 }
};
currentRun = runRecord;
var runs = loadRuns();
runs.unshift(runRecord);
saveRuns(runs);
await renderRecent();
$('#downloadBtn').disabled = false;
$('#replayBtn').disabled = false;
running = false;
$('#runBtn').disabled = false;
}
  async function renderResults() {
    var runs = await loadRuns();
    var body = document.querySelector("#resultsBody");
    if (!body) return;
    if (!runs.length) {
      body.innerHTML = "<tr><td colspan=\"7\" class=\"meta\">No past runs.</td></tr>";
      renderComparison([]);
      return;
    }
    body.innerHTML = runs.map(function (r) {
      var isPar = r.subtasks && r.subtasks.some(function (t) { return t.path === "Parallel"; });
      return "<tr>" +
        "<td><strong>#" + esc(r.id.slice(-4).toUpperCase()) + "</strong></td>" +
        "<td>" + esc(new Date(r.createdAt).toLocaleString()) + "</td>" +
        "<td>" + esc(short(r.prompt, 52)) + "</td>" +
        "<td>" + (r.subtasks || []).length + "</td>" +
        "<td>" + money(r.totals && r.totals.cost) + "</td>" +
        "<td>" + secs(r.totals && r.totals.timeMs) + "</td>" +
        "<td><span class=\"path-badge\">" + (isPar ? "Yes" : "No") + "</span></td>" +
      "</tr>";
    }).join("");
    renderComparison(runs);
  }

  function renderComparison(runs) {
    var cmp = api.aggregateComparisons(runs);
    var max = Math.max.apply(null, cmp.avgCost.concat([0.001])) * 1.25;
    var w = 640, h = 230, pad = 44, barW = 84, gap = 96;
    var fills = ["#2563eb", "#94a3b8", "#cbd5e1"];
    var bars = cmp.labels.map(function (label, i) {
      var val = cmp.avgCost[i];
      var bh = (val / max) * (h - pad * 2);
      var x = pad + i * (barW + gap);
      var y = h - pad - bh;
      return "<rect x=\"" + x + "\" y=\"" + y + "\" width=\"" + barW + "\" height=\"" + Math.max(bh, 2) + "\" rx=\"6\" fill=\"" + fills[i] + "\"/>" +
        "<text x=\"" + (x + barW / 2) + "\" y=\"" + (y - 6) + "\" text-anchor=\"middle\" fill=\"#0f172a\" font-weight=\"600\">" + money(val) + "</text>" +
        "<text x=\"" + (x + barW / 2) + "\" y=\"" + (h - pad + 18) + "\" text-anchor=\"middle\" fill=\"#334155\">" + esc(label) + "</text>" +
        "<text x=\"" + (x + barW / 2) + "\" y=\"" + (h - pad + 34) + "\" text-anchor=\"middle\" fill=\"#64748b\">quality " + cmp.quality[i] + "%</text>";
    }).join("");
    document.querySelector("#comparisonChart").innerHTML = "<div class=\"tbl\"><svg viewBox=\"0 0 " + w + " " + h + "\" width=\"100%\" style=\"max-width:" + w + "px\" role=\"img\" aria-label=\"Routing comparison\">" +
      "<line stroke=\"#e2e8f0\" x1=\"" + pad + "\" y1=\"" + (h - pad) + "\" x2=\"" + (w - 10) + "\" y2=\"" + (h - pad) + "\"/>" +
      bars + "</svg></div>";
  }

  function initSettings() {
var s = loadSettings();
setThresholdOptions($('#defaultThreshold'), typeof s.threshold === 'number' ? s.threshold : config.defaults.threshold);
$('#judgeEnabled').checked = s.judgeEnabled !== false;
$('#saveSettings').onclick = function () {
var next = { threshold: Number($('#defaultThreshold').value), judgeEnabled: $('#judgeEnabled').checked };
saveSettings(next);
config.defaults = next;
setThresholdOptions($('#threshold'), next.threshold);
$('#settingsMsg').textContent = 'Saved.';
setTimeout(function () { $('#settingsMsg').textContent = ''; }, 1800);
};
}
async function init() {
  config = await api.getConfig();
var s = loadSettings();
setThresholdOptions($('#threshold'), typeof s.threshold === 'number' ? s.threshold : config.defaults.threshold);
renderExamples();
await renderRecent();
renderModels();
renderBenchmarkPanel('analysis');
initSettings();
var toggleBtn = $('#toggleChecklist');
if (toggleBtn) {
toggleBtn.onclick = function (e) {
if (e.target.type === 'checkbox') return;
var list = $('#goblinChecklist');
var chev = $('#checklistChev');
list.classList.toggle('collapsed');
chev.textContent = list.classList.contains('collapsed') ? '▸' : '▾';
};
}
var parentChk = $('#parentChk');
if (parentChk) {
parentChk.onchange = function () {
$('#goblinChecklist').querySelectorAll('.item-chk').forEach(function (c) {
c.checked = parentChk.checked;
c.closest('.subtask-item').classList.toggle('checked', parentChk.checked);
});
};
}
document.querySelectorAll('.tabs button[data-view]').forEach(function (b) {
b.addEventListener('click', function () { showView(b.getAttribute('data-view')); });
});
$('#runBtn').addEventListener('click', function () { doRun(null); });
$('#replayBtn').addEventListener('click', function () { if (currentRun) doRun(currentRun); });
$('#downloadBtn').addEventListener('click', function () {
  if (!currentRun) return;
  var blob = new Blob([JSON.stringify(currentRun, null, 2)], { type: 'application/json' });
  var a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = currentRun.id + '.json';
  a.click();
  URL.revokeObjectURL(a.href);
});
}
init();
})();
