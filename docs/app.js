(function () {
  // Both pages (docs/index.html and docs/ar/index.html) share this file. The page language picks the strings.
  var STR = {
    en: {
      names: {
        rsi30: ['RSI below 30', 'called oversold'], fear10: ['Extreme fear', 'Fear & Greed at 10 or lower'],
        below_realized: ['Price below realized price', 'the average holder is at a loss'], below_200w: ['Price below the 200-week average', 'the long-term line'],
        death_cross: ['Death cross', '50-day average under the 200-day'], rsi70: ['RSI above 70', 'called overbought'],
        greed90: ['Extreme greed', 'Fear & Greed at 90 or higher'], mvrv3: ['MVRV above 3', 'price at three times the average cost'],
        mayer24: ['Mayer Multiple above 2.4', 'price far above the 200-day average'], golden_cross: ['Golden cross', '50-day average over the 200-day']
      },
      group: { low: 'Signals of fear or weakness', high: 'Signals of greed or strength' },
      cols: ['Signal date', 'Price then', '30 days', '90 days', '180 days', '1 year'],
      locale: 'en-GB', month: 'short', now: 'on now', of: '{a} of {n}', none: 'no finished cases', vs: '{a}, all days {z}', higher: 'Price higher later: ',
      rule: 'Rule: {r}.', med: 'Typical change (median) over this horizon: {m}. Worst case {w}, best case {b}. Counted since {y}.',
      k1: 'Signals on now', k1s: '{l} fear or weakness, {h} greed or strength', k2: 'Past episodes counted', k2s: 'since 2014, all ten together',
      k3: 'Signals with few cases', k3s: 'fewer than 10: read with care', k4: 'Bitcoin price', k4s: 'daily close, {d}',
      built: 'Last build: {t}.', err: 'Could not load data/signal-record.json.'
    },
    ar: {
      names: {
        rsi30: ['مؤشر RSI تحت 30', 'تُسمى ذروة بيع', 'يغلق مؤشر القوة النسبية لأربعة عشر يوماً تحت 30.'],
        fear10: ['خوف شديد جداً', 'المؤشر عند 10 أو أقل', 'يسجل مؤشر الخوف والطمع 10 أو أقل. بدأ المؤشر في شباط 2018.'],
        below_realized: ['السعر تحت السعر المحقق', 'الحائز المتوسط في خسارة', 'يغلق السعر تحت متوسط كلفة كل العملات.'],
        below_200w: ['السعر تحت متوسط 200 أسبوع', 'خط المدى الطويل', 'يغلق السعر تحت متوسطه في آخر 1,400 يوم.'],
        death_cross: ['تقاطع الموت', 'متوسط 50 يوماً تحت متوسط 200 يوم', 'ينزل متوسط السعر في 50 يوماً تحت متوسطه في 200 يوم.'],
        rsi70: ['مؤشر RSI فوق 70', 'تُسمى ذروة شراء', 'يغلق مؤشر القوة النسبية لأربعة عشر يوماً فوق 70.'],
        greed90: ['طمع شديد جداً', 'المؤشر عند 90 أو أكثر', 'يسجل مؤشر الخوف والطمع 90 أو أكثر. بدأ المؤشر في شباط 2018.'],
        mvrv3: ['مؤشر MVRV فوق 3', 'السعر ثلاثة أضعاف متوسط الكلفة', 'يغلق السعر فوق ثلاثة أضعاف السعر المحقق.'],
        mayer24: ['مضاعف ماير فوق 2.4', 'السعر بعيد فوق متوسط 200 يوم', 'يغلق السعر فوق 2.4 ضعف متوسطه في 200 يوم.'],
        golden_cross: ['التقاطع الذهبي', 'متوسط 50 يوماً فوق متوسط 200 يوم', 'يصعد متوسط السعر في 50 يوماً فوق متوسطه في 200 يوم.']
      },
      group: { low: 'إشارات خوف أو ضعف', high: 'إشارات طمع أو قوة' },
      cols: ['تاريخ الإشارة', 'السعر حينها', '30 يوماً', '90 يوماً', '180 يوماً', 'سنة'],
      locale: 'ar-SY-u-nu-latn', month: 'long', now: 'ظاهرة الآن', of: '{a} من {n}', none: 'لا حالات مكتملة', vs: '{a}، وكل الأيام {z}', higher: 'السعر أعلى لاحقاً: ',
      rule: '{r}', med: 'التغيّر المعتاد (الوسيط) في هذه المدة: {m}. أسوأ حالة {w}، وأفضل حالة {b}. الحساب منذ {y}.',
      k1: 'إشارات ظاهرة الآن', k1s: 'خوف أو ضعف: {l}، طمع أو قوة: {h}', k2: 'الحالات السابقة المحسوبة', k2s: 'منذ 2014، للإشارات العشر معاً',
      k3: 'إشارات حالاتها قليلة', k3s: 'أقل من 10 حالات، تُقرأ بحذر', k4: 'سعر البيتكوين', k4s: 'إغلاق يومي، {d}',
      built: 'آخر تحديث: {t}.', err: 'تعذّر تحميل البيانات.'
    }
  };
  var AR = document.documentElement.lang === 'ar', T = STR[AR ? 'ar' : 'en'], NAMES = T.names, GROUP = T.group;
  var num = function (s) { return AR ? '\u2066' + s + '\u2069' : s; };
  var fill = function (t, o) { return t.replace(/\{(\w)\}/g, function (_, k) { return o[k]; }); };
  var $ = function (id) { return document.getElementById(id); };
  var el = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  var n0 = function (v) { return Math.round(v).toLocaleString('en-US'); };
  var dl = function (iso) { return new Date(iso + 'T00:00:00Z').toLocaleDateString(T.locale, { day: 'numeric', month: T.month, year: 'numeric', timeZone: 'UTC' }); };
  var pct = function (v) { if (v == null) return '-'; var r = Math.round(v); return num((r > 0 ? '+' : r < 0 ? '−' : '') + Math.abs(r) + '%'); };
  var kpi = function (l, v, s) { var d = el('div', 'kpi'); d.append(el('div', 'l', l), el('div', 'v', v), el('div', 's', s)); return d; };
  var D, H = '90', open = {};

  function table(s) {
    var w = el('div', 'scroll'), t = el('table'), th = el('thead'), hr = el('tr'), b = el('tbody');
    T.cols.forEach(function (x, i) { hr.append(el('th', i ? 'n' : '', x)); });
    th.append(hr);
    s.episodes.slice().reverse().forEach(function (e) {
      var r = el('tr'); r.append(el('td', '', dl(e.date)), el('td', 'n', num('$' + n0(e.price))));
      ['30', '90', '180', '365'].forEach(function (h) { r.append(el('td', 'n', pct(e[h]))); });
      b.append(r);
    });
    t.append(th, b); w.append(t); return w;
  }

  function row(s) {
    var a = s.after[H], z = s.all[H], N = NAMES[s.id] || [s.id, ''], few = a.n < (D.few || 10);
    var d = el('details', 'sg'), m = el('summary'), nm = el('div', 'nm', N[0]);
    if (s.active) nm.append(el('span', 'chip', T.now));
    nm.append(el('small', '', N[1]));
    var t = el('div', 'trk'); t.append(el('i'));
    if (a.share != null) { var g = el('i', 'gap'); g.style.left = Math.min(a.share, z.share) + '%'; g.style.width = Math.abs(a.share - z.share) + '%'; t.append(g); }
    var u = el('u'); u.style.left = z.share + '%'; t.append(u);
    if (a.share != null) { var p = el('b', few ? 'few' : ''); p.style.left = a.share + '%'; t.append(p); }
    var main = a.n ? fill(T.of, { a: a.up, n: a.n }) : T.none;
    var sub = fill(T.vs, { a: a.share != null ? num(Math.round(a.share) + '%') : '-', z: num(Math.round(z.share) + '%') });
    var r = el('div', 'r'); r.append(el('strong', '', main), el('small', '', sub));
    m.append(nm, t, r); m.setAttribute('aria-label', N[0] + '. ' + T.higher + main + '. ' + sub + '.');
    var box = el('div', 'in');
    box.append(el('p', '', fill(T.rule, { r: N[2] || s.rule })));
    if (a.n) box.append(el('p', '', fill(T.med, { m: pct(a.median), w: pct(a.worst), b: pct(a.best), y: s.from.slice(0, 4) })));
    box.append(table(s));
    d.append(m, box); d.open = !!open[s.id];
    d.addEventListener('toggle', function () { open[s.id] = d.open; });
    return d;
  }

  function draw() {
    var L = $('list'); L.innerHTML = '';
    ['low', 'high'].forEach(function (k) {
      L.append(el('p', 'grp', GROUP[k]));
      D.signals.filter(function (s) { return s.side === k; }).forEach(function (s) { L.append(row(s)); });
    });
  }

  fetch((AR ? '../' : '') + 'data/signal-record.json', { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) {
    D = d; if (!d.signals || !d.signals.length) throw 0;
    var on = d.signals.filter(function (s) { return s.active; }), lo = on.filter(function (s) { return s.side === 'low'; }).length;
    var tot = d.signals.reduce(function (a, s) { return a + s.episodes.length; }, 0);
    var small = d.signals.filter(function (s) { return s.episodes.length < (d.few || 10); }).length;
    var k = $('kpis'); k.innerHTML = '';
    k.append(kpi(T.k1, num(on.length + ' / ' + d.signals.length), fill(T.k1s, { l: lo, h: on.length - lo })),
      kpi(T.k2, n0(tot), T.k2s),
      kpi(T.k3, num(small + ' / ' + d.signals.length), T.k3s),
      kpi(T.k4, num('$' + n0(d.price)), fill(T.k4s, { d: dl(d.updated) })));
    if (d.generated) $('gen').textContent = fill(T.built, { t: num(d.generated.replace('T', ' ').replace('+00:00', ' UTC')) });
    draw();
    document.querySelectorAll('#tabs button').forEach(function (b) {
      b.addEventListener('click', function () {
        document.querySelectorAll('#tabs button').forEach(function (z) { z.classList.remove('on'); });
        b.classList.add('on'); H = b.dataset.h; draw();
      });
    });
  }).catch(function () { var k = $('kpis'); k.innerHTML = ''; k.append(kpi('', '', T.err)); });
})();
