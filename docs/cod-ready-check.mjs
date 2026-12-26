// docs/cod-ready-check.mjs — فحص تاب «جاهز للتحصيل» v2.20.0 (متصفح فعلي + Worker وهمي)
//   npm i playwright --no-save && node docs/cod-ready-check.mjs      (PW_CHROMIUM لو كروميوم مثبّت مسبقًا)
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
const txt = (page, sel) => page.evaluate(s => (document.querySelector(s)?.innerText || '').replace(/\s+/g, ' ').trim(), sel);

const o = (id, courier, amount, extra = {}) => ({ id, orderId: id, orderName: '#' + id, customerName: 'عميل ' + id, courier, amount, subtotal: '250.00', shippingAmount: '75.00', createdAt: '2026-10-0' + (1 + (+id % 8)) + 'T10:00:00Z', lineItems: [], preRegistered: false, s1: 'Delivered', s2: null, ...extra });
const READY = [o('101', 'Kareem', '300.00'), o('102', 'Kareem', '450.00', { preRegistered: true }), o('103', 'Saif', '1000.00'), o('104', 'Saif', '200.00', { s2: 'Returned' }), o('105', 'Aly Yousry', '75.00')];
const byCourier = { Kareem: { count: 2, total: 750 }, Saif: { count: 2, total: 1200 }, 'Aly Yousry': { count: 1, total: 75 } };
const COURIER_OF = Object.fromEntries(READY.map(x => [x.id, x.courier]));
const preview = id => ({ success: true, orderId: id, orderName: '#' + id, amount: '300.00', subtotal: '250.00', shippingAmount: '50.00', canMarkAsPaid: true, financialStatus: 'PENDING', courier: COURIER_OF[id], lineItems: [], returnedItems: [], s1: 'Delivered', s2: null });
const launchOpts = { args: ['--no-sandbox'] }; if (process.env.PW_CHROMIUM) launchOpts.executablePath = process.env.PW_CHROMIUM;
const browser = await chromium.launch(launchOpts);
const SESSION = { v: 1, username: 'Ahmed_Ibraheem', displayName: 'Ahmed Ibraheem', loginAt: '2026-12-01T08:00:00.000Z' };

async function open(mode = 'ok') {
  const ctx = await browser.newContext(); const page = await ctx.newPage(); const calls = [], errs = [];
  page.on('pageerror', e => errs.push(e.message));
  await page.addInitScript(([s]) => { sessionStorage.setItem('dco_session', JSON.stringify(s)); localStorage.setItem('delivery_cod_ops_worker_secret', 'S'); }, [SESSION]);
  await page.route('**/*.workers.dev/**', async route => {
    const req = route.request(); let body = null; try { body = req.postData() ? JSON.parse(req.postData()) : null; } catch {}
    const action = new URL(req.url()).searchParams.get('action') || (body && body.action) || '';
    calls.push({ action, body });
    let out = { ok: true, success: true, version: '99.0.0', checks: [], entries: [], orders: [], employees: [], couriers: [], values: [], results: [], total: 0 };
    if (action === 'getCourierValues') out = { success: true, values: ['Kareem', 'Saif', 'Aly Yousry'] };
    if (action === 'getReadyForCollection') out = mode === 'err' ? { success: false, error: 'Unknown action' } : { success: true, orders: READY, count: READY.length, byCourier, readyAt: new Date().toISOString() };
    if (action === 'preview') out = preview(String(body.orderId));
    await route.fulfill({ status: 200, contentType: 'application/json', headers: { 'Access-Control-Allow-Origin': '*' }, body: JSON.stringify(out) });
  });
  await page.goto(`${BASE}/COD-Payment-Center.html`); await page.waitForSelector('#entryInput');
  return { page, calls, errs };
}
const names = c => c.map(x => x.action);

console.log('\n══ ① الفتح = استعلام تلقائي ══');
let { page, calls, errs } = await open();
is(!names(calls).includes('getReadyForCollection'), 'مفيش استعلام قبل فتح التاب');
await page.click('#tabReady'); await page.waitForSelector('#rdyBody .rdy-cb');
is(names(calls).filter(a => a === 'getReadyForCollection').length === 1, 'اتنادى getReadyForCollection مرة واحدة تلقائيًا');
is(await page.evaluate(() => document.getElementById('panelReady').classList.contains('active') && !document.getElementById('panelScan').classList.contains('active')), 'التاب ظاهر والتاني مخفي');
is(await page.$$eval('#rdyBody tr[data-rid]', r => r.length) === 5, 'الجدول فيه 5 أوردرات');
const kp = await txt(page, '#rdyKpis'); is(/5/.test(kp) && /2,025/.test(kp) && /3/.test(kp) && /1/.test(kp), 'KPIs: 5 أوردر · 2,025 · 3 مناديب · 1 مسجّل مسبقًا', kp);
is(await page.$$eval('#rdyCouriers .rdy-cc', r => r.length) === 4, 'كروت المناديب: كل + 3');
is(await txt(page, '#tabBadgeReady') === '5', 'بادج التاب = 5');
is(/📋 مسجل مسبقاً/.test(await txt(page, '#rdyBody')), 'شارة «مسجل مسبقاً»');
await page.click('#tabLog'); await page.click('#tabReady');
is(names(calls).filter(a => a === 'getReadyForCollection').length === 1, 'رجوع للتاب خلال دقيقة = بلا نداء جديد');
await page.click('#rdyFreshBtn'); await page.waitForFunction(() => !document.getElementById('rdyFresh').classList.contains('is-loading')); await page.waitForTimeout(100);
is(names(calls).filter(a => a === 'getReadyForCollection').length === 2, 'زرار «تحديث» بينادي تاني');

