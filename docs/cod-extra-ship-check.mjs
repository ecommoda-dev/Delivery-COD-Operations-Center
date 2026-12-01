// docs/cod-extra-ship-check.mjs — الشحن الإضافي في «تحصيل المناديب» (v2.23.0 · متصفح فعلي + Worker وهمي)
//   A وضع «🚚 شحن إضافي» في مربع الإدخال (ثيم برتقالي · الشِبس القديمة زي ما هي · كارت منفصل اتشال)
//   B صفوف في آخر جدول الأوردرات + المبلغ جوّه الصف إجباري > 0
//   C حارس التكرار في الاتجاهين   D مقارنة المندوب (تحصيل · استرداد · استيراد جاري)
//   E جلسة شحن إضافي لوحدها (action extraShipping لكل أوردر · صف علامة)   F فشل جزئي وإعادة بنفس batchId
//   G الجلسة المختلطة ما اتغيّرتش (extraShipping جوّه sessionMeta على pay)
//   npm i playwright --no-save && node docs/cod-extra-ship-check.mjs      (PW_CHROMIUM لو كروميوم مثبّت مسبقًا)
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const FILE = process.env.PAGE || 'COD-Payment-Center.html';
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
const sleep = ms => new Promise(r => setTimeout(r, ms));
const launchOpts = { args: ['--no-sandbox'] }; if (process.env.PW_CHROMIUM) launchOpts.executablePath = process.env.PW_CHROMIUM;
const browser = await chromium.launch(launchOpts);
const SESSION = { v: 1, username: 'Ahmed_Ibraheem', displayName: 'Ahmed Ibraheem', loginAt: '2026-12-01T08:00:00.000Z' };

// أوردرات وهمية: name → { id, courier, kind }
const ORD = {
  '66201': { id: '101', courier: 'Karim', kind: 'ready', amount: '1325.00', ship: '75.00' },
  '66188': { id: '102', courier: 'Karim', kind: 'ready', amount: '2800.00', ship: '75.00' },
  '66177': { id: '103', courier: 'Karim', kind: 'returned' },
  '66180': { id: '104', courier: 'Karim', kind: 'returned' },
  '66185': { id: '105', courier: 'Karim', kind: 'returned' },
  '66120': { id: '106', courier: 'Saif',  kind: 'returned' },
  '66230': { id: '107', courier: null,    kind: 'returned' },
};
const byId = Object.fromEntries(Object.entries(ORD).map(([n, o]) => [o.id, { ...o, name: '#' + n }]));
let failIds = new Set(), blockIds = new Set();

