// Second authentic capture pass: sports page, a delivered public report, hi-res brand logo.
// Usage: node promo/capture2.cjs <outdir> <playwright-core path>
const out = process.argv[2]; const { chromium } = require(process.argv[3]); const fs = require('fs');
(async () => {
  const proxy = process.env.HTTPS_PROXY || process.env.https_proxy;
  const b = await chromium.launch({ proxy: proxy ? { server: proxy } : undefined, args: ['--ignore-certificate-errors'] });
  const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2, ignoreHTTPSErrors: true });
  const p = await ctx.newPage();
  const shot = async (url, name) => { try {
    await p.goto(url, { waitUntil: 'networkidle', timeout: 45000 }).catch(e => console.log('goto', e.message));
    await p.waitForTimeout(7000);
    await p.screenshot({ path: `${out}/${name}.png` });
    await p.screenshot({ path: `${out}/${name}_full.png`, fullPage: true });
    fs.writeFileSync(`${out}/${name}.txt`, await p.evaluate(() => location.href + '\n' + document.body.innerText));
  } catch (e) { console.log(name, e.message); } };
  await shot('https://imdpicks.com/#/sports', 'sports');
  await shot('https://imdpicks.com/#/r/0xc2f1dc5a545184c011abf99c458c403f8fa5a0e33f370555f08ba9a11752342f/26523980', 'report');
  const c2 = await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 8, ignoreHTTPSErrors: true });
  const q = await c2.newPage();
  await q.goto('https://imdpicks.com/', { waitUntil: 'networkidle', timeout: 45000 }).catch(() => {});
  await q.waitForTimeout(3000);
  try { await q.locator('a[href="#/"]').first().screenshot({ path: out + '/brand.png', omitBackground: true }); } catch (e) { console.log('brand', e.message); }
  await b.close();
})();
