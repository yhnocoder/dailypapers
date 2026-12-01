// node check_issue.js <topic> <key> [paperId ...]   (site served on :8766)
const { chromium } = require('playwright');
(async () => {
  const [topic, key, ...ids] = process.argv.slice(2);
  const b = await chromium.launch();
  let bad = 0;
  for (const w of [1280, 400]) {
    const p = await b.newPage({ viewport: { width: w, height: 900 } });
    const errs = [];
    p.on('pageerror', e => errs.push(String(e)));
    await p.goto(`http://localhost:8766/index.html#${topic}-${key}`);
    await p.waitForSelector('article', { timeout: 20000 });
    await p.waitForTimeout(2500);
    const r = await p.evaluate(async (ids) => {
      const g = await (await fetch('data/glossary.json')).json();
      const have = new Set(g.terms.map(t => t.id));
      const terms = [...document.querySelectorAll('.term')];
      const badTerms = terms.map(t => t.dataset.id || t.dataset.term || t.getAttribute('data-g')).filter(i => i && !have.has(i));
      const links = [...document.querySelectorAll('a.pref[data-ref]')].map(a => a.dataset.ref);
      const missing = [...new Set(links)].filter(i => !document.getElementById('p-' + i));
      return { sw: document.documentElement.scrollWidth, vw: window.innerWidth, terms: terms.length, badTerms,
               links: links.length, missing, stars: document.querySelectorAll('.st').length,
               hot: /今日热点/.test(document.body.innerText), found: ids.map(i => !!document.getElementById('p-' + i)),
               arts: document.querySelectorAll('article').length, termAttrs: terms[0] ? terms[0].outerHTML.slice(0, 160) : '' };
    }, ids);
    const ok = !errs.length && r.sw === r.vw && !r.badTerms.length && !r.missing.length && r.found.every(Boolean);
    if (!ok) bad++;
    console.log(w, ok ? 'OK' : 'FAIL', JSON.stringify(r), errs);
    if (w === 1280) await p.screenshot({ path: process.env.SHOT || '/dev/null', fullPage: false }).catch(() => {});
    await p.close();
  }
  await b.close();
  process.exit(bad ? 1 : 0);
})();