async function open() {
  const ctx = await browser.newContext(); const page = await ctx.newPage(); const calls = [], errs = [];
  page.on('pageerror', e => errs.push(e.message));
  await page.addInitScript(([s]) => { sessionStorage.setItem('dco_session', JSON.stringify(s)); localStorage.setItem('delivery_cod_ops_worker_secret', 'S'); }, [SESSION]);
  await page.route('**/*.workers.dev/**', async route => {
    const req = route.request(); let body = null; try { body = req.postData() ? JSON.parse(req.postData()) : null; } catch {}
    const action = new URL(req.url()).searchParams.get('action') || (body && body.action) || '';
    calls.push({ action, body });
    let out = { ok: true, success: true, version: '99.0.0', checks: [], entries: [], orders: [], employees: [], couriers: [], values: [], results: [], total: 0 };
    if (action === 'getCourierValues') out = { success: true, values: ['Karim', 'Saif', 'Showroom', 'Bosta'] };
    if (action === 'resolveByName') { const o = ORD[String(body.orderName).replace('#', '')]; out = o ? { success: true, orderId: o.id } : { success: false, notFound: true }; }
    if (action === 'preview') {
      const o = byId[body.orderId];
      out = !o ? { success: false, notFound: true } : o.kind === 'ready'
        ? { success: true, orderId: o.id, orderName: o.name, amount: o.amount, subtotal: o.amount, shippingAmount: o.ship, canMarkAsPaid: true, financialStatus: 'PENDING', courier: o.courier, lineItems: [], returnedItems: [], s1: 'Delivered', s2: null }
        : { success: true, orderId: o.id, orderName: o.name, amount: '0.00', subtotal: '0.00', shippingAmount: '75.00', canMarkAsPaid: false, financialStatus: 'PAID', courier: o.courier, lineItems: [], returnedItems: [], s1: 'Returned', s2: null };
    }
    if (action === 'pay') out = { success: true, status: 'success', actions: ['تحصيل'], logged: true, orderId: body.orderId };
    if (action === 'extraShipping') out = blockIds.has(String(body.orderId)) ? { success: false, status: 'error', blocked: true, error: 'منع تجريبي' }
      : failIds.has(String(body.orderId)) ? { success: false, status: 'error', error: 'فشل تجريبي' }
      : { success: true, status: 'success', actions: ['صف علامة'], logged: true, orderId: body.orderId, extraShipping: true };
    await route.fulfill({ status: 200, contentType: 'application/json', headers: { 'Access-Control-Allow-Origin': '*' }, body: JSON.stringify(out) });
  });
  await page.goto(`${BASE}/${FILE}`); await page.waitForSelector('#entryInput');
  return { page, calls, errs };
}
// إضافة بالكتابة + Enter في الوضع المطلوب
async function add(page, mode, name) {
  await page.click(`#entryModes .entry-mode[data-purpose="${mode}"]`);
  await page.fill('#entryInput', name); await page.press('#entryInput', 'Enter');
  await page.waitForFunction(() => !entryBusy && !isProcessing); await sleep(120);
}
const st = page => page.evaluate(() => ({ dis: document.getElementById('payBtn').disabled, hint: document.getElementById('payHint').textContent, label: document.getElementById('payBarLabel').textContent, net: getCourierCollectNet(), valid: isPayValid() }));
const setCash = async (page, v) => { if (!(await page.locator('[data-pin="cash"]').count())) await page.click('[data-ptog="cash"]'); await page.fill('[data-pin="cash"]', String(v)); };
const setAmt = async (page, i, v) => { await page.fill(`input[data-xamt="${i}"]`, String(v)); };
const flag = (page, i) => page.locator(`td[data-xflag="${i}"]`).innerText();
const exCalls = calls => calls.filter(c => c.action === 'extraShipping');

console.log('\n══ A: وضع «شحن إضافي» في مربع الإدخال ══');
{ const { page, errs } = await open();
  is(await page.locator('#extraShippingSection, #extraAddPanel, #extraEntriesList').count() === 0, 'A1: كارت «مصاريف شحن إضافية» المنفصل اتشال');
  is(await page.locator('#entryModes .entry-mode').count() === 2 && await page.locator('#entryBar[data-purpose="collect"]').count() === 1, 'A2: زرارين «تحصيل / شحن إضافي» والافتراضي تحصيل');
  is(await page.locator('#entryChips .entry-chip').count() === 2 && /سكانر/.test(await page.locator('#entryHint').innerText()), 'A3: شِبس «فاتورة شوبيفاي / رقم الأوردر» وشارة «سكانر» زي ما هما (من غير سطر «النوع بيتعرف من الطول»)');
  const addBefore = (await page.locator('#entryAddBtn').innerText()).trim();
  await page.click('#entryModes .entry-mode[data-purpose="extra"]');
  const col = () => page.evaluate(() => ({ bar: getComputedStyle(document.getElementById('entryBar')).borderTopColor, btn: getComputedStyle(document.getElementById('entryAddBtn')).backgroundColor, p: document.getElementById('entryBar').dataset.purpose, txt: document.getElementById('entryAddBtn').textContent.trim() }));
  await sleep(350);   // transition الحد العلوي (.15s)
  const c = await col();
  is(c.p === 'extra' && c.txt === 'إضافة كشحن إضافي' && addBefore === 'إضافة', 'A4: وضع الشحن الإضافي ← زرار «إضافة كشحن إضافي»', JSON.stringify(c));
  is(/234, 88, 12|rgb\(234, 88, 12\)/.test(c.bar) && /234, 88, 12/.test(c.btn), 'A5: المربع كله برتقالي (الحد العلوي وزرار الإضافة)', JSON.stringify(c));
  is(await page.locator('.entry-bar .entry-modes').count() === 1 && await page.evaluate(() => !document.body.innerText.includes('وضع الشحن الإضافي شغّال')), 'A6: مفيش سطر «وضع الشحن الإضافي شغّال…»');
  await add(page, 'extra', '66177');
  is((await col()).p === 'extra', 'A7: الوضع ثابت بعد الإضافة (مفيش رجوع تلقائي)');
  await page.click('#entryModes .entry-mode[data-purpose="collect"]');
  const c2 = await col();
  is(c2.p === 'collect' && c2.txt === 'إضافة', 'A8: الرجوع لتحصيل ← الثيم والزرار يرجعوا');
  is(errs.length === 0, 'A9: صفر خطأ كونسول', errs.join(' | ')); }

