// ══════════════════════════════════════════════════════════════
// docs/correction-check.mjs — تاب «⚠️ تصحيح» (Delivered ← Shipped) في Order-Status-Updater.html (v2.19.0)
// متصفح فعلي + Worker وهمي: التاب · زرار واحد · حكم الأهلية (correction_check) · نافذة اختيار المندوب ·
// payload التحديث (flow:'correction' + couriers) · مفيش مانفيست · تأكيد مسح القايمة · لقطات شاشة (SHOTS=dir).
// التشغيل:  node docs/correction-check.mjs   (PW_CHROMIUM=… لو لزم · محتاج playwright)
// ══════════════════════════════════════════════════════════════
import { chromium } from 'playwright';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.png': 'image/png' };
const server = http.createServer((req, res) => { const f = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]).replace(/^\/+/, '')); if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); } res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); res.end(fs.readFileSync(f)); });
await new Promise(r => server.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${server.address().port}`;
let pass = 0, fail = 0; const is = (c, m, d = '') => { c ? pass++ : fail++; console.log(c ? '  ✅' : '  ❌', m, c ? '' : d); };
const browser = await chromium.launch({ args: ['--no-sandbox'], ...(process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {}) });


const SHOTS = process.env.SHOTS || '';
const D = (id, o = {}) => ({ orderId: String(id), name: '#' + id, s1: 'Delivered', s2: null, courier: 'Ali', zone: 'Cairo+Giza', isCancelled: false, ...o });
const STATES = { 70001: D(70001), 70002: D(70002, { s1: 'Shipped' }), 70003: D(70003), 70004: D(70004, { courier: 'Ali' }), 70005: D(70005, { s2: 'Ready' }) };
const CORR = {
  70001: { eligible: true, why: null, courier: 'Ali', courierAtShip: 'Ali', needsChoice: false, options: [] },
  70003: { eligible: false, why: 'اتحصّل/اتسجّل عليه تحصيل في أداة التحصيل (جلسة abc-123) — التصحيح مرفوض' },
  70004: { eligible: true, why: null, courier: 'Ali', courierAtShip: 'Sobhy', needsChoice: true, options: ['Ali', 'Sobhy'] },
  70005: { eligible: false, why: 'عليه S2="Ready" — فيه دورة استرجاع/استبدال شغّالة وعكس S1 هيكسرها' },
};
const calls = [];
const ctx = await browser.newContext({ viewport: { width: 1400, height: 1000 }, deviceScaleFactor: 2 }); const page = await ctx.newPage(); const errs = [];
page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { if (m.type() === 'error' && !/ERR_TUNNEL|net::ERR|Failed to load resource/.test(m.text())) errs.push('c:' + m.text()); });
await page.addInitScript(() => {
  sessionStorage.setItem('dco_session', JSON.stringify({ v: 1, username: 'Ahmed_Ibraheem', displayName: 'Ahmed Ibraheem', loginAt: '2026-11-29T08:00:00.000Z' }));
  localStorage.setItem('delivery_cod_ops_worker_secret', 'test-secret');
});
await page.route('**/*.workers.dev/**', async route => {
  const req = route.request(); const u = new URL(req.url()); const a = u.searchParams.get('action');
  let post = null; try { post = req.postData() ? JSON.parse(req.postData()) : null; } catch {}
  calls.push({ a, post });
  let body = { ok: true, version: '99.0.0', checks: [], entries: [], employees: [], total: 0 };
  if (a === 'resolve_by_name') { const n = String(post.orderName).replace('#', ''); body = STATES[n] ? { ok: true, orderId: n, orderName: '#' + n } : { ok: false, notFound: true }; }
  if (a === 'order_statuses') body = { ok: true, statuses: Object.fromEntries((post?.orderIds || []).filter(i => STATES[i]).map(i => [i, STATES[i]])) };
  if (a === 'correction_check') body = { ok: true, results: Object.fromEntries((post?.orderIds || []).map(i => [i, CORR[i] || { eligible: false, why: 'x' }])) };
  if (a === 'courier_values') body = { ok: true, values: ['Ali', 'Sobhy'] };
  if (a === 'update_status') body = { ok: true, batchId: 'b1', results: (post.orderIds || []).map(id => ({ orderId: id, status: 'success', warnings: [], logged: true })) };
  await route.fulfill({ status: 200, contentType: 'application/json', headers: { 'Access-Control-Allow-Origin': '*' }, body: JSON.stringify(body) });
});
await page.goto(BASE + '/Order-Status-Updater.html');
await page.waitForSelector('#tabCorr'); await page.waitForTimeout(500);
const settle = ms => page.waitForTimeout(ms || 400);
const ordersNow = () => page.evaluate(() => orders.slice());
const shot = async n => { if (SHOTS) { fs.mkdirSync(SHOTS, { recursive: true }); await page.screenshot({ path: path.join(SHOTS, n + '.png'), fullPage: false }); } };
const confirmOk = async () => { await page.click('#confirmOkBtn'); await settle(); };
const addOrder = async n => { await page.fill('#entryInput', String(n)); await page.keyboard.press('Enter'); await settle(500); };

console.log('\n── التاب والبانر وزرار الحالة ──');
is(await page.$eval('#tabCorr', e => e.textContent.includes('تصحيح')), 'تاب «تصحيح» موجود');
is(await page.$eval('#correctionBanner', e => e.hidden), 'البانر مخفي في التاب العادي');
await page.click('#tabCorr'); await settle();
is(await page.$eval('#tabCorr', e => e.classList.contains('active')) && !(await page.$eval('#tabMain', e => e.classList.contains('active'))), 'تاب التصحيح active');
is(!(await page.$eval('#correctionBanner', e => e.hidden)), 'البانر الأحمر ظاهر');
const btns = await page.$$eval('#statusGrid .status-btn', b => b.map(x => x.textContent.replace(/\s+/g, ' ').trim()));
is(btns.length === 1 && /Delivered → Shipped/.test(btns[0]), 'زرار واحد: تصحيح Delivered → Shipped', btns.join('|'));
is(await page.$eval('#statusGrid .status-btn', e => e.classList.contains('c-red')), 'لون أحمر');
await shot('01-tab-correction');
await page.click('#statusGrid .status-btn'); await settle();
is(!calls.some(c => c.a === 'search_showroom_orders' || c.a === 'search_courier_orders'), 'مفيش بحث مندوب/شو روم');
is(await page.$eval('#wizStep3', e => getComputedStyle(e).display) === 'none', 'خطوة المندوب مخفية');
is(await page.$eval('#altSearchToggle', e => getComputedStyle(e).display) === 'none', 'زرار «أوردرات مندوب» مخفي');

console.log('\n── حكم الأهلية ──');
for (const n of [70001, 70002, 70003, 70004, 70005]) await addOrder(n);
is(calls.filter(c => c.a === 'correction_check').length >= 1, 'اتنده correction_check');
const blockedMap = await page.evaluate(() => Object.fromEntries(orders.map(id => [id, orderIsBlocked(id)])));
is(!blockedMap['70001'] && blockedMap['70002'] && blockedMap['70003'] && !blockedMap['70004'] && blockedMap['70005'], 'المؤهل ماتحظرش والباقي محظور', JSON.stringify(blockedMap));
is(await page.$eval('#updateBtn', e => e.disabled), 'زرار التحديث مقفول بوجود محظور');
await page.evaluate(() => { ordersCollapsed = false; renderOrdersCollapseUI(); }); await settle(200);
const txt = await page.$eval('#ordersWrap', e => e.textContent);
is(/تحصيل/.test(await page.evaluate(() => correctionWhy(orderInfo['70003']))) && /مش مؤهل للتصحيح/.test(txt), 'عمود المراجعة بيقول «مش مؤهل للتصحيح»');
is(/مندوبين مختلفين/.test(txt), 'تنبيه «مندوبين مختلفين» للأوردر 70004');
await shot('02-eligibility');
for (const n of [70002, 70003, 70005]) await page.evaluate(id => removeOrder(String(id)), n);
await settle(200);
is(JSON.stringify(await ordersNow()) === JSON.stringify(['70001', '70004']), 'بعد حذف المحظورين فاضل المؤهلين', JSON.stringify(await ordersNow()));
is(!(await page.$eval('#updateBtn', e => e.disabled)), 'زرار التحديث اتفتح');
is(/تحديث/.test(await page.$eval('#updateBtn', e => e.textContent)), 'نص الزرار');

console.log('\n── نافذة اختيار المندوب ──');
await page.click('#updateBtn'); await settle(500);
is(await page.$eval('#corrCourierOvl', e => e.classList.contains('open')), 'نافذة اختيار المندوب اتفتحت');
const opts = await page.$$eval('#corrCourierModal .corr-opt', o => o.map(x => x.textContent.replace(/\s+/g, ' ').trim()));
is(opts.length === 2 && /Sobhy/.test(opts.join()) && /Ali/.test(opts.join()), 'فيها المندوبين الاتنين', opts.join(' | '));
is(await page.$eval('#corrCcOk', e => e.disabled), 'زرار التأكيد مقفول لحد الاختيار');
is(await page.$$eval('#corrCourierModal input:checked', i => i.length) === 0, 'مفيش اختيار افتراضي');
await shot('03-courier-modal');
await page.check('#corrCourierModal input[value="Sobhy"]'); await settle(200);
is(!(await page.$eval('#corrCcOk', e => e.disabled)), 'بعد الاختيار الزرار اتفتح');
await page.click('#corrCcOk'); await settle(500);
is(!(await page.$eval('#corrCourierOvl', e => e.classList.contains('open'))), 'النافذة اتقفلت');
const cfm = await page.$eval('#confirmMsg', e => e.textContent);
is(/تصحيح استثنائي/.test(cfm) && /مندوب متغيّر/.test(cfm), 'نافذة التأكيد فيها تحذير التصحيح', cfm.replace(/\s+/g, ' ').slice(0, 120));
await shot('04-confirm');
await page.click('#confirmOkBtn'); await settle(900);
const up = calls.find(c => c.a === 'update_status');
is(up && up.post.flow === 'correction' && up.post.targetLabel === 'Shipped', 'payload: flow=correction · targetLabel=Shipped', JSON.stringify(up?.post));
is(up && JSON.stringify(up.post.couriers) === JSON.stringify({ 70004: 'Sobhy' }), 'payload: couriers = اختيار الموظف بس', JSON.stringify(up?.post?.couriers));
is(up && !up.post.courier, 'مفيش courier عام في الـ payload');
is(await page.$eval('#summaryOverlay', e => e.classList.contains('open')), 'نافذة الملخص ظهرت');
is(await page.$eval('#sumBtnPrint', e => getComputedStyle(e).display) === 'none', 'مفيش زرار طباعة مانفيست');
is((await page.$eval('#sumModalMeta', e => e.textContent)).includes('تصحيح'), 'الملخص بيقول «تصحيح»');
await shot('05-summary');
await page.keyboard.press('Escape'); await settle(300);

console.log('\n── تبديل التاب ──');
is(await page.$eval('#tabCorr', e => e.classList.contains('active')), 'لسه في تاب التصحيح بعد الملخص');
await page.click('#statusGrid .status-btn'); await settle(300);
await addOrder(70001);
await page.click('#tabMain'); await settle(300);
is(await page.$eval('#confirmMsg', e => e.textContent).then(t => /هتتمسح/.test(t)), 'تبديل التاب والقايمة مليانة بيطلب تأكيد');
await confirmOk();
is(await page.$eval('#tabMain', e => e.classList.contains('active')) && (await page.$eval('#correctionBanner', e => e.hidden)), 'رجعنا للتاب العادي والبانر اختفى');
is((await page.$$eval('#statusGrid .status-btn', b => b.length)) === 5, 'التاب العادي: ٥ حالات زي ما هي');

is(errs.length === 0, 'صفر أخطاء كونسول', errs.join(' | '));
await browser.close(); server.close();
console.log(fail ? `\n❌ ${fail} فشل · ${pass} عدّى` : `\n✅ ${pass} بند عدّى`);
process.exit(fail ? 1 : 0);
