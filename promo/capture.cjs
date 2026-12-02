// Authentic capture of https://imdpicks.com (screenshots + screen recording). Usage: node promo/capture.cjs <outdir> <playwright-module-path>
const out = process.argv[2]; const { chromium } = require(process.argv[3]);
(async () => {
  const proxy = process.env.HTTPS_PROXY || process.env.https_proxy;
  const b = await chromium.launch({ proxy: proxy ? { server: proxy } : undefined, args: ['--ignore-certificate-errors'] });
  const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2, ignoreHTTPSErrors: true, recordVideo: { dir: out + '/rec', size: { width: 1920, height: 1080 } } });
  const p = await ctx.newPage();
  await p.goto('https://imdpicks.com', { waitUntil: 'networkidle', timeout: 60000 }).catch(e => console.log('goto', e.message));
  await p.waitForTimeout(3000);
  await p.screenshot({ path: out + '/home.png' });
  await p.screenshot({ path: out + '/home_full.png', fullPage: true });
  try { const lg = p.locator('header img, nav img, img[alt*=logo i], header svg, nav svg').first(); if (await lg.count()) await lg.screenshot({ path: out + '/logo.png', omitBackground: true, timeout: 5000 }); } catch (e) { console.log('logo', e.message); }
  const txt = await p.evaluate(() => document.body.innerText); require('fs').writeFileSync(out + '/home.txt', txt);
  const links = await p.evaluate(() => [...document.querySelectorAll('a,button')].map(e => (e.tagName + ' ' + e.innerText.trim().slice(0,40) + ' ' + (e.href||''))));
  require('fs').writeFileSync(out + '/links.txt', links.join('\n'));
  // scroll recording
  for (let y = 0; y < 6; y++) { await p.mouse.wheel(0, 700); await p.waitForTimeout(900); }
  await p.evaluate(() => window.scrollTo(0, 0)); await p.waitForTimeout(800);
  // try sample / report pages
  for (const re of [/report/i, /sample|example|demo/i]) {
    const a = p.locator('a,button').filter({ hasText: re }).first();
    if (await a.count()) { try { await a.click({ timeout: 4000 }); await p.waitForTimeout(3500); await p.screenshot({ path: out + '/report.png' }); await p.screenshot({ path: out + '/report_full.png', fullPage: true }); require('fs').writeFileSync(out + '/report.txt', await p.evaluate(() => location.href + '\n' + document.body.innerText)); for (let y=0;y<5;y++){await p.mouse.wheel(0,700);await p.waitForTimeout(900);} await p.goto('https://imdpicks.com', { waitUntil: 'networkidle' }).catch(()=>{}); await p.waitForTimeout(1500); break; } catch (e) { console.log('rep', e.message); } }
  }
  const c = p.locator('button').filter({ hasText: /connect/i }).first();
  if (await c.count()) { try { await c.click({ timeout: 5000 }); await p.waitForTimeout(2500); await p.screenshot({ path: out + '/connect.png' }); } catch (e) { console.log('connect', e.message); } }
  await p.keyboard.press('Escape'); await p.waitForTimeout(1000);
  const s = p.locator('a,button').filter({ hasText: /sport|NBA|NFL|NHL|soccer|football|basketball|hockey|MMA|UFC/i });
  console.log('sport elems', await s.count());
  await p.screenshot({ path: out + '/after.png' });
  await ctx.close(); await b.close();
})();