is(await page.$$eval('#rdyCouriers .ref', r => r.length) === 0, 'مفيش سطر استرداد من غير مبالغ سالبة');
READY.push(o('106', 'Magdy', '-2600.00', { s2: 'Returned' })); byCourier.Magdy = { count: 1, total: -2600 };
await page.click('#rdyFreshBtn'); await page.waitForSelector('#rdyCouriers [data-rc="Magdy"]');
is(/استرداد\s*-2,600/.test(await txt(page, '#rdyCouriers [data-rc="Magdy"]')) && /استرداد\s*-2,600/.test(await txt(page, '#rdyCouriers [data-rc=""]')), 'كارت المندوب و«كل المناديب» فيهم سطر «استرداد -2,600»');
is(!(await page.$('#rdyCouriers [data-rc="Saif"] .ref')) && /2,025/.test(await txt(page, '#rdyKpis')), 'مندوب بلا استرداد بلا سطر · الإجمالي ما اتخصمش');
READY.pop(); delete byCourier.Magdy;
await page.click('#rdyFreshBtn'); await page.waitForFunction(() => !document.querySelector('#rdyCouriers [data-rc="Magdy"]'));
console.log('\n══ ② الفلاتر والبحث ══');
await page.click('#rdyCouriers [data-rc="Saif"]');
is(await page.$$eval('#rdyBody tr[data-rid]', r => r.length) === 2 && /النتائج: 2 من 5/.test(await txt(page, '#rdyCount')), 'فلتر مندوب Saif ← 2 من 5');
await page.fill('#rdySearch', '#103'); is(await page.$$eval('#rdyBody tr[data-rid]', r => r.length) === 1, 'بحث برقم الأوردر');
await page.click('#rdyClear'); is(await page.$$eval('#rdyBody tr[data-rid]', r => r.length) === 5 && await page.inputValue('#rdySearch') === '', 'مسح الفلاتر');
await page.click('th[data-rsort="amount"]');
is(JSON.stringify(await page.$$eval('#rdyBody tr[data-rid]', r => r.map(x => x.dataset.rid))) === JSON.stringify(['105', '104', '101', '102', '103']), 'ترتيب بالمبلغ تصاعدي');

console.log('\n══ ③ الاختيار = مندوب واحد ══');
await page.click('th[data-rsort="courier"]');
is(await page.isDisabled('#rdyHeadCb'), 'تحديد الكل مقفول لما فيه أكتر من مندوب معروض');
await page.check('.rdy-cb[data-rid="101"]');
is(await page.isDisabled('.rdy-cb[data-rid="103"]') && !(await page.isDisabled('.rdy-cb[data-rid="102"]')), 'مندوب تاني بيتقفل ونفس المندوب لأ');
is(await txt(page, '#rdySelCourier') === 'Kareem' && /300/.test(await txt(page, '#rdySelTotal')), 'شريط الإجراء: المندوب والإجمالي');
await page.click('#rdyCouriers [data-rc="Kareem"]');
is(!(await page.isDisabled('#rdyHeadCb')), 'تحديد الكل اتفتح بعد اختيار مندوب'); await page.check('#rdyHeadCb');
is(await txt(page, '#rdySelN') === '2' && /750/.test(await txt(page, '#rdySelTotal')), 'تحديد كل أوردرات Kareem = 2 · 750');

console.log('\n══ ④ التحويل لـ«تحصيل المناديب» ══');
calls.length = 0;
await page.click('#rdyGo'); await page.waitForFunction(() => document.querySelectorAll('#tableBody tr').length >= 2 && !importAdding, null, { timeout: 8000 });
is(await page.evaluate(() => document.getElementById('panelScan').classList.contains('active')), 'اتنقل لتاب تحصيل المناديب');
is(names(calls).filter(a => a === 'preview').length === 2, 'preview لكل أوردر', JSON.stringify(names(calls)));
is(await page.evaluate(() => lockedCourier === 'Kareem' || getReadyCourier() === 'Kareem'), 'جلسة المندوب اتقفلت على Kareem');
await page.click('#tabReady'); await page.waitForSelector('#rdyBody .rdy-cb');
is(await page.$$eval('tr[data-rid="101"] .rdy-cb', r => r[0].disabled) && /في جدول التحصيل/.test(await txt(page, 'tr[data-rid="101"]')), 'الأوردر اللي اتحوّل بيظهر «في جدول التحصيل» ومقفول');
await page.click('#rdyClear');
is(await page.isDisabled('.rdy-cb[data-rid="103"]'), 'مندوب تاني مقفول بسبب جلسة Kareem');
is(names(calls).filter(a => a === 'getReadyForCollection').length === 1, 'الرجوع بعد جلسة = إعادة استعلام (القايمة تتجدّد)');
is(errs.length === 0, 'صفر أخطاء JS', errs.join('|'));
await page.context().close();

console.log('\n══ ⑤ فشل الـ Worker ══');
({ page, calls, errs } = await open('err'));
await page.click('#tabReady'); await page.waitForSelector('#rdyBody .rdy-state.err');
is(/Unknown action/.test(await txt(page, '#rdyBody')) && !!(await page.$('[data-ract="reload"]')), 'رسالة الخطأ + إعادة المحاولة (مش جدول فاضي)');
is(await txt(page, '#tabBadgeReady') === '' || !(await page.isVisible('#tabBadgeReady')), 'مفيش بادج على الفشل');
await page.setViewportSize({ width: 390, height: 800 });
is(await page.evaluate(() => document.documentElement.scrollWidth <= 392), 'موبايل 390: بلا سكرول أفقي للصفحة');

console.log(`\n${fail ? '❌' : '✅'} ${pass} عدّى · ${fail} فشل`);
await browser.close(); server.close(); process.exit(fail ? 1 : 0);