console.log('\n══ B: صفوف في آخر الجدول + المبلغ إجباري > 0 ══');
{ const { page, calls } = await open();
  await add(page, 'extra', '66177'); await add(page, 'collect', '66201');
  const r = await page.evaluate(() => ({ o: orders.length, x: extraEntries.length, kinds: [...document.querySelectorAll('#tableBody tr[data-type]')].map(t => t.dataset.type), grp: document.querySelectorAll('#tableBody tr.extra-group').length }));
  is(r.o === 1 && r.x === 1, 'B1: الإضافي في extraEntries والتحصيل في orders (مش بيتخلطوا في الداتا)', JSON.stringify(r));
  is(JSON.stringify(r.kinds) === '["order","extra"]' && r.grp === 1, 'B2: الجدول: صف التحصيل ثم صف الشحن الإضافي في الآخر (+ عنوان المجموعة)', JSON.stringify(r));
  is(await page.locator('tr.extra-row input[data-xamt="0"]').count() === 1 && await page.locator('tr.extra-row').evaluate(t => getComputedStyle(t).backgroundColor !== 'rgba(0, 0, 0, 0)' && t.querySelector('.extra-amount-input') !== null), 'B3: صف برتقالي والمبلغ جوّه الصف');
  is(/المبلغ مطلوب/.test(await flag(page, 0)) && await page.locator('input[data-xamt="0"].bad').count() === 1, 'B4: المبلغ فاضي ← الحقل أحمر والخانة بتقول «المبلغ مطلوب (> 0)»');
  let s = await st(page);
  is(s.dis && /أكبر من 0/.test(s.hint), 'B5: التسجيل مقفول والسبب مكتوب (أكبر من 0)', JSON.stringify(s));
  await setAmt(page, 0, '0'); s = await st(page);
  is(s.dis && /أكبر من 0/.test(s.hint), 'B6: المبلغ 0 ← لسه مقفول', JSON.stringify(s));
  await page.fill('input[data-xamt="0"]', '-75');
  is(await page.inputValue('input[data-xamt="0"]') === '75' && await page.evaluate(() => extraEntries[0].amount) === '75', 'B7: -75 بيتحوّل لـ 75 (الاتجاه بيتحدد من الصافي)');
  is(await page.locator('.toast-warning, .toast').filter({ hasText: 'بالموجب' }).count() >= 1, 'B8: توست «اكتب المبلغ بالموجب»');
  is(!/المبلغ مطلوب/.test(await flag(page, 0)) && await page.locator('input[data-xamt="0"].bad').count() === 0, 'B9: المبلغ 75 ← العلامة الحمرا تتشال');
  await page.fill('input[data-xamt="0"]', '١٢٫٥'); // عربي: الرقم العربي بيتحوّل والفاصلة العربية بتتشال
  is(await page.evaluate(() => extraEntries[0].amount) === '125' || await page.evaluate(() => extraEntries[0].amount) === '12', 'B10: أرقام عربي بتتحوّل لإنجليزي', await page.evaluate(() => extraEntries[0].amount));
  await page.fill('input[data-xamt="0"]', '75');
  const net = await page.evaluate(() => getCourierCollectNet());
  is(net === 1250 - 75, 'B11: الصافي = تحصيل 1250 − شحن إضافي 75', String(net));
  is(await page.evaluate(() => document.getElementById('statCount').innerText.trim()) === '1', 'B12: عدّاد الأوردرات = أوردر التحصيل بس (الشحن الإضافي ما بيتعدّش فيه)');
  is(calls.filter(c => c.action === 'pay').length === 0, 'B13: لسه مفيش تسجيل'); }

