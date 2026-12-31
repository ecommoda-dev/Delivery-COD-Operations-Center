// docs/cod-import-add-check.mjs — v2.21.0: «+ إضافة» لكل صف في جدول الاستيراد · زرار إغلاق أحمر · hover زرار «جاهز للتحصيل» · نافذتا «جاري التحديث» و«ملخّص التحديث»
//   node docs/cod-import-add-check.mjs      (متصفح فعلي + Worker وهمي)
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8' };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]).replace(/^\/+/, ''));
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end('nf'); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); res.end(fs.readFileSync(f));
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${server.address().port}`;
let pass = 0, fail = 0;
const is = (c, m, d = '') => { c ? pass++ : fail++; console.log(c ? '  ✅' : '  ❌', m, !c && d ? `\n       ${d}` : ''); };
const mk = (id, extra = {}) => ({ id, orderId: id, orderName: '#' + id, customerName: 'عميل ' + id, courier: 'Kareem', amount: '300.00', shippingAmount: '75.00', createdAt: '2026-11-28T10:00:00Z', s1: 'Delivered', s2: null, preRegistered: false, ...extra });
const TODAY = [mk('201'), mk('202'), mk('203', { s1: 'Shipped' })];
const preview = id => ({ success: true, orderId: id, orderName: '#' + id, amount: '300.00', subtotal: '250.00', shippingAmount: '75.00', canMarkAsPaid: true, financialStatus: 'PENDING', courier: 'Kareem', lineItems: [], s1: 'Delivered', s2: null });
const launchOpts = { args: ['--no-sandbox'] }; if (process.env.PW_CHROMIUM) launchOpts.executablePath = process.env.PW_CHROMIUM;
const browser = await chromium.launch(launchOpts);
const SESSION = { v: 1, username: 'Ahmed_Ibraheem', displayName: 'Ahmed Ibraheem', loginAt: '2026-12-01T08:00:00.000Z' };
const ctx = await browser.newContext(); const page = await ctx.newPage(); const calls = [], errs = [];
page.on('pageerror', e => errs.push(e.message));
await page.addInitScript(([s]) => { sessionStorage.setItem('dco_session', JSON.stringify(s)); localStorage.setItem('delivery_cod_ops_worker_secret', 'S'); }, [SESSION]);
let payMode = 'ok';
await page.route('**/*.workers.dev/**', async route => {
  const req = route.request(); let body = null; try { body = req.postData() ? JSON.parse(req.postData()) : null; } catch {}
  const action = new URL(req.url()).searchParams.get('action') || (body && body.action) || '';
  calls.push({ action, body });
  let out = { ok: true, success: true, version: '99.0.0', checks: [], entries: [], orders: [], employees: [], values: [], results: [], total: 0 };
  if (action === 'getCourierValues') out = { success: true, values: ['Kareem', 'Saif'] };
  if (action === 'getCourierOrdersToday') out = { success: true, orders: TODAY };
  if (action === 'preview') out = preview(String(body.orderId));
  if (action === 'pay') { await new Promise(r => setTimeout(r, 700)); out = payMode === 'fail' && body.orderId === '202' ? { success: false, error: 'شوبيفاي رفضت' } : { success: true, status: 'success', logged: true }; }
  await route.fulfill({ status: 200, contentType: 'application/json', headers: { 'Access-Control-Allow-Origin': '*' }, body: JSON.stringify(out) });
});
await page.goto(`${BASE}/COD-Payment-Center.html`); await page.waitForSelector('#entryInput');
await page.waitForSelector('[data-courier="Kareem"]'); await page.click('[data-courier="Kareem"]'); await page.waitForSelector('#importTableBody tr');

console.log('\n══ ⓪ v2.43.0: المسجّل مسبقًا مع S2 ══');
const why = await page.evaluate(() => [['Ready', true, 'Delivered'], ['Shipped', true, 'Delivered'], ['Ready', false, 'Delivered'], ['Ready', true, 'Returned']]
  .map(([s2, preRegistered, s1]) => importCalcStatusError({ s1, s2, preRegistered, amount: '300' })));
is(why[0] === null && why[1] === null, 'مسجّل مسبقًا + S1 Delivered = مؤهل مهما كانت S2', JSON.stringify(why));
is(why[2] === 'S2=Ready' && /S1=Returned/.test(why[3] || ''), 'غير المسجّل بـ S2=Ready و S1=Returned لسه مرفوضين', JSON.stringify(why));

console.log('\n══ ① «+ إضافة» لكل صف ══');
is(await page.$$eval('.import-add-one', b => b.length) === 2, 'زرار «+ إضافة» على الصفوف المؤهلة بس (2 من 3)');
is((await page.textContent('#importTableBody')).includes('S1=Shipped'), 'الصف غير المؤهل بسببه وبلا زرار');
const bg = await page.$eval('#importCloseBtn', e => { const c = getComputedStyle(e); return [c.color, c.backgroundColor, !!e.querySelector('svg')]; });
is(bg[2] && /^rgb\(2[0-9]{2}, 3[0-9], 3[0-9]\)|rgb\(220, 38, 38\)/.test(bg[0]), 'زرار «إغلاق» أحمر وفيه علامة ✕', JSON.stringify(bg));
await page.click('[data-iadd="201"]'); await page.waitForFunction(() => !document.querySelector('[data-iadd="201"]'));
is(await page.evaluate(() => orders.length) === 1, 'الأوردر اتضاف في جدول التحصيل تحت');
is(!(await page.textContent('#importTableBody')).includes('#201'), 'واختفى من جدول الاستيراد');
is(await page.$$eval('.import-add-one', b => b.length) === 1, 'الباقي لسه ظاهر والنافذة مفتوحة');
is(calls.filter(c => c.action === 'preview').length === 1, 'preview اتنادى مرة واحدة');
await page.click('[data-iadd="202"]'); await page.waitForFunction(() => !document.querySelector('[data-iadd="202"]'));
is(await page.evaluate(() => orders.length) === 2, 'التاني اتضاف كمان');

console.log('\n══ ② جاري التحديث + ملخّص التحديث ══');
await page.waitForFunction(() => orders.length === 2 && orders.every(o => o.status === 'ready'));
await page.click('[data-ptog="cash"]'); await page.click('[data-prest="cash"]');
is(await page.evaluate(() => isPayValid()), 'طرق الدفع مظبوطة');
const pb = await page.$eval('#payBtn', e => e.getBoundingClientRect().height); is(pb >= 80, 'زرار تسجيل الدفع اتكبّر (≥80px)', String(pb));
await page.click('#payBtn'); await page.waitForSelector('#confirmOverlay.open'); await page.click('#confirmOkBtn');
await page.waitForSelector('#payProgOverlay.open');
is(/جاري/.test(await page.textContent('#payProgTitle')) && /\/2/.test(await page.textContent('#payProgNum')), 'نافذة «جاري التحديث» ظهرت بعدّاد');
await page.waitForSelector('#paySumOverlay.open');
is(!(await page.$eval('#payProgOverlay', e => e.classList.contains('open'))), 'نافذة التقدّم اتقفلت');
is(await page.$eval('#paySumOverlay', e => e.classList.contains('open')), 'نافذة ملخّص التحديث ظهرت');
is(/تم التحديث بنجاح/.test(await page.textContent('#paySumTitle')), 'العنوان: نجاح');
is((await page.textContent('#paySumBody')).includes('✓ ناجح'), 'بلاطة ناجح');
await page.click('#paySumDetBtn'); is(await page.$$eval('#paySumDet tbody tr', r => r.length) === 2, 'التفاصيل فيها الأوردرين');
await page.click('#paySumOk'); is(!(await page.$eval('#paySumOverlay', e => e.classList.contains('open'))), 'تمام بيقفل');
is(errs.length === 0, 'صفر pageerror', errs.join('|'));

console.log('\n══ ③ فشل جزئي ══');
payMode = 'fail';
await page.evaluate(async () => { orders = []; await addOrder('201'); await addOrder('202'); });
await page.waitForFunction(() => orders.length === 2 && orders.every(o => o.status === 'ready'));
await page.click('[data-ptog="cash"]'); await page.click('[data-prest="cash"]');
await page.click('#payBtn'); await page.waitForSelector('#confirmOverlay.open'); await page.click('#confirmOkBtn');
await page.waitForSelector('#paySumOverlay.open');
is(/الجلسة ناقصة/.test(await page.textContent('#paySumTitle')), 'العنوان: الجلسة ناقصة');
is(/مستلَمة من المندوب ومش مسجّلة/.test(await page.textContent('#paySumBody')), 'تنبيه الفلوس المستلَمة ومش المسجّلة');
is(await page.$eval('#paySumDet', e => !e.classList.contains('collapsed')), 'التفاصيل مفتوحة تلقائيًا عند الفشل');
is(/شوبيفاي رفضت/.test(await page.textContent('#paySumDet')), 'سبب الفشل ظاهر');
is(await page.$eval('#paySumHdr', e => getComputedStyle(e).color) !== await page.$eval('#paySumTitle', e => getComputedStyle(e.parentElement).backgroundColor), 'الهيدر ملوّن');
await page.click('#paySumOk');
console.log(`\n${fail ? '❌' : '✅'} النتيجة: ${pass} عدّى · ${fail} فشل`);
await browser.close(); server.close(); process.exit(fail ? 1 : 0);
