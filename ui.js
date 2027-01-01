// Shared page helpers.
var UI = (function () {
  var $ = function (i) { return document.getElementById(i); };
  // The first number typed, so "95 m2" is 95. A comma before the last one or two digits is a decimal: "12,50" is 12.50.
  var num = function (e) { var t = (e.value.replace(/\s/g, '').match(/\d[\d,]*(\.\d*)?|\.\d+/) || ['0'])[0]; return Math.min(parseFloat(/^\d+,\d{1,2}$/.test(t) ? t.replace(',', '.') : t.replace(/,/g, '')), 1e8); };
  // "60,000" with a digit deleted leaves "60,00". That comma marked thousands, so drop it rather than read 60.00.
  var kept = false;
  document.addEventListener('beforeinput', function (ev) {
    var e = ev.target, v = e.value, a = e.selectionStart, b = e.selectionEnd;
    kept = /^\d{1,3}(,\d{3})+(\.\d*)?$/.test(v) && (a < b || /^delete/.test(ev.inputType)) && /,/.test(v.slice(0, a) + v.slice(b));
  }, true);
  document.addEventListener('input', function (ev) {
    var e = ev.target;
    if (kept && /,/.test(e.value)) { var c = e.value.slice(0, e.selectionStart).replace(/,/g, '').length; e.value = e.value.replace(/,/g, ''); e.setSelectionRange(c, c); }
    kept = false;
  }, true);
  var money = function (n) { n = (n < 0 ? -1 : 1) * Math.round(Math.abs(n)) || 0; return (n < 0 ? '-$' : '$') + Math.abs(n).toLocaleString('en-CA'); };
  // 100 loonies split by share. parts: [amount, colour, label]. Returns coins per part.
  function coins(parts, whole) {
    var svg = $('coins'), pts = [], s = '', i;
    if (!svg.children.length) {
      for (i = 0; i < 11; i++) { var a = 2 * Math.PI * i / 11 - Math.PI / 2; pts.push((9.6 * Math.cos(a)).toFixed(2) + ' ' + (9.6 * Math.sin(a)).toFixed(2)); }
      for (i = 0; i < 100; i++) s += '<path d="M' + pts.join('L') + 'z" transform="translate(' + (12 + 24 * (i % 10)) + ' ' + (12 + 24 * Math.floor(i / 10)) + ')"/>';
      svg.innerHTML = s;
    }
    var r = parts.map(function (p) { return p[0] / whole * 100; }), f = r.map(Math.floor), left = 100 - f.reduce(function (a, b) { return a + b; }, 0), n = 0;
    r.map(function (_, i) { return i; }).sort(function (a, b) { return (r[b] - f[b]) - (r[a] - f[a]); }).slice(0, left).forEach(function (i) { f[i]++; });
    parts.forEach(function (p, i) { for (var j = 0; j < f[i]; j++) svg.children[n++].setAttribute('fill', p[1]); });
    while (n < 100) svg.children[n++].setAttribute('fill', '#D3E1E8');
    svg.setAttribute('aria-label', parts.length ? 'Of every $100: ' + parts.map(function (p, i) { return '$' + f[i] + ' ' + p[2]; }).join(', ') : 'Nothing to divide up');
    return f;
  }
  function watch(go) {
    $('f').addEventListener('input', go);
    $('f').querySelectorAll('input[inputmode]').forEach(function (e) { e.addEventListener('blur', function () { if (e.value.trim()) e.value = num(e).toLocaleString('en-CA'); }); });
    go();
  }
  return { $: $, num: num, money: money, coins: coins, watch: watch, radio: function (n) { return document.querySelector('[name=' + n + ']:checked').value; } };
})();