console.log('\n══ C: حارس التكرار في الاتجاهين ══');
{ const { page, calls } = await open();
  await add(page, 'collect', '66201');
  await add(page, 'extra', '66201');
  const r1 = await page.evaluate(() => ({ x: extraEntries.length, o: orders.length, fails: entryFails.map(f => f.reason) }));
  is(r1.x === 0 && r1.o === 1 && r1.fails.some(t => /في جدول التحصيل/.test(t)), 'C1: أوردر تحصيل ← مينفعش يتضاف شحن إضافي (صندوق أحمر بسبب)', JSON.stringify(r1));
  await page.evaluate(() => { entryFails = []; entryRenderFails(); });
  await add(page, 'extra', '66177');
  await add(page, 'collect', '66177');
  const r2 = await page.evaluate(() => ({ x: extraEntries.length, o: orders.length, fails: entryFails.map(f => f.reason) }));
  is(r2.x === 1 && r2.o === 1 && r2.fails.some(t => /مضاف كشحن إضافي/.test(t)), 'C2: أوردر شحن إضافي ← مينفعش يتضاف تحصيل', JSON.stringify(r2));
  const pv = calls.filter(c => c.action === 'preview').length;
  await add(page, 'extra', '66177');
  is(await page.evaluate(() => extraEntries.length) === 1 && calls.filter(c => c.action === 'preview').length === pv, 'C3: نفس الأوردر شحن إضافي تاني ← مكرر (توست + وميض) بلا نداء', String(pv));
  await page.evaluate(() => { entryFails = []; entryRenderFails(); });
  await page.evaluate(() => addOrder('103'));
  is(await page.evaluate(() => orders.some(o => String(o.id) === '103')) === false, 'C4: addOrder المباشر (الاستيراد) كمان مابيضيفش أوردر موجود في الشحن الإضافي'); }

