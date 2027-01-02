// Canadian self-employed tax estimate. Rates: CRA guide T4127 (122nd to 124th editions).
// 2026 uses the full-year rates for BC, NL and PE, which changed on July 1, 2026.
(function (root) {
  var Y = {
    2026: {
      fed: { t: [0, 58523, 117045, 181440, 258482], r: [.14, .205, .26, .29, .33], bpa: [16452, 14829, 181440, 258482], cea: 1501 },
      cpp: { ympe: 74600, yampe: 85000, base: .0495 }, ei: { rate: .0163, max: 1123.07 },
      on: { s: 300, v: [5818, 7446] },
      p: {
        AB: { t: [0, 61200, 154259, 185111, 246813, 370220], r: [.08, .10, .12, .13, .14, .15], b: 22769 },
        BC: { t: [0, 50363, 100728, 115648, 140430, 190405, 265545], r: [.056, .077, .105, .1229, .147, .168, .205], b: 13216 },
        MB: { t: [0, 47000, 100000], r: [.108, .1275, .174], b: 15780 },
        NB: { t: [0, 52333, 104666, 193861], r: [.094, .14, .16, .195], b: 13664 },
        NL: { t: [0, 44678, 89354, 159528, 223340, 285319, 570638, 1141275], r: [.087, .145, .158, .178, .198, .208, .213, .218], b: 13094 },
        NS: { t: [0, 30995, 61991, 97417, 157124], r: [.0879, .1495, .1667, .175, .21], b: 11932 },
        NT: { t: [0, 53003, 106009, 172346], r: [.059, .086, .122, .1405], b: 18198 },
        NU: { t: [0, 55801, 111602, 181439], r: [.04, .07, .09, .115], b: 19659 },
        ON: { t: [0, 53891, 107785, 150000, 220000], r: [.0505, .0915, .1116, .1216, .1316], b: 12989 },
        PE: { t: [0, 33928, 65820, 106890, 142520, 200000], r: [.095, .1347, .166, .1762, .19, .20], b: 15000 },
        SK: { t: [0, 54532, 155805], r: [.105, .125, .145], b: 20381 },
        YT: { t: [0, 58523, 117045, 181440, 500000], r: [.064, .09, .109, .128, .15], b: 0 }
      }
    },
    2027: {
      fed: { t: [0, 60044, 120088, 186157, 265203], r: [.14, .205, .26, .29, .33], bpa: [16879, 15214, 186157, 265203], cea: 1540 },
      cpp: { ympe: 76700, yampe: 87400, base: .0475 }, ei: { rate: .0164, max: 1161.12 },
      on: { s: 306, v: [5940, 7603] },
      p: {
        AB: { t: [0, 62424, 157344, 188813, 251750, 377625], r: [.08, .10, .12, .13, .14, .15], b: 23225 },
        BC: { t: [0, 50363, 100728, 115648, 140430, 190405, 265545], r: [.056, .077, .105, .1229, .147, .168, .205], b: 13216 },
        MB: { t: [0, 47000, 100000], r: [.108, .1275, .174], b: 15780 },
        NB: { t: [0, 53693, 107388, 198902], r: [.094, .14, .16, .195], b: 14019 },
        NL: { t: [0, 46152, 92303, 164792, 230710, 294734, 589469, 1178938], r: [.087, .145, .158, .178, .198, .208, .213, .218], b: 15495 },
        NS: { t: [0, 32080, 64160, 100827, 162624], r: [.0879, .1495, .1667, .175, .21], b: 12350 },
        NT: { t: [0, 54381, 108765, 176827], r: [.059, .086, .122, .1405], b: 18672 },
        NU: { t: [0, 57252, 114503, 186156], r: [.04, .07, .09, .115], b: 20170 },
        ON: { t: [0, 55023, 110049, 150000, 220000], r: [.0505, .0915, .1116, .1216, .1316], b: 13261 },
        PE: { t: [0, 33928, 65820, 106890, 142520, 200000], r: [.095, .1347, .166, .1762, .19, .20], b: 15000 },
        SK: { t: [0, 55950, 159856], r: [.105, .125, .145], b: 21411 },
        YT: { t: [0, 60044, 120088, 186157, 500000], r: [.064, .09, .109, .128, .15], b: 0 }
      }
    }
  };
  var EX = 3500, ENH = .01, CPP2 = .04;
  function pos(x) { return x > 0 ? x : 0; }
  function brackets(a, t, r) {
    var s = 0;
    for (var i = 0; i < t.length; i++) s += r[i] * pos(Math.min(a, i + 1 < t.length ? t[i + 1] : Infinity) - t[i]);
    return s;
  }
  function fade(n, hi, lo, from, to) { return n <= from ? hi : n >= to ? lo : hi - (n - from) * (hi - lo) / (to - from); }
  function healthPremium(a) {
    if (a <= 20000) return 0;
    if (a <= 36000) return Math.min(300, .06 * (a - 20000));
    if (a <= 48000) return Math.min(450, 300 + .06 * (a - 36000));
    if (a <= 72000) return Math.min(600, 450 + .25 * (a - 48000));
    if (a <= 200000) return Math.min(750, 600 + .25 * (a - 72000));
    return Math.min(900, 750 + .25 * (a - 200000));
  }
  // Tax and CPP for one person with business profit `net`, job pay `job` and `other` income that has no CPP, such as net rent.
  function total(year, prov, net, job, other) {
    var y = Y[year], p = y.p[prov], c = y.cpp, all = net + job;
    var one = pos(Math.min(job, c.ympe) - EX), two = pos(Math.min(job, c.yampe) - c.ympe);
    var sOne = pos(Math.min(all, c.ympe) - EX) - one, sTwo = pos(Math.min(all, c.yampe) - c.ympe) - two;
    var cpp = 2 * (c.base + ENH) * sOne + 2 * CPP2 * sTwo;
    var deduct = (c.base + 2 * ENH) * sOne + 2 * CPP2 * sTwo + ENH * one + CPP2 * two;
    var a = pos(all + (other || 0) - deduct);
    var ei = Math.min(job * y.ei.rate, y.ei.max);
    var paid = c.base * (sOne + one) + ei;
    var b = y.fed.bpa, bpa = fade(a, b[0], b[1], b[2], b[3]), cea = Math.min(job, y.fed.cea);
    var fed = pos(brackets(a, y.fed.t, y.fed.r) - y.fed.r[0] * (bpa + paid + cea));
    var pb = prov === 'YT' ? bpa + cea : prov === 'MB' ? fade(a, p.b, 0, 200000, 400000) : p.b;
    var pt = pos(brackets(a, p.t, p.r) - p.r[0] * (pb + paid));
    if (prov === 'ON') {
      pt += .2 * pos(pt - y.on.v[0]) + .36 * pos(pt - y.on.v[1]);
      pt -= Math.min(pt, pos(2 * y.on.s - pt));
      pt += healthPremium(a);
    }
    if (prov === 'BC') pt -= Math.min(pt, pos(a <= 25570 ? 690 : 690 - (a - 25570) * .0356));
    return { fed: fed, prov: pt, cpp: cpp, taxable: a };
  }
  // What the business adds on top of the job.
  function estimate(year, prov, income, expenses, job) {
    var net = pos(income - expenses), w = total(year, prov, net, job || 0), j = total(year, prov, 0, job || 0);
    var o = { net: net, fed: w.fed - j.fed, prov: w.prov - j.prov, cpp: w.cpp };
    o.total = o.fed + o.prov + o.cpp; o.keep = net - o.total; o.rate = net ? o.total / net : 0;
    return o;
  }
  // What net rental income (or a loss) adds on top of the job. No CPP.
  function rental(year, prov, net, job) {
    var w = total(year, prov, 0, job, net), j = total(year, prov, 0, job), o = { net: net, fed: w.fed - j.fed, prov: w.prov - j.prov };
    o.total = o.fed + o.prov; o.keep = net - o.total;
    return o;
  }
  // GST/HST for a year, all customers in the same province. Quick Method rates: CRA guide RC4058.
  var HST = { ON: 13, NS: 14, NB: 15, NL: 15, PE: 15 }, QM = { 5: [.036, .018], 13: [.088, .044], 14: [.094, .047], 15: [.10, .05] };
  function quick(prov, goods, sales, costs) {
    var g = HST[prov] || 5, t = g / 100, o = { rate: QM[g][goods ? 1 : 0], collected: sales * t, itc: costs * t, sales: sales * (1 + t) };
    o.regular = o.collected - o.itc; o.remit = o.sales * o.rate; o.credit = .01 * Math.min(o.sales, 30000);
    o.quick = o.remit - o.credit; o.breakeven = pos((o.collected - o.quick) / t);
    return o;
  }
  // When GST/HST registration starts, from taxable sales in four calendar quarters in a row, oldest first. `last` is the last one, such as [2026, 4].
  // CRA GST/HST Memorandum 2-2: over $30,000 in one quarter counts from that sale. Over four quarters, it counts from the end of the month after the quarter.
  function gstStart(sales, last) {
    var o = { how: '', sum: 0 }, i, n = last[0] * 4 + last[1] - 1;
    for (i = 0; i < 4 && !o.how; i++) {
      o.sum += sales[i];
      if (sales[i] > 30000) o.how = 'one'; else if (o.sum > 30000) o.how = 'four';
      if (o.how) { o.at = i; o.q = [Math.floor((n - 3 + i) / 4), (n - 3 + i) % 4 + 1]; }
    }
    // The first day of the second month after the quarter. Months count from 0, as in Date.
    if (o.how === 'four') { var m = o.q[1] * 3 + 1; o.from = [o.q[0] + Math.floor(m / 12), m % 12, 1]; }
    o.room = pos(30000 - sales[1] - sales[2] - sales[3]);
    return o;
  }
  // Self-employed vehicle claim for a full year. Loan interest limit: $350 a month, $11.66 a day.
  function vehicle(work, all, costs, interest, parking) {
    var o = { share: all > 0 ? Math.min(work / all, 1) : 0, interest: 11.66 * 365 };
    o.costs = costs + Math.min(interest, o.interest); o.claim = o.costs * o.share + parking;
    return o;
  }
  // Business use of home, T2125 line 9945. The claim can't be more than the net income before it; the rest carries forward.
  // CRA Income Tax Folio S4-F2-C2, 2.18 to 2.20 (share) and 2.37 to 2.42 (limit). Use hours 24 and days 365 for a space used only for work.
  function homeOffice(space, home, hours, days, costs, net, carried) {
    var o = { space: home > 0 ? Math.min(space / home, 1) : 0, time: Math.min(hours / 24, 1) * Math.min(days / 365, 1) };
    o.share = o.space * o.time; o.now = costs * o.share; o.ready = o.now + carried;
    o.claim = Math.min(o.ready, pos(net)); o.next = o.ready - o.claim;
    return o;
  }
  // Tax-free per-kilometre allowance.
  var KM = { 2025: .72, 2026: .73, 2027: .77 }; // 2025 is only for the mileage rate page
  function allowance(year, prov, km) {
    var hi = KM[year] + (/NT|NU|YT/.test(prov) ? .04 : 0), lo = hi - .06;
    return { hi: hi, lo: lo, max: Math.min(km, 5000) * hi + pos(km - 5000) * lo };
  }
  // Income tax instalments, four a year, outside Quebec and not for farming or fishing. a and b: net tax owing last year and this year, cA and cB: CPP on the business.
  // `before` is true if net tax owing was over $3,000 two years back. CPP isn't in the $3,000 test but is in the payments (CRA calculation chart, lines 21 to 24).
  // `first` is the March amount on a reminder. September and December then split what is left of last year's total: Income Tax Act 156(1)(b).
  function instalments(a, cA, b, cB, before, first) {
    return { need: b > 3000 && (a > 3000 || !!before), prior: (a + cA) / 4, current: (b + cB) / 4, rest: pos(a + cA - 2 * first) / 2 };
  }
  // One resale. Each place is a list of fees: pct of the price, the sale (price and postage) or the total (with the buyer's sales tax),
  // or a flat amount. `low` and `high` are the order sizes a fee applies to, and `tax` means GST/HST is added on top.
  // Fees checked December 27, 2026. Sources are listed in reseller-profit/index.html.
  var PLACES = {
    ebay: { ship: true, small: [10, 'total'], fees: [
      { id: 'fvf', pct: 13.6, of: 'total', tax: true }, { id: 'order', flat: .40, high: true, tax: true }, { id: 'order10', flat: .30, low: true, tax: true }, { id: 'ad', pct: 0, of: 'total', tax: true }] },
    poshmark: { ship: false, small: [19.99, 'price'], fees: [{ id: 'fee', pct: 20, of: 'price', high: true }, { id: 'fee20', flat: 3.95, low: true }] },
    etsy: { ship: true, fees: [
      { id: 'trans', pct: 6.5, of: 'sale' }, { id: 'pay', pct: 3, of: 'total' }, { id: 'payflat', flat: .25 }, { id: 'reg', pct: .5, of: 'sale', tax: true }, { id: 'list', flat: .28, tax: true }, { id: 'ad', pct: 0, of: 'total', tax: true }] },
    local: { ship: false, fees: [{ id: 'own', flat: 0 }] },
    other: { ship: true, fees: [{ id: 'ownpct', pct: 0, of: 'sale' }, { id: 'own', flat: 0 }] }
  };
  function cents(x) { return Math.round((x + 1e-9) * 100) / 100; }
  // s: price, postIn, cost, postOut, other, buyerTax and feeTax in %. fees: changed fees by id.
  function resale(place, s, fees) {
    var p = PLACES[place], inn = p.ship ? s.postIn : 0, sale = s.price + inn, base = { price: s.price, sale: sale, total: sale + cents(sale * s.buyerTax / 100) };
    var small = p.small && base[p.small[1]] <= p.small[0] + 1e-9, fee = 0, taxed = 0;
    if (s.price > 0) p.fees.forEach(function (f) {
      if (f.low && !small || f.high && small) return;
      var v = fees && fees[f.id] != null ? fees[f.id] : f.of ? f.pct : f.flat, a = cents(f.of ? base[f.of] * v / 100 : v);
      fee += a; if (f.tax) taxed += a;
    });
    var o = { sale: sale, fee: cents(fee), feeTax: cents(taxed * s.feeTax / 100), postOut: p.ship ? s.postOut : 0, cost: s.cost, other: s.other };
    o.fees = cents(o.fee + o.feeTax); o.profit = cents(sale - o.fees - o.postOut - s.cost - s.other);
    o.margin = sale ? o.profit / sale : 0; o.roi = s.cost ? o.profit / s.cost : null;
    return o;
  }
  // Lowest price, to the cent, that leaves at least `target`. Null if no price does.
  function priceFor(place, s, target, fees) {
    var p = PLACES[place], cut = p.small ? pos(p.small[1] === 'total' ? p.small[0] / (1 + s.buyerTax / 100) - s.postIn : p.small[0]) : 0;
    function at(x) { var c = {}; for (var k in s) c[k] = s[k]; c.price = x; return resale(place, c, fees).profit; }
    var parts = cut > .02 ? [[.01, cut], [cut + .01, 1e7]] : [[.01, 1e7]];
    for (var i = 0; i < parts.length; i++) {
      var lo = Math.ceil(parts[i][0] * 100 - 1e-6) / 100, hi = parts[i][1], a = lo, b = hi;
      if (at(hi) < target - 1e-9) continue;
      while (b - a > .005) { var m = (a + b) / 2; if (at(m) < target - 1e-9) a = m; else b = m; }
      for (var n = Math.max(Math.round(lo * 100), Math.floor(b * 100) - 12); n / 100 <= hi + .02; n++) if (at(n / 100) >= target - 1e-9) return n / 100;
    }
    return null;
  }
  var api = { estimate: estimate, total: total, rental: rental, quick: quick, gstStart: gstStart, vehicle: vehicle, homeOffice: homeOffice, allowance: allowance, instalments: instalments, resale: resale, priceFor: priceFor, places: PLACES, years: Y };
  if (typeof module !== 'undefined') module.exports = api; else root.TaxCalc = api;
})(this);
