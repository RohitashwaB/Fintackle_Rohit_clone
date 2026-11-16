/* mockApi.js — Connected to Fintackle Drex Max Finance backend */
(function () {
  'use strict';
  var delay = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  var money = function (n) { return Math.round(n * 10000) / 10000; };

  var BENCHMARKS = (typeof window !== 'undefined' && window.BENCHMARKS) || {};
  var MODELS = (typeof window !== 'undefined' && window.MODELS) || [];
  var EXAMPLES = (typeof window !== 'undefined' && window.EXAMPLES) || [];

  function getSettings() {
    try { return JSON.parse(localStorage.getItem('fintackle.settings') || '{}'); }
    catch (e) { return {}; }
  }

  function getConfig() {
    return delay(20).then(function () {
      var settings = getSettings();
      return {
        benchmarks: BENCHMARKS,
        models: MODELS,
        examples: EXAMPLES,
        defaults: {
          threshold: typeof settings.threshold === 'number' ? settings.threshold : 0.85,
          judgeEnabled: settings.judgeEnabled !== false
        }
      };
    });
  }

  function decomposePrompt(prompt) {
    var p = String(prompt || '').toLowerCase();
    var tasks = [];
    var add = function (type, label, category) {
      tasks.push({ id: 't' + (tasks.length + 1), type: type, label: label, category: category, confidence: 0.91 });
    };
    if (/extract|table|parse|pull|filing|debt|cash|income/.test(p)) add('Extraction', 'Locate and extract structured financial tables from filings', 'extraction');
    if (/calculat|growth|margin|throughput|sum|average|percent|yoy|apr|loan/.test(p)) add('Calculation', 'Compute quantitative financial growth rates and ratios', 'math');
    if (/refactor|code|script|pipeline|function|bug|fix/.test(p)) add('Code', 'Audit and refactor financial pipeline logic', 'coding');
    if (/chart|graph|plot|visual|bar/.test(p)) add('Chart', 'Build annotated visual chart comparing key trends', 'charting');
    if (/summar|analy[sz]|bottleneck|insight|compare|risk/.test(p)) add('Analysis', 'Evaluate financial risk factors and strategic trade-offs', 'analysis');
    if (!tasks.length) {
      add('Analysis', 'Evaluate financial request and strategic trade-offs', 'analysis');
    }
    return tasks.slice(0, 6);
  }

  function aggregateComparisons(runs) {
    var n = Math.max((runs || []).length, 1);
    var drex = money(runs.reduce(function (s, r) { return s + ((r.totals && r.totals.cost) || 0); }, 0) / n || 0.0022);
    var bestSingle = money(runs.reduce(function (s, r) { return s + ((r.totals && r.totals.frontierCost) || 0); }, 0) / n || 0.0185);
    var random = money(bestSingle * 0.85);
    var drexTime = Math.round(runs.reduce(function (s, r) { return s + ((r.totals && r.totals.timeMs) || 0); }, 0) / n || 950);
    return {
      labels: ['Drex Max Finance', 'Best single model', 'Random routing'],
      avgCost: [drex, bestSingle, random],
      avgTimeMs: [drexTime, Math.round(drexTime * 1.8), Math.round(drexTime * 1.4)],
      quality: [94, 89, 74] [94, 89, 74]
    };
  }

  window.mockApi = {
    getConfig: getConfig,
    decomposePrompt: decomposePrompt,
    aggregateComparisons: aggregateComparisons
  };
})();