console.log('\n══ D: مقارنة المندوب (تنبيه + قفل التسجيل) ══');
{ const { page } = await open();
  await add(page, 'collect', '66201'); await add(page, 'extra', '66120'); await setAmt(page, 0, 75);
  is(/مندوب مختلف عن Karim/.test(await flag(page, 0)), 'D1: تحصيل Karim + شحن إضافي Saif ← شارة «مندوب مختلف عن Karim»', await flag(page, 0));
  await setCash(page, 1175); let s = await st(page);
  is(s.dis && /أكثر من مندوب/.test(s.hint), 'D2: التسجيل مقفول «أكثر من مندوب»', JSON.stringify(s));
  await page.click('tr.extra-row .row-del-btn');
  s = await st(page);
  is(await page.evaluate(() => extraEntries.length) === 0, 'D3: حذف الصف');
  // استرداد لـ Karim + شحن إضافي لـ Saif (كانت مقارنة أوردرات التحصيل بس)
  await page.evaluate(() => { orders = [{ id: '9', orderName: '#9', status: 'refund', amount: -200, refundAmount: 200, returnShipping: '0.00', hasReturn: true, courier: 'Karim', lineItems: [], returnedItems: [], saleTransactions: [{ id: 't', amount: 200 }], freeShipping: false, courierMissing: false }]; extraEntries = []; renderTable(); updatePayBtn(); });
  await add(page, 'extra', '66120'); await setAmt(page, 0, 75);
  is(/مندوب مختلف عن Karim/.test(await flag(page, 0)), 'D4: استرداد Karim + شحن إضافي Saif ← نفس الشارة (المقارنة بتشمل الاسترداد)', await flag(page, 0));
  // استيراد جاري: lockedCourier من غير أوردرات
  await page.evaluate(() => { orders = []; extraEntries = []; lockedCourier = 'Karim'; importAdding = true; renderTable(); });
  await add(page, 'extra', '66120'); await setAmt(page, 0, 75);
  is(/مندوب مختلف عن Karim/.test(await flag(page, 0)), 'D5: استيراد جاري لـ Karim ← الشحن الإضافي لـ Saif متنبّه عليه فورًا', await flag(page, 0));
  // أول شحن إضافي بيحدد المتوقع
  await page.evaluate(() => { orders = []; extraEntries = []; lockedCourier = null; renderTable(); });
  await add(page, 'extra', '66177'); await add(page, 'extra', '66120');
  await setAmt(page, 0, 75); await setAmt(page, 1, 75);
  is(!/مختلف/.test(await flag(page, 0)) && /مندوب مختلف عن Karim/.test(await flag(page, 1)), 'D6: من غير تحصيل: أول شحن إضافي (Karim) بيحدد، والتاني (Saif) متنبّه عليه', (await flag(page, 0)) + ' | ' + (await flag(page, 1)));
  await page.evaluate(() => { orders = []; extraEntries = []; renderTable(); });
  await add(page, 'extra', '66230'); await setAmt(page, 0, 75);
  is(/لا يوجد مندوب/.test(await flag(page, 0)), 'D7: أوردر بلا مندوب ← «لا يوجد مندوب»'); }

