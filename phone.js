// Keeps what was typed when the page is refreshed, in this tab only, and on phones shows the answer at the bottom until the results are in view.
(function () {
  var f = document.getElementById('f'), ans = document.getElementById('ans'), key = 'v:' + location.pathname, more = window.UI && UI.more, kept = false, off = false, mine = false;
  // Fields the page builds itself (x-) are kept through UI.more.
  function els() { return [].filter.call(f.elements, function (e) { return e.type === 'radio' || e.id && !/^x-/.test(e.id); }); }
  var again = document.createElement('div'); again.className = 'again'; again.hidden = true;
  again.innerHTML = '<button type="button">Start over</button><p class="hint">Your numbers stay in this tab if you refresh, until you close it.</p>';
  f.appendChild(again);
  function save() {
    var o = {};
    els().forEach(function (e) { if (e.type !== 'radio') o[e.id] = e.value; else if (e.checked) o[e.name] = e.value; });
    if (more) o['x-'] = more.get();
    try { if (!off) { sessionStorage.setItem(key, JSON.stringify(o)); kept = true; again.hidden = false; } } catch (e) {}
  }
  try {
    var s = JSON.parse(sessionStorage.getItem(key));
    if (s) {
      els().forEach(function (e) {
        var k = e.type === 'radio' ? e.name : e.id, was = e.value; if (!(k in s)) return;
        if (e.type === 'radio') e.checked = e.value === s[k]; else { e.value = s[k]; if (e.selectedIndex === -1) e.value = was; }
      });
      if (more && s['x-']) more.set(s['x-']);
      kept = mine = true; again.hidden = false; f.dispatchEvent(new Event('input'));
    }
  } catch (e) {}
  f.addEventListener('input', function () { mine = true; }, true); // before the page works out the answer
  f.addEventListener('input', function () { save(); show(); });
  f.addEventListener('focusout', function () { if (kept) save(); }); // after the page tidies the number
  again.firstChild.addEventListener('click', function () { off = true; try { sessionStorage.removeItem(key); } catch (e) {} location.reload(); });

  // The strip repeats #ans, which screen readers already get.
  var a = document.createElement('a'), v = window.visualViewport, wide = 0, tall = 0, high = 48;
  a.className = 'peek'; a.href = '#ans'; a.setAttribute('aria-hidden', 'true'); a.tabIndex = -1; document.body.appendChild(a);
  a.addEventListener('click', function (e) { e.preventDefault(); ans.scrollIntoView(); });
  function place() {
    high = a.offsetHeight || high;
    // A phone keyboard takes far more of the height than the address bar does.
    var h = v ? v.height * v.scale : innerHeight; if (innerWidth !== wide) { wide = innerWidth; tall = 0; } tall = Math.max(tall, h);
    a.hidden = tall - h > 120 || ans.getBoundingClientRect().top < innerHeight - high;
  }
  // Until something is typed, the answer is for the sample numbers.
  function show() { a.textContent = (mine ? '' : 'Example: ') + ans.textContent; place(); }
  new MutationObserver(show).observe(ans, { childList: true });
  addEventListener('scroll', place, { passive: true }); addEventListener('resize', place); if (v) v.addEventListener('resize', place);
  show();
})();