console.log('\n══ E: جلسة شحن إضافي لوحدها ══');
{ const { page, calls } = await open();
  await add(page, 'extra', '66177'); await add(page, 'extra', '66180'); await add(page, 'extra', '66185');
  await setAmt(page, 0, 75); await setAmt(page, 1, 75); await setAmt(page, 2, 50);
  let s = await st(page);
  is(s.net === -200 && /الشحن الإضافي/.test(s.label), 'E1: الصافي −200 والزرار «🚚 تسجيل الشحن الإضافي»', JSON.stringify(s));
  is(s.dis && /أدخل مبالغ/.test(s.hint), 'E2: طرق الدفع مطلوبة (الخزنة بتدفع للمندوب) ← مقفول', JSON.stringify(s));
  is(await page.locator('#payMethodsCard.show').count() === 1, 'E3: كارت طرق الدفع ظاهر في جلسة الشحن الإضافي لوحده');
  await setCash(page, 150); s = await st(page);
  is(s.dis && /المتبقي 50/.test(s.hint), 'E4: 150 بدل 200 ← مقفول «المتبقي 50»', JSON.stringify(s));
  await setCash(page, 200); s = await st(page);
  is(!s.dis && s.valid, 'E5: 200 بالظبط ← مفتوح', JSON.stringify(s));
  await page.click('#payBtn'); await page.waitForSelector('#confirmOverlay.open');
  is(/جلسة شحن إضافي بلا تحصيل/.test(await page.locator('#confirmBody').innerText()) && /تأكيد تسجيل الشحن الإضافي/.test(await page.locator('#confirmOkBtn').innerText()), 'E6: نافذة التأكيد بتقول «جلسة شحن إضافي بلا تحصيل» وزرارها بالاسم الصح');
  calls.length = 0; await page.click('#confirmOkBtn');
  await page.waitForSelector('#paySumOverlay.open'); await sleep(200);
  const ex = exCalls(calls);
  is(ex.length === 3 && !calls.some(c => c.action === 'pay' || c.action === 'refund'), 'E7: 3 نداءات extraShipping (واحد لكل أوردر) · صفر pay/refund', JSON.stringify(calls.map(c => c.action)));
  const b0 = ex[0].body;
  is(new Set(ex.map(c => c.body.batchId)).size === 1 && ex.map(c => c.body.extraAmount).join() === '75.00,75.00,50.00', 'E8: نفس batchId والمبالغ 75/75/50', JSON.stringify(ex.map(c => [c.body.batchId, c.body.extraAmount])));
  is(JSON.stringify(b0.sessionMeta.batchExpected) === JSON.stringify({ orders: 3, payOrders: 3, refundOrders: 0, collect: '0.00', extraShippingTotal: '200.00', net: '-200.00', methods: { cash: '200.00', instapay: '0.00', wallet: '0.00' } }), 'E9: batchExpected لجلسة «إضافي فقط» (orders=3 · collect=0 · net=−200) — بالظبط اللي الخزنة بتحسبه', JSON.stringify(b0.sessionMeta.batchExpected));
  is(b0.sessionMeta.extraShipping.length === 3 && b0.sessionMeta.extraShippingTotal === '200.00' && b0.sessionMeta.courier === 'Karim', 'E10: extraShipping[] والإجمالي والمندوب في sessionMeta');
  const cashSum = ex.reduce((t, c) => t + parseFloat(c.body.orderMeta.paymentSplit.cash), 0);
  is(Math.abs(cashSum - 200) < 0.001 && b0.orderMeta.courierCollect === 0, 'E11: حصص طرق الدفع على الصفوف مجموعها 200 · courierCollect=0', String(cashSum));
  is(await page.evaluate(() => extraEntries.length) === 0 && await page.locator('#paySumTitle').innerText().then(t => /تم التحديث بنجاح/.test(t)), 'E12: بعد النجاح الشحن الإضافي اتفضّى والملخّص «تم التحديث بنجاح»', await page.locator('#paySumTitle').innerText());
  is(await page.locator('#paySumBody td', { hasText: 'شحن إضافي' }).count() >= 3, 'E13: الملخّص فيه 3 صفوف «شحن إضافي»'); }

console.log('\n══ F: فشل جزئي ← إعادة بنفس batchId ══');
{ const { page, calls } = await open();
  await add(page, 'extra', '66177'); await add(page, 'extra', '66180');
  await setAmt(page, 0, 75); await setAmt(page, 1, 50); await setCash(page, 125);
  failIds = new Set(['104']);
  await page.click('#payBtn'); await page.waitForSelector('#confirmOverlay.open'); calls.length = 0; await page.click('#confirmOkBtn');
  await page.waitForSelector('#paySumOverlay.open'); await sleep(200);
  const first = exCalls(calls);
  is(first.length === 2 && /ناقصة/.test(await page.locator('#paySumTitle').innerText()), 'F1: التاني فشل ← «الجلسة ناقصة» في الملخّص', await page.locator('#paySumTitle').innerText());
  await page.click('#paySumOk');
  const r = await page.evaluate(() => ({ n: extraEntries.length, runs: extraEntries.map(e => e.run), keep: !!extraRun }));
  is(r.n === 2 && JSON.stringify(r.runs) === '["done","error"]' && r.keep, 'F2: الصفين فضلوا (الناجح ✓ والفاشل ✗) والجلسة محفوظة للإعادة', JSON.stringify(r));
  is(/اتسجّل/.test(await flag(page, 0)) && /فشل/.test(await flag(page, 1)) && await page.locator('input[data-xamt="0"]').isDisabled(), 'F3: الناجح بعلامة ✓ ومبلغه مقفول، والفاشل «فشل — أعد المحاولة»');
  failIds = new Set();
  const s = await st(page);
  is(!s.dis, 'F4: التسجيل متاح للإعادة', JSON.stringify(s));
  await page.click('#payBtn'); await page.waitForSelector('#confirmOverlay.open'); calls.length = 0; await page.click('#confirmOkBtn');
  await page.waitForSelector('#paySumOverlay.open'); await sleep(200);
  const second = exCalls(calls);
  is(second.length === 2 && new Set([...first, ...second].map(c => c.body.batchId)).size === 1, 'F5: الإعادة بنفس batchId (الـ Worker بيرجّع already للي اتكتب) — الخزنة مش هتشوف جلسة تانية ناقصة', JSON.stringify([...first, ...second].map(c => c.body.batchId)));
  is(await page.evaluate(() => extraEntries.length) === 0 && await page.evaluate(() => extraRun) === null, 'F6: بعد النجاح الكامل بيتفضّى ويتنسى batchId');
  await page.click('#paySumOk');
  // منع من الـ Worker (blocked) = الجلسة بتقف
  await add(page, 'extra', '66177'); await add(page, 'extra', '66180');
  await setAmt(page, 0, 75); await setAmt(page, 1, 50); await setCash(page, 125);
  blockIds = new Set(['103']);
  await page.click('#payBtn'); await page.waitForSelector('#confirmOverlay.open'); calls.length = 0; await page.click('#confirmOkBtn');
  await page.waitForSelector('#paySumOverlay.open'); await sleep(200);
  is(exCalls(calls).length === 1 && /اتوقفت|ناقصة|فشلت/.test(await page.locator('#paySumTitle').innerText()) && await page.evaluate(() => extraEntries.length) === 2, 'F7: منع من الـ Worker ← الجلسة بتقف عند أول أوردر', await page.locator('#paySumTitle').innerText());
  blockIds = new Set(); }

console.log('\n══ G: الجلسة المختلطة ما اتغيّرتش ══');
{ const { page, calls } = await open();
  await add(page, 'collect', '66201'); await add(page, 'extra', '66177'); await setAmt(page, 0, 75);
  await setCash(page, 1175);
  const s = await st(page);
  is(!s.dis && /تسجيل الدفع/.test(s.label), 'G1: تحصيل + شحن إضافي ← الزرار العادي «تسجيل الدفع» ومفتوح', JSON.stringify(s));
  await page.click('#payBtn'); await page.waitForSelector('#confirmOverlay.open');
  is(!/جلسة شحن إضافي بلا تحصيل/.test(await page.locator('#confirmBody').innerText()), 'G2: نافذة التأكيد من غير نص «بلا تحصيل»');
  calls.length = 0; await page.click('#confirmOkBtn'); await page.waitForSelector('#paySumOverlay.open'); await sleep(200);
  const pays = calls.filter(c => c.action === 'pay');
  is(pays.length === 1 && exCalls(calls).length === 0, 'G3: نداء pay واحد · صفر extraShipping (الإضافي بيركب على sessionMeta زي الأول)', JSON.stringify(calls.map(c => c.action)));
  const sm = pays[0].body.sessionMeta;
  is(sm.extraShipping.length === 1 && sm.extraShipping[0].amount === '75.00' && sm.extraShippingTotal === '75.00' && sm.batchExpected.orders === 1 && sm.batchExpected.net === '1175.00', 'G4: sessionMeta.extraShipping + batchExpected (orders=1 · net=1175) زي العقد القديم', JSON.stringify(sm.batchExpected)); }

await browser.close(); server.close();
console.log(`\n${fail ? '❌' : '✅'} النتيجة: ${pass} عدّى · ${fail} فشل`); process.exit(fail ? 1 : 0);
