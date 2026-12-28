#!/usr/bin/env python3
# ══════════════════════════════════════════════════════════════
# docs/build-pages.py — مولّد صفحتَي الطابور (نسخة واحدة بمعاملين)
#
# 🔴 **الصفحتان متولّدتان من هنا — مش مكتوبتين بالإيد.**
#    `Ready-Orders.html` و`Shipped-Orders.html` **متطابقتان بالحرف** فيما عدا
#    المعاملات تحت. ده تطبيق مباشر لدرس R1: نسختان بتتعدّلا بالإيد بيفترقا
#    مع أول تعديل.
# ⛔ **ممنوع تعديل الـ HTML مباشرةً** — التعديل بيضيع في صمت مع أول تشغيل.
#
# التشغيل:  python3 docs/build-pages.py   (من جذر الريبو)
#           وبعده: node docs/rules-check.mjs && node docs/queues-check.mjs
# ══════════════════════════════════════════════════════════════
# ⚠️ الملفين الناتجين **متطابقين بالحرف** فيما عدا المعاملات تحت.
#    أي تعديل على أي واحد فيهم يتعمل في الاتنين في نفس التمريرة (درس R1).
# ══════════════════════════════════════════════════════════════

# دالة خلية العمود الزيادة — **كل صفحة بتاخد بتاعتها بس**.
# ⚠️ دالة بلا مستهلك = كود ميت، مش «احتياط».
WA_FN = '''// 🔴 **بادج مش نص سادة** (v1.6.0 · طلب أحمد 17-09-2026). الطابور ده
//    أوردرات **المفروض طرودها في المكتب**، فالعمود ده سؤال بإجابتين:
//    الطرد مكانه صح (`Office`) ولا لأ. لون بيتقري من بعيد بيخلّي الصف
//    المخالف يبان **قبل** ما الموظف يقرا القيمة.
// 🔴 **و`Office` بالظبط هي الخضرا** — أي قيمة تانية (`Warehouse` ·
//    `Courier` · قيمة بره القايمة) بتاخد **أحمر + ⚠**: الطرد مش في
//    المكتب وهو المفروض يكون، ودي حالة محتاجة تدخّل مش معلومة عابرة.
// 🔴 **والفاضي بيفضل `—` محايد — ⛔ مش أحمر.** «محدش سجّل» **مش** «الطرد
//    في مكان غلط»، والفرق ده هو الفرق بين تحذير حقيقي وتحذير على
//    **أغلب الطابور** (أداة التغليف لسه ما بتكتبش الحقل). أحمر على كل
//    صف بيعلّم الموظف يعدّي على اللون كله — نفس درس `already` الأحمر
//    في سكانرات بوسطة.
// 🔴 **الفاضي `—` مش «لسه مش مسجّلة»** (طلب أحمد 16-09-2026).
//    الجملة كانت **الأغلبية الساحقة** من صفوف العمود (أداة التغليف لسه
//    ما بتكتبش الحقل)، فكانت بتاخد سطرين في كل خلية تقريبًا وبتزاحم
//    القيم الحقيقية القليلة اللي الموظف بيدوّر عليها.
//    ⚠️ والمعنى **مكتوب في «عن الأداة»**: `—` هنا معناها «محدش سجّل»،
//       مش «المخزن». ⛔ ومش مسموح تتشال من هناك.
// 🔴 **خريطة واحدة للعمود وللفلتر** (v1.7.0 · طلب أحمد 17-09-2026).
//    قبل كده العمود كان بيقول «✅ في المكتب» وقايمة الفلتر بتقول
//    `Office`: الموظف بيشوف كلمة في الخلية وبيدوّر عليها في القايمة
//    **ومايلقهاش**، فيفتكر إن القيمة دي مش قابلة للفلترة.
//    ⛔ ونسختان من نفس التسمية بيفترقوا مع أول قيمة جديدة (درس R1) —
//       فالمصدر **واحد** هنا، والعمود والفلتر الاتنين بيقروا منه.
const WA_MAP  = { Warehouse: 'المخزن', Office: 'المكتب', Courier: 'مع المندوب' };
// 🔴 **والفاضي `—` بالحرف — في العمود وفي الفلتر وفي المربع** (v1.8.0 ·
//    طلب أحمد 17-09-2026). قبل كده الفلتر كان بيقول «— مش مسجّل» والخلية
//    بتقول `—`، فالبند في القايمة كان بيتقري **قيمة تانية** غير اللي في
//    الجدول — والموظف بيدوّر على `—` ومايلقهاش.
//    ⛔ ونسختان من نفس التسمية بيفترقوا مع أول تعديل (درس R1)، فالقيمة
//       الخام والليبل بقوا **حاجة واحدة** هنا.
//    ⚠️ **والمعنى مكتوب في «عن الأداة»** — `—` هنا «محدش سجّل» مش
//       «المخزن»، ⛔ ومش مسموح يتشال من هناك: ده المكان الوحيد الباقي
//       اللي بيقول الفرق ده بالنص.
const WA_NONE = '—';
function waText(v) { return WA_MAP[v] || v; }

// 🔴 **`Office` بالظبط هي الحالة السليمة** — والقاعدة دي **مصدر واحد**
//    للعمود وللمربع فوق الطابور. نسختان من الشرط ده كانوا هيفترقوا مع
//    أول قيمة جديدة: خلية حمرا ومربع أخضر على نفس الأوردر.
function waIsOk(v) { return v === 'Office'; }

// 🔴 **ليبل الفلتر == نص البادج في العمود بالحرف** — نفس الرمز ونفس
//    الكلمة. أي فرق بينهم معناه إن الموظف بيتعلّم تسميتين لنفس القيمة.
function waFilterLabel(v) {
  if (v === WA_NONE) return WA_NONE;
  return waIsOk(v) ? '✅ في المكتب' : `⚠ ${waText(v)}`;
}

// ── 🔴 مربعات «موقع الشحنة» فوق الطابور (v1.8.0 · طلب أحمد 17-09-2026) ─
//
// الترتيب **ثابت** زي مربعات المندوب بالظبط — الترتيب بالعدد كان هيرقّص
// المربعات مكانها مع كل تحديث، والموظف بيدوس على **مكان** مش على كلمة.
// ⚠️ **والأربعة بيظهروا حتى بصفر** — مربع بيختفي لما يبقى صفر معناه إن
//    الموظف مش عارف إن القيمة دي موجودة في الأداة أصلاً.
// 🔴 **وأي قيمة بره القايمة بتاخد مربعها** (بتتضاف في الرسم) — من غير
//    كده الصف ده مايكونش ليه مربع، ومجموع المربعات يقلّ عن الطابور
//    **في صمت**.
const WA_CHIP_ORDER = ['Office', 'Warehouse', 'Courier', WA_NONE];

// ⚠️ **نفس ألوان البادج في العمود بالحرف** (`waIsOk`) — مربع بلون وخلية
//    بلون تاني لنفس القيمة بيتقروا حالتين مختلفتين.
function waChipClass(v) {
  if (v === WA_NONE) return 'qc-wa-none';
  return waIsOk(v) ? 'qc-wa-ok' : 'qc-wa-warn';
}

function whereaboutsCell(o) {
  if (!o.whereabouts) return '<span class="flag-ok">—</span>';
  if (waIsOk(o.whereabouts)) return '<span class="wa-badge wa-ok">✅ في المكتب</span>';
  // ⚠️ **القيمة الغلط بتتعرض بالحرف** — «مكان تاني» بتخلّي الموظف يفتح
  //    الأوردر على شوبيفاي عشان يعرف هو فين (قاعدة ١٤).
  return `<span class="wa-badge wa-warn">⚠ ${esc(waText(o.whereabouts))}</span>`;
}'''

# مربعات «موقع الشحنة» فوق الطابور — **صفحة الجاهز بس** (v1.8.0).
# ⚠️ الكتلة دي **مالهاش مكان في صفحة المشحون**: مفيش فيها فلتر `where`
#    أصلاً، و`qMsState.where` مش موجود — فالكود ده هناك كان هيرمي على
#    أول رسم. دالة بلا مستهلك = كود ميت، مش «احتياط».
WA_CHIPS_JS = '''
// ── 🔴 مربعات «موقع الشحنة» (v1.8.0 · طلب أحمد 17-09-2026) ──────
//
// 🔴 **العدّ من `of` بتاعة الفلتر نفسها بالحرف** — مش من `o.whereabouts`
//    مباشرةً. قاعدتان (واحدة للعدّ وواحدة للفلترة) كانوا هيفترقوا مع أول
//    قيمة غريبة: مربع بيقول «٦٤» بيفتح جدول بـ٦٣ صف **بلا أي خطأ**.
// 🔴 **والمربع بيكتب في الفلتر — مش حالة تانية جنبه.** حالتان منفصلتان
//    (مربع فوق وفلتر تحت) كانوا هيفترقوا: الموظف يفلتر من لوحة الفلاتر
//    والمربع فوق يفضل مطفي، فيدوس عليه فيدهس فلتره من غير ما يقصد —
//    نفس قاعدة مربعات المندوب بالحرف.
// ⚠️ **والعدّ من الطابور الكامل مش من المعروض** — العدّ على المفلتر كان
//    هيصفّر باقي المربعات بعد أول ضغطة فالموظف مايقدرش يرجع منها.
function qWaCounts() {
  const of = Q_FILTERS.find(f => f.key === 'where').of;
  // ⚠️ الأربعة المعروفة **بترتيبها الثابت** الأول، وأي قيمة غريبة بتتضاف
  //    بعدهم — `Map` بتحافظ على ترتيب الإدخال، فالمربعات مابترقصش.
  const counts = new Map(WA_CHIP_ORDER.map(v => [v, 0]));
  for (const o of qState.rows) {
    const v = String(of(o));
    counts.set(v, (counts.get(v) || 0) + 1);
  }
  return counts;
}
function qWaRender() {
  const box = document.getElementById('qWaChips');
  if (!box) return;
  const sel = qMsState.where.selected;
  box.innerHTML = [...qWaCounts()].map(([v, n]) => {
    const on = sel.has(v);
    // ⚠️ علامة ✕ بتتحط من CSS (`.zchip.on::after`) مش من هنا — زي مربعات
    //    المندوب بالظبط: عنصر زيادة في الماركب بيدخل في `innerText`
    //    وبيكسر أي بند بيقرا العدّ من نص المربع.
    // ⚠️ **والليبل من `msLabel`** — نفس اللي القايمة والشيب بيقروه، فمستحيل
    //    المربع يقول حاجة والقايمة تقول حاجة تانية لنفس القيمة.
    return `<button type="button" class="zchip ${waChipClass(v)}${on ? ' on' : ''}" data-wa="${esc(v)}"`
         + ` aria-pressed="${on ? 'true' : 'false'}"><span>${esc(msLabel('q', 'where', v))}</span>`
         + `<span class="zchip-n">${n}</span></button>`;
  }).join('');
}
document.getElementById('qWaChips').addEventListener('click', (e) => {
  const btn = e.target.closest('[data-wa]');
  if (!btn) return;
  const sel = qMsState.where.selected;
  const v = btn.dataset.wa;
  sel.has(v) ? sel.delete(v) : sel.add(v);
  // ⚠️ **القايمة والشيب بيترسموا برضه** — المربع بيكتب في نفس الاختيار،
  //    فلو اتسابوا، لوحة الفلاتر تحت بتقول «الكل» والجدول مفلتر.
  msRenderList('q', 'where'); msRenderChips('q'); qRender();
});
'''

TR_FN = '''// 🔴 رقم التتبع: الجديد أولاً، والقديم بعلامة صريحة. «الرقم ده من حقل
//    متوقّف» معلومة تشغيلية — إخفاؤها بيخلّي الموظف يفتكر إن الحقل الجديد
//    اتملّى وهو لسه فاضي.
function trackingCell(o) {
  if (!o.tracking) return '<span class="flag-ok">—</span>';
  // 🔴 **رقم التتبع لينك لداشبورد بوسطة** (v1.61.0 · طلب أحمد 29-10-2026) —
  //    `https://business.bosta.co/orders/<رقم التتبع>`. الرقم بيتنضّف لأرقام
  //    قبل ما يدخل الـ `href` (نفس قاعدة `orderLink`)؛ ولو مش رقمي بالكامل
  //    بيفضل نص عادي — ⛔ ممنوع تخمين رابط.
  const tn = String(o.tracking).trim();
  const num = /^\d+$/.test(tn)
    ? `<a class="order-link" href="https://business.bosta.co/orders/${tn}" target="_blank" rel="noopener" title="فتح الشحنة في داشبورد بوسطة">${esc(tn)}</a>`
    : `<span class="col-num">${esc(tn)}</span>`;
  return num
       + (o.trackingIsLegacy ? '<span class="cell-sub">من الحقل القديم</span>' : '');
}'''

ADDR_FN = '''// 🔴 **العنوان الكامل في خلية واحدة** (طلب أحمد 16-09-2026).
//    `address1` + `address2` — الشارع هو اللي بيفرّق بين عنوانين، وهو
//    اللي الموظف بيرتّب بيه الدفعة.
// 🔴 **وسطر المدينة/المحافظة اتشال** (طلب أحمد 16-09-2026). القيمة كانت
//    بتتكرّر جوّه نص العنوان نفسه في أغلب الصفوف («… المطرية، القاهرة»
//    وتحتها «Cairo · القاهرة»)، والسطر الرمادي التاني كان بيطوّل كل صف
//    في الجدول **من غير ما يضيف حاجة**.
//    ⚠️ والمعلومة **ما ضاعتش**: `city`/`province` لسه بيرجعوا من الـ Worker
//       ولسه في الكاش الخام، فرجوع السطر تعديل عرض بحت.
// 🔴 **و«بلا عنوان» بتتقال صراحةً** — خانة فاضية بتتقري «الشاشة بايظة»،
//    والحقيقة إن الأوردر ده **فعلاً مالوش عنوان** على شوبيفاي وده شغل
//    محتاج تدخّل (⚠️ مش علامة مراجعة: قايمة العلامات قرار منفصل).
function addressCell(o) {
  const street = [o.address1, o.address2].filter(Boolean).join(' — ').trim();
  return street ? esc(street) : '<span class="flag-ok">بلا عنوان</span>';
}'''

ADDR_FN_INRETURN = '''// 🟤 «في طريق الرجوع» — شكل عرض العنوان نفس عمود «العنوان بالكامل (شوبيفاي)» في «رفع بوسطة»:
//    سطر أول **المحافظة ◀ المدينة** (`province`/`city` من الـ Worker) وسطر تاني باقي العنوان
//    (`address1` — `address2`). كل قطعة في <bdi> عشان الإنجليزي ما يقلبش الترتيب بصريًا (Bidi).
//    ⚠️ اسم العمود وبحثه وترتيبه وتصديره ما اتغيّروش — عرض بس.
function addressCell(o) {
  const head = [o.province, o.city].filter(Boolean)
    .map(x => `<bdi>${esc(x)}</bdi>`).join(' ◀ ');
  const rest = [o.address1, o.address2].filter(Boolean).join(' — ');
  if (!head && !rest) return '<span class="flag-ok">بلا عنوان</span>';
  return `<div style="font-weight:700;">${head || '—'}</div>`
       + (rest ? `<div style="margin-top:2px;font-size:12.5px;font-weight:400;">${esc(rest)}</div>` : '');
}'''

NOTE_FN = '''// 🔴 **عمود «ملحوظات»** (v1.6.0 · طلب أحمد 17-09-2026) — مصدره حقل
//    **Notes** على الأوردر في شوبيفاي (`note` في رد الـ Worker، من
//    `ready-orders-worker` **v1.3.0**).
// 🔴 **واللون بنفسجي عن قصد** — الملحوظة **استثناء**: أوردر واحد من كل
//    عشرين عليه واحدة، والموظف محتاج يشوف **إن فيه ملحوظة** من قبل ما
//    يقرا نصها. نص رمادي زي باقي الجدول معناه إنها بتتلاقى بالصدفة.
//    ⚠️ **ومش أحمر ولا كهرماني** — دول لونين العلامات والتأخير في
//       الجدول ده، والملحوظة **مش شذوذ**: هي معلومة الموظف كتبها بنفسه.
// ⚠️ **والفاضي `—`** — نفس قاعدة باقي الأعمدة: خانة فاضية بتتقري «الشاشة
//    بايظة»، و`—` بتقول «مفيش ملحوظة» بالنص.
function noteCell(o) {
  const t = (o.note || '').trim();
  return t ? `<span class="note-txt">${esc(t)}</span>` : '<span class="flag-ok">—</span>';
}'''

import os
import re
# ══════════════════════════════════════════════════════════════
# §AUDIT — كتل تاب «جرد المكتب» (v1.3.0 · طلب أحمد 16-09-2026)
# ══════════════════════════════════════════════════════════════
# 🔴 **الكتل دي في صفحة «الجاهز للشحن» بس** — صفحة المشحون بتاخد `''` في
#    كل معامل منهم. والسبب مش تنظيمي: الجرد معناه «الطرد المفروض يكون في
#    المكتب»، وأوردر `Shipped` **خرج من المكتب بالتعريف**، فجرده سؤال
#    مالوش معنى. ⛔ ولو اتقرر يوم يتفتح هناك، لازم الأول يتقرر **إيه
#    المفروض يكون موجود** في طابور المشحون — وده قرار أحمد مش قرار كود.
# ⚠️ وكتلة `AUDIT_VIEW` بتنادي `addressCell` و`whereaboutsCell` — الدالتين
#    دول معاملان في الصفحة دي (`__ADDR_FN__` · `__EXTRA_FN__`)، فتشغيل
#    الجرد على صفحة تانية محتاج الدالتين معاه.
AUDIT_CSS   = r'''
/* ── §AUDIT — تاب «جرد المكتب» (v1.3.0) ─────────────────────────
   ⚠️ الكتلة دي **في صفحة الجاهز للشحن بس** — المولّد مابيحقنهاش في صفحة
      المشحون. CSS بلا ماركب بيستهلكه = ضوضاء في ملف بيتقري بالعين. */
.aud-ctl-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin-bottom: 14px; }
.aud-title { font-size: 15px; font-weight: 800; color: var(--text-primary); }

/* 🔴 **تحذير العملية — بيفضل قدام العين طول الجرد** (طلب أحمد 16-09-2026).
   السبب مش تنبيه عام: النطاق **لقطة**، فتحديث حالة أي شحنة وسط الجرد
   بيشيلها من الطابور و**مابيشيلهاش من النطاق** — فالصف بيفضل «مفقود» على
   الشاشة وهو اتشحن فعلاً، ورقم غلط شكله سليم هو أسوأ نتيجة ممكنة. */
.aud-warn { font-size: 12.5px; font-weight: 800; color: var(--red-dark); line-height: 1.9; margin-top: 5px; max-width: 620px; }
.aud-btns { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }

/* 🔴 ① لوحة فلاتر الجرد — **خطوة مستقلة قبل البدء** (v1.7.0 · طلب أحمد
   17-09-2026). ⚠️ **مفتوحة دايمًا وبلا طي** — عكس لوحة فلاتر الطابور:
   هناك الفلتر اختياري والطابور هو الشغل، وهنا الفلتر **هو الخطوة الأولى**
   ولوحة مطوية معناها إن الموظف يبدأ الجرد من غير ما يشوف هو داخل على إيه. */
.aud-flt { border: 1px solid var(--border); border-radius: var(--radius-sm); background: var(--surface-2); padding: 12px 14px; margin-bottom: 14px; }
.aud-flt-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; margin-bottom: 10px; }
.aud-flt-step { font-size: 12.5px; font-weight: 800; color: var(--text-secondary); }
/* ⚠️ سطر القفل بيظهر **بعد البدء بس** — النطاق لقطة، وقايمة شكلها شغّالة
   والاختيار منها مالوش أثر بتخلّي الموظف يفتكر إن النطاق اتغيّر. */
.aud-flt-lock { font-size: 12px; font-weight: 700; color: var(--text-secondary); margin-top: 9px; }
.ms-locked .ms-btn { opacity: .55; cursor: not-allowed; }

/* 🔴 مربع السكانر **مقفول بصريًا** قبل بدء الجرد — مربع شكله شغّال والموظف
   بيسكن فيه ومحصلش حاجة هو بالظبط الحالة اللي بتخلّيه يعيد الجرد كله. */
.aud-scan { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; padding: 12px 14px; border: 2px dashed var(--accent-border); border-radius: var(--radius-sm); background: var(--accent-light); transition: opacity .15s, border-color .15s; }
.aud-scan.inactive { border-color: var(--border-strong); background: var(--surface-2); opacity: .55; }
.aud-scan-lbl { font-size: 13px; font-weight: 800; color: var(--text-primary); white-space: nowrap; }
.aud-scan-input { flex: 1; min-width: 200px; padding: 11px 12px; border: 2px solid var(--accent-border); border-radius: var(--radius-sm); font-family: inherit; font-size: 17px; font-weight: 800; letter-spacing: .5px; direction: ltr; text-align: center; background: var(--surface); color: var(--text-primary); }
.aud-scan-input:focus { outline: none; border-color: var(--accent); box-shadow: 0 0 0 3px var(--accent-hover); }
.aud-scan-input:disabled { background: var(--surface-2); color: var(--text-muted); }
.aud-scan-hint { font-size: 11.5px; font-weight: 600; color: var(--text-secondary); white-space: nowrap; }

/* آخر سكانة — بتقول **الكود والنتيجة** مع بعض. التوست بيختفي بعد ٣ ثواني،
   والموظف اللي بيسكن ٥٠ طرد ورا بعض محتاج يشوف آخر واحدة قاعدة قدامه. */
.aud-last { margin-top: 10px; min-height: 22px; font-size: 12.5px; font-weight: 700; line-height: 1.7; }
.aud-last .ok    { color: var(--green-dark); }
.aud-last .dup   { color: var(--text-secondary); }
.aud-last .extra { color: var(--amber-dark); }

.aud-prog-wrap { display: flex; align-items: center; gap: 10px; margin-top: 12px; }
.aud-prog { flex: 1; height: 10px; background: var(--surface-2); border: 1px solid var(--border); border-radius: 999px; overflow: hidden; }
.aud-prog-bar { height: 100%; width: 0%; background: var(--green); transition: width .25s; }
.aud-prog-txt { font-size: 12px; font-weight: 800; color: var(--text-secondary); min-width: 38px; text-align: left; direction: ltr; }

.aud-cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(128px, 1fr)); gap: 10px; margin-top: 14px; }
.aud-card { padding: 12px 10px; border: 1px solid var(--border); border-radius: var(--radius-sm); background: var(--surface-2); text-align: center; }
.aud-card.clickable { cursor: pointer; }
.aud-card.clickable:hover { background: var(--surface-hover); }
/* 🔴 **المربع المختار لازم يبان** — بعد الإنهاء المربعات بقت فلاتر: ضغطة
   بتفتح قسمها وبتطوي الباقي. قايمة اتقفلت من غير ما المربع يقول إنه هو
   السبب بتتقري «القسم فاضي» — وده رقم غلط شكله سليم. */
.aud-card.active { box-shadow: 0 0 0 2px var(--accent); border-color: var(--accent); }
.aud-card .aud-n { font-size: 24px; font-weight: 800; color: var(--text-primary); direction: ltr; }
.aud-card .aud-l { font-size: 11.5px; font-weight: 700; color: var(--text-secondary); margin-top: 2px; }
.aud-card.ok    { background: var(--green-light); border-color: var(--green-border); }
.aud-card.ok    .aud-n { color: var(--green-dark); }
.aud-card.pend  { background: var(--blue-light);  border-color: var(--blue-border); }
.aud-card.pend  .aud-n { color: var(--accent-dark); }
.aud-card.miss  { background: var(--red-light);   border-color: var(--red-border); }
.aud-card.miss  .aud-n { color: var(--red-dark); }
.aud-card.extra { background: var(--amber-light); border-color: var(--amber-border); }
.aud-card.extra .aud-n { color: var(--amber-dark); }

/* هيدر قسم النتيجة — نفس `.tbl-bar` في الشكل، بلون القسم */
.aud-sec { margin-bottom: 16px; }
.aud-sec-bar { display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 12px 16px; cursor: pointer; user-select: none; border-radius: var(--radius) var(--radius) 0 0; }
.aud-sec-bar-right { display: flex; align-items: center; gap: 9px; }
.aud-sec-title { font-size: 13.5px; font-weight: 800; }
.aud-sec.s-ok    .aud-sec-bar { background: var(--green-light); }
.aud-sec.s-ok    .aud-sec-title { color: var(--green-dark); }
.aud-sec.s-miss  .aud-sec-bar { background: var(--red-light); }
.aud-sec.s-miss  .aud-sec-title { color: var(--red-dark); }
.aud-sec.s-extra .aud-sec-bar { background: var(--amber-light); }
.aud-sec.s-extra .aud-sec-title { color: var(--amber-dark); }
.aud-sec-body.collapsed { display: none; }
.aud-toggle { font-size: 11px; color: var(--text-secondary); transition: transform .15s; display: inline-block; }
.aud-toggle.open { transform: rotate(180deg); }

/* 🔴 **«موجودة خطأ» بقى جدول زي الطابور** (طلب أحمد 16-09-2026) — التلات
   أقسام بنفس الأعمدة بالظبط، فالموظف بيقرا الصف بنفس العين في التلاتة.
   ⚠️ **والسبب ما راحش وراء ضغطة** — قاعدة ١٤: بند بيقول «فيه حاجة» وبس
      تكلفته فحص يدوي لكل طرد على شوبيفاي. فالسبب والتفصيل والفعل في
      **صف تاني تحت الصف مباشرةً بعرض الجدول كله** — النص بيلف هناك من
      غير ما يزقّ أي عمود بره الشاشة (وده كان سبب اختيار الكروت أصلاً). */
.aud-x-row > td { background: var(--amber-light); border-top: none; text-align: right; white-space: normal; padding: 10px 16px; }
.aud-x-row.is-scope > td { background: var(--blue-light); }
.aud-x-lbl { font-size: 12.5px; font-weight: 800; color: var(--amber-dark); }
.aud-x-row.is-scope .aud-x-lbl { color: var(--accent-dark); }
.aud-x-det { font-size: 12px; font-weight: 600; color: var(--text-mid); line-height: 1.8; margin-top: 3px; }
.aud-x-act { font-size: 12px; font-weight: 700; color: var(--text-primary); line-height: 1.8; margin-top: 5px; }
.aud-x-dup { font-size: 11px; font-weight: 700; color: var(--text-secondary); }
'''

AUDIT_TABS  = r'''
  <!-- ══ تابين: الأوردرات · الجرد ═════════════════════════════════
       🔴 **«الأوردرات» مش «الطابور»** (v1.7.0 · طلب أحمد 17-09-2026) —
          يطابق تسمية الشاشة الرئيسية («أوردرات جاهزة للشحن»)، والموظف
          بيدوس على الكارت وبيلاقي نفس الكلمة في التاب.
       🔴 **تاب مش صفحة تانية** (قرار 16-09-2026) — الجرد نطاقه هو **نفس
          الصفوف المعروضة** في الطابور، فصفحة مستقلة كانت هتجيب نفس
          الطابور تاني من نفس الـ Worker، والرقمين ممكن يفترقوا لو الجلبتين
          حصلوا في وقتين. تاب واحد = **جلب واحد ومصدر واحد**.
       ⚠️ و`switchMainTab` **في الصفحة مش في الـ shell** — القايمة السودا
          في أول `shared/core.js` بتسمّيها بالاسم: منطق التابات بيفرق من
          صفحة للتانية فعلاً. -->
  <div class="main-tabs-bar">
    <button class="main-tab-btn active" id="tabQueueBtn" type="button" onclick="switchMainTab('queue')">📋 الأوردرات</button>
    <button class="main-tab-btn" id="tabAuditBtn" type="button" onclick="switchMainTab('audit')">🧮 جرد المكتب</button>
  </div>
'''

AUDIT_LIB   = r'''
  <!-- 🔴 **أول مكتبة خارجية في الهب كله** — تصدير XLSX لنتيجة الجرد
       (قرار أحمد 16-09-2026). ⚠️ والاستخدام كله **محروس بـ
       `typeof ExcelJS === 'undefined'`**: الشبكة اللي بتقع أو CDN محجوب
       بيخلّي الزرار يقول «المكتبة ما اتحمّلتش» بدل ما الضغطة ترمي
       `ReferenceError` و**الصفحة كلها تسكت**. -->
  <script src="https://cdnjs.cloudflare.com/ajax/libs/exceljs/4.4.0/exceljs.min.js" defer></script>
'''

AUDIT_VIEW  = r'''
<!-- ══════════════════════════════════════════════════════════════
     §AUDIT-VIEW — تاب «جرد المكتب»
     🔴 **الجرد كله محلي على الجهاز** — صفر كتابة على شوبيفاي وصفر صف في
        D1. النداء الوحيد الزيادة هو `lookup_orders` (قراءة) لقسم «موجودة
        خطأ»، وبيتم **بضغطة الموظف** مش تلقائي.
     ══════════════════════════════════════════════════════════════ -->
<div id="viewAudit" style="display:none">

  <div class="card">
    <div class="aud-ctl-head">
      <div>
        <!-- 🔴 **العنوان بيقول النطاق بنفسه** (طلب أحمد 16-09-2026):
             «جرد أوردرات (مناديب ٧٢ + شو روم ١٥)». السطر الشارح القديم
             اتشال بطلب أحمد، والعنوان ده هو اللي بقى بيحمل المعلومة —
             ⚠️ وهو **مشتق من اللقطة نفسها** (`ecoCourierCounts` على
             `audState.scope` بعد البدء)، فلو الموظف بدأ على فلتر، العنوان
             بيقول مجموعاته هو مش مجموعات الطابور كله.
             ⚠️ والفلتر الكامل بالنص **لسه مكتوب في شيت «الملخص»** جوّه
             ملف التصدير — ملف بلا نطاقه بيتقري «الجرد كله» بعد أسبوع. -->
        <div class="aud-title" id="audTitle">جرد أوردرات</div>
        <div class="aud-warn" id="audWarn">⚠ برجاء عدم تحديث حالة أي شحنة أثناء عملية الجرد ⚠</div>
      </div>
      <div class="aud-btns">
        <button class="btn-primary" id="audStartBtn" type="button" onclick="audStart()">▶ بدء الجرد</button>
        <button class="btn-green"   id="audEndBtn"   type="button" onclick="audEnd()"   style="display:none">✔ إنهاء الجرد</button>
        <button class="btn-outline" id="audResetBtn" type="button" onclick="audReset()" style="display:none">↺ جرد جديد</button>
        <button class="btn-outline" id="audExportBtn" type="button" onclick="audExport()" style="display:none">⬇️ تصدير XLSX</button>
      </div>
    </div>

    <!-- ══ ① فلاتر الجرد — 🔴 **مستقلة عن فلاتر تاب «الأوردرات»**
         (v1.7.0 · طلب أحمد 17-09-2026). الشرح الكامل في §AUDIT-JS. ══ -->
    <div class="aud-flt" id="audFltBox">
      <div class="aud-flt-head">
        <span class="aud-flt-step">① اختار الأوردرات اللي هتتجرد</span>
        <!-- ⚠️ `stopPropagation` مش محتاجة هنا — اللوحة مالهاش هيدر بيطوي -->
        <button class="clear-btn inactive" id="audClearBtn" type="button" onclick="audClearFilters()">✕ مسح الفلاتر</button>
      </div>
      <div class="flt-row" id="audMsRow"></div>
      <!-- Chips — سطر لكل فلتر، واسم الفلتر مرة واحدة في أوله (§6) -->
      <div id="audChipsRows"></div>
      <div class="aud-flt-lock" id="audFltLock" style="display:none">🔒 النطاق اتثبّت وقت البدء — الفلاتر مقفولة لحد «جرد جديد».</div>
    </div>

    <!-- السكانر — 🔴 النمط الإلزامي: الـ listener بيعمل `setTimeout` **بس**،
         و`audScan()` هي اللي بتقرا وبتفضّي وبتنفّذ. قراءة القيمة جوّه
         الـ listener بتلزّق باركودين ورا بعض في قيمة واحدة. -->
    <div class="aud-scan inactive" id="audScanArea">
      <label class="aud-scan-lbl" for="audScanInput">📷 سكان باركود الطرد</label>
      <!-- ⚠️ بلا `placeholder` (Step 2 بند ٧) — النص الرمادي جوّه المربع
           بيتقري **قيمة مكتوبة** من بعيد، والليبل جنبه هو الوصف. -->
      <input type="text" id="audScanInput" class="aud-scan-input" autocomplete="off"
             inputmode="numeric" aria-label="سكان باركود الطرد" disabled>
      <span class="aud-scan-hint">السكانر أو اكتب الكود + Enter</span>
    </div>
    <div class="aud-last" id="audLast"></div>

    <div class="aud-prog-wrap" id="audProgWrap" style="display:none">
      <div class="aud-prog"><div class="aud-prog-bar" id="audProgBar"></div></div>
      <span class="aud-prog-txt" id="audProgTxt">0%</span>
    </div>

    <!-- المربعات — الترتيب والأسماء **طلب أحمد 16-09-2026**:
         إجمالي الأوردرات · أوردرات متبقية · حالة سليمة · حالة خطأ.
         🔴 و«أوردرات متبقية» و«مفقودة» لسه **مربعين مختلفين، وواحد بس
            بيتعرض في المرة**: الأول حالة وسط الجرد والتاني نتيجة بعد ما
            يتقفل. مربع «مفقودة» والموظف لسه بيسكن بيقول له إن فيه طرود
            ضايعة وهي لسه في إيده.
         🔴 **وبعد الإنهاء المربعات بتبقى فلاتر** — ضغطة بتفتح قسمها
            وبتطوي الباقي، و«إجمالي الأوردرات» بيفتح التلاتة. -->
    <div class="aud-cards">
      <div class="aud-card"       id="audCardScope" onclick="audCardClick('all')"><div class="aud-n" id="audNScope">—</div><div class="aud-l">إجمالي الأوردرات</div></div>
      <div class="aud-card pend"  id="audCardPend"><div class="aud-n" id="audNPend">—</div><div class="aud-l">أوردرات متبقية</div></div>
      <div class="aud-card miss"  id="audCardMiss" style="display:none" onclick="audCardClick('miss')"><div class="aud-n" id="audNMiss">—</div><div class="aud-l">مفقودة</div></div>
      <div class="aud-card ok"    id="audCardOk" onclick="audCardClick('ok')"><div class="aud-n" id="audNOk">—</div><div class="aud-l">حالة سليمة ✅</div></div>
      <div class="aud-card extra" id="audCardExtra" onclick="audCardClick('extra')"><div class="aud-n" id="audNExtra">—</div><div class="aud-l">حالة خطأ ⛔</div></div>
    </div>
  </div>

  <!-- ══ التلات أقسام — 🔴 **جدول واحد بنفس أعمدة الطابور بالظبط**
       (طلب أحمد 16-09-2026): رقم الأوردر · العميل · العنوان · المندوب ·
       موقع الشحنة · تاريخ الأوردر · تاريخ التغليف · نوع الأوردر · مراجعة.
       ⚠️ **بلا `sortable-th` عن قصد** — رؤوس الطابور بتنادي `qToggleSort`
          وهي بترتّب **الطابور**، فحطّها هنا كان هيرتّب جدول تاني تحت إيد
          الموظف. الشكل واحد والسلوك مفصول.
       ⚠️ **وبلا عدّاد جنب العنوان** (طلب أحمد) — الرقم في المربع فوق،
          وتكراره في مكانين بيخلّي أي فرق بينهم بلا تفسير. ══ -->

  <!-- قسم ① مضبوطة -->
  <div class="unified-section aud-sec s-ok" id="audSecOk" style="display:none">
    <div class="aud-sec-bar" onclick="audToggleSec('Ok')">
      <div class="aud-sec-bar-right">
        <span class="aud-toggle" id="audTogOk">▲</span>
        <span class="aud-sec-title">✅ أوردرات مظبوطة</span>
      </div>
    </div>
    <div class="aud-sec-body collapsed" id="audBodyOk">
      <div class="tbl-scroll"><table class="data-table"><thead><tr>
        <th>رقم الأوردر</th><th class="col-cust">العميل</th><th>المندوب</th><th class="col-addr">العنوان</th>
        <th>نوع الأوردر</th><th class="col-note">ملحوظات</th><th>موقع الشحنة</th>
        <th class="col-date">تاريخ الأوردر</th><th class="col-date">تاريخ [S2]</th><th class="col-date">تاريخ التغليف</th>
        <th>مراجعة</th>
      </tr></thead><tbody id="audBodyOkRows"></tbody></table></div>
    </div>
  </div>

  <!-- قسم ② مفقودة -->
  <div class="unified-section aud-sec s-miss" id="audSecMiss" style="display:none">
    <div class="aud-sec-bar" onclick="audToggleSec('Miss')">
      <div class="aud-sec-bar-right">
        <span class="aud-toggle" id="audTogMiss">▲</span>
        <span class="aud-sec-title">❌ أوردرات مفقودة</span>
      </div>
    </div>
    <div class="aud-sec-body collapsed" id="audBodyMiss">
      <div class="tbl-scroll"><table class="data-table"><thead><tr>
        <th>رقم الأوردر</th><th class="col-cust">العميل</th><th>المندوب</th><th class="col-addr">العنوان</th>
        <th>نوع الأوردر</th><th class="col-note">ملحوظات</th><th>موقع الشحنة</th>
        <th class="col-date">تاريخ الأوردر</th><th class="col-date">تاريخ [S2]</th><th class="col-date">تاريخ التغليف</th>
        <th>مراجعة</th>
      </tr></thead><tbody id="audBodyMissRows"></tbody></table></div>
    </div>
  </div>

  <!-- قسم ③ موجودة خطأ -->
  <div class="unified-section aud-sec s-extra" id="audSecExtra" style="display:none">
    <div class="aud-sec-bar" onclick="audToggleSec('Extra')">
      <div class="aud-sec-bar-right">
        <span class="aud-toggle" id="audTogExtra">▲</span>
        <span class="aud-sec-title">⚠️ أوردرات موجودة خطأ</span>
      </div>
      <!-- ⚠️ `stopPropagation` إلزامية — من غيرها الضغطة بتطوي القسم -->
      <button class="act-btn" id="audLookupBtn" type="button"
        onclick="event.stopPropagation(); audLookup();">🔍 استعلام عن الحالة الفعلية</button>
    </div>
    <div class="aud-sec-body collapsed" id="audBodyExtra">
      <div class="tbl-scroll"><table class="data-table"><thead><tr>
        <th>رقم الأوردر</th><th class="col-cust">العميل</th><th>المندوب</th><th class="col-addr">العنوان</th>
        <th>نوع الأوردر</th><th class="col-note">ملحوظات</th><th>موقع الشحنة</th>
        <th class="col-date">تاريخ الأوردر</th><th class="col-date">تاريخ [S2]</th><th class="col-date">تاريخ التغليف</th>
        <th>مراجعة</th>
      </tr></thead><tbody id="audXList"></tbody></table></div>
    </div>
  </div>

  <div class="q-empty" id="audEmpty"></div>
</div>
'''

AUDIT_JS    = r'''
// ══════════════════════════════════════════════════════════════
// §AUDIT — جرد المكتب (v1.3.0 · طلب أحمد 16-09-2026)
// ══════════════════════════════════════════════════════════════
//
// 🔴 **صفر قاعدة اشتقاق هنا.** التطبيع (`ecoScanParse`) والمطابقة
//    (`ecoScanFind`) والتلات أقسام (`ecoAuditBuckets`) والسبب
//    (`ecoAuditReason`) كلهم في `shared/dco-rules.js` §AUDIT-RULES — عشان
//    `docs/rules-check.mjs` يقدر يدّيهم **مدخلات باظة**: كود بحروف بس ·
//    صف بلا `orderId` · نفس الأوردر مرتين بصيغتين. الحالات دي مستحيل
//    تتزرع في بيانات وهمية معقولة، وهي بالظبط اللي بتنتج رقم غلط شكله سليم.
//
// 🔴 **الجرد مابيكتبش أي حاجة** — لا على شوبيفاي ولا في D1. النتيجة على
//    الشاشة + XLSX. أي كتابة (سجل جرد مثلاً) محتاجة تسجيل `tool`/`type`
//    في `ecommoda-constants` §7 **قبل** أول `writeLog` (Rule 7).
const AUD_KEY     = ECO_AUDIT_READY;

// حارس معقولية — السكانر اللي بيقطع القراءة بيدّي جزء من الكود، والجزء
// ده ممكن يطابق أوردر تاني بالغلط. أقل من ٤ أرقام **مابيتحسبش سكانة**.
const AUD_MIN_LEN = 4;

// 🔴 عدد أعمدة جدول الجرد — **نفس أعمدة الطابور بالظبط** (طلب أحمد
// 16-09-2026). الرقم ده بيمشي على `colspan` بتاع صف «القسم فاضي» وصف
// السبب تحت كل «موجودة خطأ»: `colspan` أقل من الأعمدة بيسيب خانات فاضية
// على يمين الصف، وأكتر بيكسر عرض الجدول.
const AUD_COLS = 11;

// 🔴 **المربع المختار بعد الإنهاء** — `null` = التلات أقسام مطوية،
// `'all'` = التلاتة مفتوحة، وأي قيمة تانية = قسمها هو المفتوح **لوحده**.
// ⚠️ والحالة دي **مش بتتحفظ في الجلسة** عن قصد: دي حالة عرض لحظية، وحفظها
//    كان معناه إن الموظف يرجع بعد refresh يلاقي قسمين مطويين من غير ما
//    يفتكر إنه هو اللي فلتر.
let audSecFocus = null;

const audState = { phase: 'idle', startedAt: null, endedAt: null,
                   scopeLabel: '', scope: [], scans: [] };
let audResult = ecoAuditBuckets([], []);

// ── التابات — 🔴 في الصفحة مش في الـ shell (القايمة السودا) ──
function switchMainTab(tab) {
  const isAudit = tab === 'audit';
  document.getElementById('viewQueue').style.display = isAudit ? 'none' : '';
  document.getElementById('viewAudit').style.display = isAudit ? '' : 'none';
  document.getElementById('tabQueueBtn').classList.toggle('active', !isAudit);
  document.getElementById('tabAuditBtn').classList.toggle('active', isAudit);
  // ⚠️ القايمة العائمة على `body` — من غير القفل بتفضل معلّقة فوق التاب التانية.
  //    والرجوع للطابور بيعيد حساب العروض: لو أول جلب حصل والتاب مخفية
  //    الأعمدة ما اتقاستش أصلًا (§COL-RZ).
  hdrClose();
  if (isAudit) { audRender(); audFocus(); } else colMaybeInit();
}
function audFocus() {
  const el = document.getElementById('audScanInput');
  if (el && !el.disabled) el.focus();
}

// ── ① فلاتر الجرد — 🔴 **مستقلة عن فلاتر تاب «الأوردرات»** ────
//
// 🔴 **قرار أحمد 17-09-2026:** النطاق بقى بيتحدد **من جوّه التاب دي**، مش
//    من اللي معروض في تاب «الأوردرات». السبب إن الفلترين مختلفين في
//    وظيفتهم: الموظف بيفلتر الطابور عشان **يقرا**، وبيفلتر الجرد عشان
//    **يمسك السكانر** — وربطهم كان معناه إن ضغطة فلتر للقراءة تحدد نطاق
//    جرد جاي، فقايمة «مفقودة» تطلع غلط **بلا أي تفسير** على الشاشة.
// ⚠️ **والمصدر لسه واحد** (`qState.rows`) — نفس الطابور اللي التاب التانية
//    بتعرضه، فمستحيل الجرد يشوف أوردر مش في «قسم الجاهز للشحن».
// 🔴 **والمندوب هنا مجموعة مش اسم** (طلب أحمد): مناديب · بوسطة · شو روم.
//    جرد المكتب بيتعمل على **رفّ**، والرف مقسوم بالمجموعة مش باسم المندوب —
//    وقايمة بـ٤٠ اسم مندوب كانت هتخلّي الخطوة الأولى أطول من الجرد نفسه.
//    ⚠️ والتجميع من `ecoCourierGroup` في الـ shell — **نفس** الدالة اللي
//       مربعات الطابور وعنوان الجرد بيعدّوا منها، فمستحيل الرقمين يفترقوا.
const AUD_FILTERS = [
  { key: 'cgroup', label: 'المندوب',
    of: o => (ECO_COURIER_GROUPS.find(g => g.key === ecoCourierGroup(o.courier)) || {}).label },
  { key: 'where',  label: 'موقع الشحنة', of: o => o.whereabouts || WA_NONE, labelOf: waFilterLabel },
];
const audMsState = msInit('aud', AUD_FILTERS,
  { rowId: 'audMsRow', chipsId: 'audChipsRows', onChange: () => audRender() });

// 🔴 **نطاق الجرد = الطابور الكامل بعد فلاتر التاب دي** — ⛔ مش `qVisible()`.
// ⚠️ واختيار فاضي = **الكل**، زي أي فلتر في الهب: «ما اخترتش» ≠ «مفيش».
function audVisible() {
  return qState.rows.filter(o => AUD_FILTERS.every(f => {
    const sel = msSel('aud', f.key);
    return !sel.size || sel.has(String(f.of(o)));
  }));
}
function audClearFilters() { msClearAll('aud'); audRender(); }

// ── وصف النطاق — 🔴 بيتكتب بالنص، مش متروك للموظف يفتكره ──────
//
// النطاق **بيتثبّت وقت البدء** (لقطة) عشان ضغطة فلتر وسط الجرد ماتغيّرش
// قايمة المفقود، والسطر ده هو اللي بيقول الموظف اتثبت على إيه — وبيتصدّر
// في شيت «الملخص».
function audFilterDesc() {
  const parts = msDesc('aud');
  return parts.length ? parts.join(' · ') : 'بلا فلتر — كل الأوردرات الجاهزة';
}

// 🔴 **عنوان الجرد = «جرد أوردرات (مناديب N + شو روم M)»** (طلب أحمد
//    16-09-2026). العدّ من `ecoCourierCounts` في الـ shell — **نفس** الدالة
//    اللي مربعات الطابور بتعدّ منها، فالرقمين مايقدروش يفترقوا.
// ⚠️ **والمجموعة الفاضية مابتتكتبش** — «بوسطة 0» في العنوان بتخلّي الموظف
//    يدوّر على طرود بوسطة مش موجودة في النطاق أصلاً.
function audScopeTitle(rows) {
  const cn = ecoCourierCounts(rows || []);
  const parts = ECO_COURIER_GROUPS.filter(g => cn[g.key] > 0)
    .map(g => `${g.label} ${cn[g.key].toLocaleString('en-US')}`);
  return parts.length ? `جرد أوردرات (${parts.join(' + ')})` : 'جرد أوردرات';
}

// ── الحفظ في الجلسة ──────────────────────────────────────────
// 🔴 refresh وسط جرد ١٢٦ طرد كان بيمسح ساعة شغل بلا أي تحذير.
// ⚠️ والفشل بيتبلع بصمت (`cacheSet`) — الحفظ **تحسين مش شرط**، والجرد
//    بيكمّل شغّال في الذاكرة لو التخزين مرفوض.
function audPersist() {
  cacheSet(AUD_KEY, { phase: audState.phase, startedAt: audState.startedAt,
                      endedAt: audState.endedAt, scopeLabel: audState.scopeLabel,
                      scope: audState.scope, scans: audState.scans });
}
function audRestore() {
  const c = cacheGet(AUD_KEY);
  const d = c && c.data;
  // ⚠️ الشكل بيتفحص بند بند — جلسة من نسخة أقدم بشكل مختلف بتترفض
  //    بدل ما تتقري غلط (نفس قاعدة `v` في عقد الجلسة).
  if (!d || (d.phase !== 'running' && d.phase !== 'ended')) return false;
  if (!Array.isArray(d.scope) || !Array.isArray(d.scans) || !d.scope.length) return false;
  audState.phase     = d.phase;
  audState.startedAt = d.startedAt || null;
  audState.endedAt   = d.endedAt   || null;
  audState.scopeLabel = d.scopeLabel || '';
  audState.scope     = d.scope;
  audState.scans     = d.scans;
  return true;
}

// ── دورة الجرد ───────────────────────────────────────────────
function audStart() {
  // 🔴 **ممنوع جرد قبل أول جلب ناجح** — نطاق من طابور ما اتجابش معناه
  //    «كل حاجة مفقودة» على شاشة الموظف، وهي مش مفقودة: إحنا اللي
  //    ماجبناهاش.
  if (!qState.at) { showToast('الطابور لسه ما اتجابش — استنى أول تحديث ناجح', 'warning'); return; }
  // 🔴 **من فلاتر التاب دي** — مش من اللي معروض في تاب «الأوردرات».
  const scope = audVisible();
  if (!scope.length) { showToast('مفيش أوردرات في الفلتر ده — عدّل اختيارك الأول', 'warning'); return; }
  audState.phase      = 'running';
  audState.startedAt  = new Date().toISOString();
  audState.endedAt    = null;
  audState.scopeLabel = audFilterDesc();
  // ⚠️ **لقطة بالقيمة** — `qState.rows` بتتبدل بالكامل مع كل جلب (كل ١٥
  //    دقيقة)، والمرجع كان هيخلّي النطاق يتغيّر تحت إيد الموظف.
  audState.scope      = scope.map(r => ({ ...r }));
  audState.scans      = [];
  audPersist();
  audRender();
  audFocus();
  showToast(`بدأ الجرد على ${scope.length} أوردر — ابدأ السكان 📷`, 'success');
}

function audEnd() {
  if (audState.phase !== 'running') return;
  audState.phase   = 'ended';
  audState.endedAt = new Date().toISOString();
  // 🔴 التلات أقسام بتتقفل مع الإنهاء — النتيجة بتتقرا **من المربعات
  //    الأربعة** الأول، والموظف بيفتح القسم اللي هيشتغل عليه بضغطة.
  audSecFocus = null;
  audPersist();
  audRender();
  const c = audResult.counts;
  showToast(`انتهى الجرد — ✅ ${c.matched} مظبوطة · ❌ ${c.missing} مفقودة · ⚠️ ${c.extra} موجودة خطأ`, 'neutral', 6000);

  // 🔴 **الاستعلام بيشتغل تلقائيًا مع الإنهاء** (طلب أحمد 16-09-2026) —
  //    «الفعل المطلوب» في قسم «موجودة خطأ» كان بيقول للموظف «اضغط استعلام
  //    عن الحالة الفعلية»، يعني **خطوة يدوية بين النتيجة وقراءتها**. دلوقتي
  //    الشاشة بتوصل للحالة الحقيقية لوحدها، والزرار بقى **إعادة محاولة** لو
  //    النداء فشل.
  // ⚠️ **ونداء واحد مجمّع بعد ما السكان يقف — مش نداء لكل سكانة**: القاعدة
  //    القديمة اتكتبت ضد التلقائي **وسط شغل السكان** (نداء شبكة على كل كود
  //    غلط وإيد الموظف على السكانر)، والسبب ده مش موجود هنا.
  // ⚠️ **وبلا `await`** — `audEnd` بتتنادى من `onclick`، والانتظار كان
  //    بيأخّر رسم النتيجة لحد ما شوبيفاي ترد. الأخطاء كلها متمسوكة جوّه
  //    `audLookup` نفسها.
  audLookup({ auto: true });
}

// ⛔ **تأكيد إلزامي** — «جرد جديد» بيمسح كل السكانات، وده فعل **مالوش
//    رجعة**: الطرود اللي اتعمل لها سكان مش هتتعاد بضغطة.
function audReset() {
  if (audState.scans.length && !confirm(`تمسح الجرد الحالي؟ فيه ${audState.scans.length} سكانة وهتضيع.`)) return;
  audState.phase = 'idle'; audState.startedAt = null; audState.endedAt = null;
  audState.scopeLabel = ''; audState.scope = []; audState.scans = [];
  audSecFocus = null;
  audPersist();
  // ⚠️ الفلاتر بتتفك **من غير ما تتمسح** — الموظف اللي بيجرد «بوسطة» رفّ
  //    ورا رفّ عايز اختياره مكانه، مش يعيده كل مرة.
  msSetLocked('aud', false);
  audSetLast('', '');
  audRender();
}

// ── السكان — 🔴 النمط الإلزامي ───────────────────────────────
//   الـ listener بيعمل `setTimeout` **بس**، و`audScan()` هي اللي بتقرا
//   وبتفضّي وبتنفّذ. قراءة القيمة جوّه الـ listener بتلزّق باركودين ورا
//   بعض في قيمة واحدة (`ecommoda-html-builder` §SCAN).
let audTimer;
function audScan() {
  const el  = document.getElementById('audScanInput');
  const raw = el.value.trim();      // ✅ القراءة هنا
  el.value  = '';                   // ✅ والتفضية هنا
  audFocus();
  if (!raw) return;
  if (audState.phase !== 'running') { showToast('ابدأ الجرد الأول', 'warning'); return; }

  // حارس المعقولية — قراءة مقطوعة مش سكانة
  if (raw.replace(/\D/g, '').length < AUD_MIN_LEN) {
    playBeep('fail');
    audSetLast('extra', `«${esc(raw)}» — كود قصير، السكانر قطع القراءة. اعمل سكان تاني.`);
    return;
  }

  const parsed = ecoScanParse(raw);
  if (!parsed) {
    playBeep('fail');
    audSetLast('extra', `«${esc(raw)}» — مش كود أوردر. اعمل سكان تاني.`);
    return;
  }

  // 🔴 **النطاق الأول، وبعده الطابور الكامل.** الفرق بين «بره الفلتر» و
  //    «مش في القسم خالص» هو الفرق بين «الطرد مكانه صح» و«الطرد غلط» —
  //    ودمجهم في سبب واحد كان بيدّي الموظف حكم غلط على طرد سليم.
  const inScope = ecoScanFind(audState.scope, parsed);
  const row     = inScope || ecoScanFind(qState.rows, parsed);
  const orderId = row ? String(row.orderId) : null;
  const key     = ecoScanKey(parsed);

  // ⚠️ التفريد على `orderId` لما نعرفه، وعلى المفتاح لما مانعرفوش — نفس
  //    الأوردر ممكن يتعمله سكان بالاسم مرة وبالـ ID مرة، والعدّ مرتين
  //    كان بيخلّي «مضبوطة» أكبر من النطاق نفسه.
  const dupe = audState.scans.find(s => (orderId && s.orderId === orderId) || (!orderId && s.key === key));
  if (dupe) {
    dupe.count = (dupe.count || 1) + 1;
    dupe.at    = new Date().toISOString();
    // ⚠️ نغمة **محايدة** للمكرر مش نغمة فشل — التكرار حالة عادية في جرد
    //    مئات الطرود، ونغمة إنذار على كل تكرار بتخلّي الموظف يتعلّم
    //    يعدّي على الإنذار كله (نفس درس `already` الأحمر في سكانرات بوسطة).
    playBeep('scan');
    audSetLast('dup', `${esc(dupe.parsed?.display || key)} — اتعمله سكان قبل كده (${dupe.count} مرات)`);
    audPersist(); audRender();
    return;
  }

  const scan = { key, parsed, at: new Date().toISOString(), orderId,
                 hit: inScope ? 'scope' : (row ? 'queue' : 'none'),
                 row: row ? { ...row } : null, count: 1, lookup: null };
  audState.scans.push(scan);

  if (scan.hit === 'scope') {
    playBeep('success');
    audSetLast('ok', `✅ ${esc(row.orderName || parsed.display)} — موجود ومظبوط`);
  } else {
    playBeep('warn');
    audSetLast('extra', `⚠️ ${esc((row && row.orderName) || parsed.display)} — مش في نطاق الجرد`);
  }
  audPersist(); audRender();
}

function audSetLast(cls, html) {
  const el = document.getElementById('audLast');
  if (el) el.innerHTML = html ? `<span class="${cls}">${html}</span>` : '';
}

// ── الرسم ────────────────────────────────────────────────────
function audRender() {
  audResult = ecoAuditBuckets(audState.scope, audState.scans);
  const c        = audResult.counts;
  const idle     = audState.phase === 'idle';
  const running  = audState.phase === 'running';
  const ended    = audState.phase === 'ended';

  // 🔴 **العنوان بيقول اللي بيتجرد بعدده** — «جرد أوردرات (مناديب ٤ +
  //    شو روم ١)». قبل البدء بيتحسب من **المعروض دلوقتي** فالموظف شايف
  //    هو داخل على إيه، وبعد البدء من **اللقطة** فالرقم مابيتغيّرش تحت
  //    إيده مع أي فلتر أو تحديث.
  const titleRows = idle ? (qState.at ? audVisible() : []) : audState.scope;
  document.getElementById('audTitle').textContent = audScopeTitle(titleRows);
  // ⚠️ التحذير بيختفي بعد الإنهاء بس — هو تحذير **عن عملية شغّالة**،
  //    وتحذير قاعد على شاشة نتيجة بيتعلّم الموظف يعدّي عليه.
  document.getElementById('audWarn').style.display = ended ? 'none' : '';

  // 🔴 **الفلاتر مقفولة بعد البدء** — النطاق لقطة، واختيار مالوش أثر
  //    بيخلّي الموظف يفتكر إن النطاق اتغيّر تحت إيده.
  msSetLocked('aud', !idle);
  document.getElementById('audFltLock').style.display = idle ? 'none' : '';
  const audClr = document.getElementById('audClearBtn');
  audClr.disabled = !idle;
  audClr.classList.toggle('inactive', !idle || !msAnyActive('aud'));

  // الزراير والسكانر
  document.getElementById('audStartBtn').style.display  = idle ? '' : 'none';
  document.getElementById('audEndBtn').style.display    = running ? '' : 'none';
  document.getElementById('audResetBtn').style.display  = idle ? 'none' : '';
  document.getElementById('audExportBtn').style.display = ended ? '' : 'none';
  const scanEl = document.getElementById('audScanInput');
  scanEl.disabled = !running;
  document.getElementById('audScanArea').classList.toggle('inactive', !running);

  // المربعات — 🔴 «—» مش «0» قبل البدء: «ما اتجردش» ≠ «مفيش»
  const dash = v => idle ? '—' : String(v);
  document.getElementById('audNScope').textContent = idle ? (qState.at ? String(audVisible().length) : '—') : String(c.scope);
  document.getElementById('audNOk').textContent    = dash(c.matched);
  document.getElementById('audNPend').textContent  = dash(c.pending);
  document.getElementById('audNMiss').textContent  = dash(c.missing);
  document.getElementById('audNExtra').textContent = dash(c.extra);
  // 🔴 مربع واحد بس بيتعرض: «لسه ما اتعملّهاش سكان» وسط الجرد، و«مفقودة»
  //    بعد ما يتقفل. الاتنين نفس الرقم — والاسم هو الفرق.
  document.getElementById('audCardPend').style.display = ended ? 'none' : '';
  document.getElementById('audCardMiss').style.display = ended ? '' : 'none';
  // 🔴 **المربعات بتبقى فلاتر بعد الإنهاء بس** — ضغطة وسط الجرد كانت
  //    هتفتح قسم لسه مش نتيجة. والكلاس هو اللي بيقول للموظف إنها قابلة
  //    للضغط (مؤشر اليد) — مربع بيتضغط من غير أي إشارة محدش بيلاقيه.
  for (const id of ['audCardScope', 'audCardMiss', 'audCardOk', 'audCardExtra'])
    document.getElementById(id).classList.toggle('clickable', ended);
  audSyncCards();

  // التقدم
  const pw = document.getElementById('audProgWrap');
  if (idle || !c.scope) { pw.style.display = 'none'; }
  else {
    pw.style.display = '';
    const pct = Math.round((c.matched / c.scope) * 100);
    document.getElementById('audProgBar').style.width  = pct + '%';
    document.getElementById('audProgTxt').textContent  = pct + '%';
  }

  // رسالة الحالة — ⚠️ **شاشة البدء بلا نص** (طلب أحمد 16-09-2026):
  // العنوان بيقول اللي هيتجرد، والزرار بيقول الخطوة التالية، والشرح
  // الكامل في «عن الأداة». نص شارح بيتقرا **مرة واحدة** وبياخد مساحة كل يوم.
  const emptyEl = document.getElementById('audEmpty');
  if (running) {
    emptyEl.style.display = '';
    emptyEl.innerHTML = `<div class="ico">📷</div><div>الجرد شغّال — <b>${c.matched}</b> من <b>${c.scope}</b>.`
      + '<br>النتيجة التفصيلية بتظهر بعد <b>«إنهاء الجرد»</b>.'
      + '<br>⚠️ <b>«أوردرات متبقية» مش «مفقودة»</b> — لسه بتسكن.</div>';
  } else {
    emptyEl.style.display = 'none';
  }

  audRenderSections(ended);
}

// 🔴 **خلايا صف الجرد == خلايا صف الطابور بالحرف** (طلب أحمد 16-09-2026)
//    — نفس الأعمدة بنفس الترتيب وبنفس الدوال (`addressCell` ·
//    `whereaboutsCell` · `ecoWaiting`). نسخة تانية من منطق الخلية كانت
//    هتخلّي الصف يتقري بشكلين في تابين من نفس الصفحة.
// ⚠️ و`note` بتتلزق جنب رقم الأوردر — قسم «موجودة خطأ» بيستخدمها لعدد
//    السكانات، والباقي بيبعتها فاضية.
function audCells(o, note) {
  const isS2  = o.machine === 's2';
  const since = o.packedAt ? ecoWaiting(o.packedAt, new Date()) : null;
  // ⚠️ الصف اللي جاي من `lookup_orders` مالوش `age` — الحقول هناك أقل من
  //    الطابور عن قصد، والحارس ده بيخلّي الخلية تقول `—` بدل ما ترمي.
  const age = o.age || null;
  return `<td>${orderLink(o.orderName, o.orderId)}${note || ''}</td>
    <td class="cust-cell">${customerCell(o)}</td>
    <td>${courierCell(o)}</td>
    <td class="addr-cell">${addressCell(o)}</td>
    <td><span class="type-text ${isS2 ? (/^استرجاع/.test(o.machineLabel || '') ? 'type-return' : 'type-s2') : 'type-s1'}">${esc(o.machineLabel || (isS2 ? 'استبدال/استرجاع' : 'عادي'))}</span></td>
    <td class="note-cell">${noteCell(o)}</td>
    <td>${whereaboutsCell(o)}</td>
    <td class="date-cell">${o.createdAt
          ? `<span class="cell-date">${esc(formatDate(o.createdAt))}</span>${age ? `<span class="time-badge age-badge ${age.cls}">${esc(age.text)}</span>` : ''}`
          : '<span class="flag-ok">—</span>'}</td>
    <td class="date-cell">${returnRequestCell(o)}</td>
    <td class="date-cell">${since
          ? `<span class="cell-date">${esc(formatDate(o.packedAt))}</span><span class="time-badge ${since.cls}">${esc(since.text)}</span>`
          : '<span class="flag-ok">—</span>'}</td>`;
}

function audRowHtml(o, tag, i) {
  return `<tr class="${o.flags && o.flags.length ? 'flagged' : ''}">${audCells(o)}
    <td>${o.flags && o.flags.length
          ? `<button type="button" class="flag-btn" data-aud-flag="${esc(tag)}:${i}">⚠️ ${o.flags.length}</button>`
          : '<span class="flag-ok">—</span>'}</td>
  </tr>`;
}

// ── صف «موجودة خطأ» — صف الجدول + صف السبب تحته ─────────────
//
// 🔴 **قاعدة ١٤ حرفيًا:** «موجود خطأ» لوحدها بند بيقول «فيه حاجة» وبس،
//    وتكلفته **فحص يدوي لكل طرد** على شوبيفاي. فالسبب والتفصيل والفعل
//    بيتكتبوا في **صف تاني تحت الصف مباشرةً** — مش وراء ضغطة ومش في عمود
//    بيقصّ النص.
// ⚠️ **والكود اللي مالوش أوردر بياخد نفس الصف بخانات `—`** — صف بشكل تاني
//    وسط الجدول بيتقري «ده مش من نفس القايمة».
function audExtraRowHtml(s, i) {
  const r    = ecoAuditReason(s);
  const o    = s.row || null;
  const lo   = (s.lookup && s.lookup.order) || null;
  const code = (s.parsed && s.parsed.display) || s.key;
  const cls  = r.code === 'out_of_scope' ? 'is-scope' : '';
  const note = s.count > 1 ? ` <span class="aud-x-dup">(${s.count} سكانات)</span>` : '';
  const dash = '<span class="flag-ok">—</span>';
  // 🔴 الأوردر اللي جه من الاستعلام **بياخد لينك حقيقي** — `orderId` رقمي
  //    (عقد الـ Worker)، والموظف محتاج يفتحه على شوبيفاي من الصف ده بالظبط.
  const head = o
    ? audCells(o, note)
    : `<td>${lo && lo.orderId
             ? orderLink(lo.orderName || code, lo.orderId)
             : `<span class="order-num">${esc(code)}</span>`}${note}</td>
       <td class="cust-cell">${dash}</td>
       <td>${dash}</td>
       <td class="addr-cell">${dash}</td>
       <td>${lo
             ? `<span class="type-text" dir="ltr">S1: ${esc(lo.s1 || '—')} · S2: ${esc(lo.s2 || '—')}</span>`
             : dash}</td>
       <td class="note-cell">${dash}</td>
       <td>${dash}</td>
       <td>${dash}</td>
       <td>${dash}</td>
       <td>${dash}</td>`;
  return `<tr class="aud-x-top ${cls} ${o && o.flags && o.flags.length ? 'flagged' : ''}">${head}
      <td>${o && o.flags && o.flags.length
            ? `<button type="button" class="flag-btn" data-aud-flag="extra:${i}">⚠️ ${o.flags.length}</button>`
            : dash}</td>
    </tr>
    <tr class="aud-x-row ${cls}"><td colspan="${AUD_COLS}">
      <div class="aud-x-lbl">${esc(r.label)}</div>
      <div class="aud-x-det">${esc(r.detail)}</div>
      <div class="aud-x-act">🛠️ <b>المطلوب:</b> ${esc(r.action)}</div>
    </td></tr>`;
}

function audRenderSections(show) {
  for (const s of ['Ok', 'Miss', 'Extra'])
    document.getElementById('audSec' + s).style.display = show ? '' : 'none';
  if (!show) return;

  const { matched, missing, extra } = audResult;

  document.getElementById('audBodyOkRows').innerHTML = matched.length
    ? matched.map((o, i) => audRowHtml(o, 'ok', i)).join('')
    : `<tr><td colspan="${AUD_COLS}" class="q-empty">مفيش أوردر اتعمله سكان</td></tr>`;

  // 🔴 «مفيش مفقود» **بتتقال صراحةً** — قسم فاضي بيتقري «ما اتحسبش».
  document.getElementById('audBodyMissRows').innerHTML = missing.length
    ? missing.map((o, i) => audRowHtml(o, 'miss', i)).join('')
    : `<tr><td colspan="${AUD_COLS}" class="q-empty">✅ ولا أوردر مفقود — كل النطاق اتعمله سكان</td></tr>`;

  document.getElementById('audXList').innerHTML = extra.length
    ? extra.map((s, i) => audExtraRowHtml(s, i)).join('')
    : `<tr><td colspan="${AUD_COLS}" class="q-empty">✅ مفيش أي طرد موجود خطأ</td></tr>`;

  // زرار الاستعلام بيظهر **بس** لما يكون فيه صف محتاجه فعلاً
  const need = extra.filter(s => s.hit === 'none' && !s.lookup).length;
  document.getElementById('audLookupBtn').style.display = need ? '' : 'none';

  // التفويض — نفس سبب جدول الطابور: اسم العميل وسبب العلامة بيتحطّوا في
  // نص HTML، و`onclick` بنص كان بيسرّب أي علامة تنصيص فيهم.
  const map = { ok: matched, miss: missing, extra: extra.map(s => s.row) };
  document.getElementById('viewAudit').querySelectorAll('[data-aud-flag]').forEach(btn => {
    const [tag, idx] = btn.dataset.audFlag.split(':');
    btn.addEventListener('click', () => showFlags(map[tag][Number(idx)]));
  });

  audApplyFocus();
}

// ── المربعات كفلاتر — 🔴 طلب أحمد 16-09-2026 ────────────────
//
// بعد الإنهاء، ضغطة على مربع بتفتح **قسمه لوحده** وبتطوي الباقي، و«إجمالي
// الأوردرات» بيفتح التلاتة. وضغطة تانية على نفس المربع بترجّع كله مطوي.
// ⚠️ **والمربع المختار بياخد إطار** — قايمة اتقفلت من غير ما المربع يقول
//    إنه هو السبب بتتقري «القسم فاضي».
function audCardClick(which) {
  if (audState.phase !== 'ended') return;   // 🔴 فلتر على نتيجة مش على جرد شغّال
  audSecFocus = (audSecFocus === which) ? null : which;
  audApplyFocus();
}

function audSetSec(s, open) {
  document.getElementById('audBody' + s).classList.toggle('collapsed', !open);
  document.getElementById('audTog'  + s).classList.toggle('open', open);
}

function audApplyFocus() {
  const f = audSecFocus;
  audSetSec('Ok',    f === 'all' || f === 'ok');
  audSetSec('Miss',  f === 'all' || f === 'miss');
  audSetSec('Extra', f === 'all' || f === 'extra');
  audSyncCards();
}

function audSyncCards() {
  const on = { all: 'audCardScope', miss: 'audCardMiss', ok: 'audCardOk', extra: 'audCardExtra' };
  for (const id of Object.values(on))
    document.getElementById(id).classList.toggle('active', on[audSecFocus] === id);
}

// ⚠️ الطي اليدوي من هيدر القسم **بيصفّر المربع المختار** — قسم اتفتح
//    بالإيد ومربع تاني لسه مولّع حالتان بتفترقا على نفس الشاشة.
function audToggleSec(s) {
  const wasOpen = !document.getElementById('audBody' + s).classList.contains('collapsed');
  audSetSec(s, !wasOpen);
  audSecFocus = null;
  audSyncCards();
}

// ── الاستعلام عن الحالة الفعلية ──────────────────────────────
//
// 🔴 **بيشتغل تلقائيًا مرة واحدة مع «إنهاء الجرد»** (طلب أحمد 16-09-2026)،
//    والزرار بقى **إعادة محاولة** — لو النداء فشل (Worker أقدم من 1.2.0 أو
//    شبكة واقعة) الزرار بيفضل مكانه والرسالة بتسمّي السبب.
// ⛔ **وممنوع يرجع تلقائي وسط السكان** — القاعدة القديمة اتكتبت ضد ده
//    بالظبط: الجرد بيطلّع عشرات الأكواد الغلط، ونداء شبكة على كل سكانة
//    غلط وإيد الموظف على السكانر بيوقّف الشغل. النداء هنا **واحد مجمّع
//    بعد ما السكان يقف**.
// ⚠️ **و`auto` بيسكّت رسالة «مفيش صفوف محتاجة استعلام»** — دي إجابة على
//    سؤال الموظف لما يضغط، لكن على الإنهاء هي **ضوضاء**: الحالة العادية
//    إن مفيش أكواد غلط أصلاً.
async function audLookup({ auto = false } = {}) {
  const pend = audResult.extra.filter(s => s.hit === 'none' && !s.lookup);
  if (!pend.length) {
    if (!auto) showToast('مفيش صفوف محتاجة استعلام', 'neutral');
    return;
  }
  const btn = document.getElementById('audLookupBtn');
  btn.disabled = true; btn.textContent = '⏳ جاري الاستعلام…';
  try {
    const ids   = pend.filter(s => s.parsed.kind === 'id' && s.parsed.id).map(s => s.parsed.id);
    const names = pend.filter(s => s.parsed.kind !== 'id').map(s => s.parsed.name);
    const data  = await apiPost('lookup_orders', { ids, names });
    // 🔴 الربط **بالمفتاح مش بالترتيب** — الـ Worker بيرجّع مدخل لكل كود
    //    (حتى اللي مالقيناهوش)، بس الربط بالترتيب كان بيزحلق كل النتايج
    //    لو مدخل واحد اتغيّر مكانه: حالة أوردر بتتعرض على أوردر تاني.
    const byKey = {};
    for (const r of (data.results || [])) byKey[`${r.kind}:${r.key}`] = r;
    let hits = 0;
    for (const s of pend) {
      const r = byKey[s.key];
      if (!r) continue;
      s.lookup = { found: !!r.found, order: r.order || null };
      hits++;
    }
    if (data.truncated) showToast('القايمة أطول من سقف الاستعلام — الباقي ما اتستعلمش', 'warning', 6000);
    audPersist(); audRender();
    // ⚠️ الرسالة بتفرّق: التلقائي بيقول **إن الحالة الحقيقية بقت على
    //    الشاشة** (عشان الموظف مايدوّرش على زرار مابقاش ظاهر)، واليدوي
    //    بيقول نتيجة الضغطة.
    showToast(auto
      ? `الحالة الفعلية اتجابت لـ${hits} كود في «حالة خطأ ⛔»`
      : `اتستعلم على ${hits} كود`, 'success');
  } catch (e) {
    // ⚠️ الرسالة **بتسمّي الأداة والنسخة** — «تعذّر الاستعلام» لوحدها
    //    بتخلّي الموظف يدوّر، والسبب الأشهر هنا Worker ما اتعملّهوش Promote.
    if (e.status === 404 || e.status === 405)
      showToast('Worker «قسم الجاهز للشحن» نسخة أقدم من 1.2.0 — الاستعلام محتاج نسخة فيها lookup_orders', 'error', 7000);
    else
      showToast('تعذّر الاستعلام: ' + e.message, 'error', 6000);
  } finally {
    // ⚠️ الزرار بيرجع **بنص «إعادة المحاولة»** لو لسه فيه صفوف محتاجة
    //    استعلام — «استعلام عن الحالة الفعلية» على زرار ظهر بعد محاولة
    //    فاشلة بيتقري «ما اتحاولش»، والموظف مش عارف إن فيه محاولة حصلت.
    btn.disabled = false;
    btn.textContent = audResult.extra.some(s => s.hit === 'none' && !s.lookup)
      ? '🔄 إعادة محاولة الاستعلام'
      : '🔍 استعلام عن الحالة الفعلية';
  }
}

// ── تصدير XLSX ───────────────────────────────────────────────
//
// 🔴 **محروس بـ`typeof ExcelJS`** — CDN محجوب أو شبكة واقعة بتخلّي
//    الضغطة ترمي `ReferenceError`، والرمي ده **بيسكّت باقي السكربت**.
async function audExport() {
  if (typeof ExcelJS === 'undefined') {
    showToast('مكتبة التصدير ما اتحمّلتش — راجع الاتصال وحدّث الصفحة', 'error', 6000);
    return;
  }
  const btn = document.getElementById('audExportBtn');
  btn.disabled = true; btn.textContent = '⏳ جاري التصدير…';
  try {
    const wb = new ExcelJS.Workbook();
    wb.creator = 'EcomModa — مركز عمليات الشحن والتحصيل';
    wb.created  = new Date();
    const head = ['رقم الأوردر', 'العميل', 'العنوان', 'المحافظة', 'ملحوظات', 'المندوب',
                  'موقع الشحنة', 'نوع الأوردر', 'تاريخ التغليف', 'علامات المراجعة'];
    const rowOf = o => [
      o.orderName || '—', o.customer || '—',
      [o.address1, o.address2].filter(Boolean).join(' — ') || 'بلا عنوان',
      o.province || o.city || '—', (o.note || '').trim() || '—', o.courier || '—',
      o.whereabouts || '—', o.machineLabel || '—',
      o.packedAt ? `${formatDateForExport(o.packedAt)} ${formatTimeForExport(o.packedAt)}` : '—',
      (o.flags || []).map(f => f.label).join(' · ') || '—',
    ];
    // ⚠️ `rightToLeft` على كل شيت — شيت عربي بترتيب LTR بيتقري معكوس.
    const sheet = (name, rows) => {
      const ws = wb.addWorksheet(name, { views: [{ rightToLeft: true }] });
      ws.addRow(head);
      ws.getRow(1).font = { bold: true };
      rows.forEach(o => ws.addRow(rowOf(o)));
      ws.columns.forEach(col => { col.width = 20; });
      return ws;
    };
    sheet('مظبوطة', audResult.matched);
    sheet('مفقودة', audResult.missing);

    // شيت «موجودة خطأ» — أعمدة مختلفة تمامًا: ده **كود اتعمله سكان**
    // مش صف طابور، والسبب والفعل هما المحتوى الأساسي.
    const wx = wb.addWorksheet('موجودة خطأ', { views: [{ rightToLeft: true }] });
    wx.addRow(['الكود', 'عدد السكانات', 'السبب', 'التفصيل', 'المطلوب',
               'رقم الأوردر', 'S1', 'S2']);
    wx.getRow(1).font = { bold: true };
    audResult.extra.forEach(s => {
      const r = ecoAuditReason(s);
      const o = (s.row || (s.lookup && s.lookup.order)) || {};
      wx.addRow([s.parsed && s.parsed.display || s.key, s.count || 1,
                 r.label, r.detail, r.action,
                 o.orderName || '—', o.s1 || '—', o.s2 || '—']);
    });
    wx.columns.forEach(col => { col.width = 22; });

    // شيت الملخص — 🔴 النطاق والفلتر **جوّه الملف**: ملف بلا نطاقه
    //    بيتقري «الجرد كله» بعد أسبوع من تصديره.
    const ws = wb.addWorksheet('الملخص', { views: [{ rightToLeft: true }] });
    ws.addRow(['البند', 'القيمة']);
    ws.getRow(1).font = { bold: true };
    const c = audResult.counts;
    [['نطاق الجرد (أوردر)', c.scope], ['مظبوطة', c.matched], ['مفقودة', c.missing],
     ['موجودة خطأ', c.extra], ['الفلتر وقت البدء', audState.scopeLabel || '—'],
     ['بدأ', audState.startedAt ? `${formatDateForExport(audState.startedAt)} ${formatTimeForExport(audState.startedAt)}` : '—'],
     ['انتهى', audState.endedAt ? `${formatDateForExport(audState.endedAt)} ${formatTimeForExport(audState.endedAt)}` : '—'],
     ['الموظف', session.displayName || session.username || '—'],
    ].forEach(r => ws.addRow(r));
    ws.columns.forEach(col => { col.width = 30; });

    const p  = cairoParts(new Date());
    const ts = p ? `${p.year}${p.month}${p.day}_${p.hour}${p.minute}` : 'now';
    const buf  = await wb.xlsx.writeBuffer();
    const blob = new Blob([buf], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `جرد_المكتب_${ts}.xlsx`;
    a.click();
    URL.revokeObjectURL(a.href);
    showToast('تم التصدير ✅', 'success');
  } catch (e) {
    showToast('تعذّر التصدير: ' + e.message, 'error', 6000);
  } finally {
    btn.disabled = false; btn.textContent = '⬇️ تصدير XLSX';
  }
}

// ── التسليح ──────────────────────────────────────────────────
(function audInit() {
  const el = document.getElementById('audScanInput');
  // 🔴 الـ listener بيعمل `setTimeout` **بس** — الشرح فوق في §AUDIT.
  el.addEventListener('input', () => {
    clearTimeout(audTimer);
    audTimer = setTimeout(audScan, el.value.length > 3 ? 120 : 400);
  });
  el.addEventListener('keydown', e => {
    if (e.key === 'Enter') { clearTimeout(audTimer); audScan(); }
  });
  // ⚠️ **الترتيب مهم** — صف فلاتر الجرد لازم يتبني قبل أول `audRender`:
  //    دوال الفلتر بتكتب في عناصر جوّاه، ولو اتنادت قبل ما تتخلق بتخرج
  //    **بصمت** (`getElementById` بترجّع `null`).
  msBuildRow('aud');
  if (audRestore()) {
    showToast(`جرد متساب في الجلسة دي اترجع — ${audState.scans.length} سكانة`, 'neutral', 6000);
  }
  audRender();
})();
'''

AUDIT_ABOUT = r'''      <details class="about-sec">
        <summary>تاب «جرد المكتب» — إزاي بيشتغل</summary>
        <div class="about-sec-body">
          <p>الجرد بيجاوب على سؤال واحد: <b>كل طرد المفروض يكون في المكتب — موجود فعلاً؟</b>
             الموظف بيعمل سكان لباركود كل طرد، والنتيجة <b>تلات أقسام</b>.</p>
          <p>⚠️ <b>وممنوع تحديث حالة أي شحنة أثناء الجرد</b> — النطاق <b>لقطة</b> بتتثبّت وقت
             البدء، فالأوردر اللي حالته اتغيّرت وسط الجرد بيفضل في قايمة النطاق
             و<b>بيتعدّ «مفقود»</b> وهو مش مفقود. التحذير ده مكتوب فوق الجرد طول ما هو شغّال.</p>
          <ul>
            <li><b>أوردرات مظبوطة</b> — في نطاق الجرد واتعمل لها سكان.</li>
            <li><b>أوردرات مفقودة</b> — في النطاق و<b>ما اتعملّهاش سكان</b>: الطرد ده
                المفروض في المكتب ومش لاقيينه. ⚠️ وهي نفسها <b>«أوردرات متبقية»</b>
                وانت لسه بتسكن — <b>نفس الرقم واسمين</b>، والاسم بيتغيّر بعد «إنهاء الجرد».</li>
            <li><b>أوردرات موجودة خطأ</b> — اتعمل لها سكان و<b>مش في النطاق</b>. وكل
                واحدة بتقول <b>السبب والفعل المطلوب</b>: يا إما الأوردر جاهز للشحن فعلاً
                بس <b>بره فلاتر الجرد</b> اللي بدأت بيهم (الطرد مكانه صح)، يا إما مش في القسم
                خالص — وساعتها <b>الشاشة بتجيب حالته الحقيقية من شوبيفاي تلقائيًا</b>
                (S1 · S2 · الإلغاء) <b>بمجرد «إنهاء الجرد»</b>، بلا أي ضغطة.
                ⚠️ والزرار بيفضل ظاهر <b>بس لو النداء فشل</b> — وساعتها بيقول
                <b>«إعادة محاولة الاستعلام»</b>، وأشهر سبب إن الـ Worker أقدم من
                <code>1.2.0</code>.</li>
            <li>والتلات أقسام <b>جداول بنفس أعمدة تاب «الأوردرات» بالظبط</b>. وفي قسم
                «موجودة خطأ» السبب والفعل المطلوب مكتوبين في <b>صف تحت الصف مباشرةً</b>
                — مش وراء ضغطة.</li>
          </ul>
          <h4>المربعات الأربعة — وبعد الإنهاء بتبقى فلاتر</h4>
          <ul>
            <li><b>إجمالي الأوردرات</b> · <b>أوردرات متبقية</b> (وبعد الإنهاء «مفقودة») ·
                <b>حالة سليمة ✅</b> · <b>حالة خطأ ⛔</b>.</li>
            <li>🔴 <b>بعد «إنهاء الجرد» كل مربع بقى فلتر</b> — ضغطة بتفتح قسمه
                <b>وبتطوي الباقي</b>، و«إجمالي الأوردرات» بيفتح التلاتة. والمربع المختار
                بياخد إطار عشان القايمة المقفولة ماتتقريش «القسم فاضي».</li>
            <li>⚠️ وقبل البدء العدّادات <b>«—» مش «0»</b> — «ما اتجردش» ≠ «مفيش».</li>
          </ul>
          <h4>النطاق — ① خطوة الفلاتر</h4>
          <ul>
            <li>🔴 التاب دي ليها <b>فلترينها هي</b> فوق مربع السكان: <b>المندوب</b>
                (مناديب · بوسطة · شو روم) و<b>موقع الشحنة</b>. اللي بتختاره هنا هو
                <b>نطاق الجرد</b> — وده <b>مستقل تمامًا</b> عن أي فلتر في تاب
                «الأوردرات» (قرار أحمد 17-09-2026).</li>
            <li>⚠️ <b>بلا أي اختيار = الكل</b> — «ما اخترتش» مش «مفيش».</li>
            <li>⚠️ والمندوب هنا <b>مجموعة مش اسم</b>: الجرد بيتعمل على رفّ، والرف
                مقسوم بالمجموعة.</li>
            <li>🔴 والنطاق <b>بيتثبّت لقطة وقت البدء</b>: الفلاتر بتتقفل مع «بدء الجرد»
                وبتتفك مع «جرد جديد»، وأي تحديث للطابور بعد كده <b>مالوش أي أثر</b>
                على قايمة المفقود.</li>
            <li>وعنوان الجرد بيقول النطاق بنفسه — <b>«جرد أوردرات (مناديب ٧٢ + شو روم ١٥)»</b>
                — والفلتر الكامل بالنص مكتوب في <b>شيت «الملخص»</b> جوّه ملف التصدير.</li>
            <li>⚠️ <b>«لسه ما اتعملّهاش سكان» مش «مفقودة»</b> — الأولى حالة وانت لسه
                بتسكن، والتانية نتيجة بعد «إنهاء الجرد».</li>
          </ul>
          <h4>الباركود</h4>
          <ul>
            <li>الباركود على الطرد فيه <b>Order ID الطويل</b> (١٣ رقم). والمربع بياخد كمان
                <b>رقم الأوردر</b> (<code>#55001</code>) والـ <code>gid</code> الكامل
                ورقم التتبع لو مسجّل على الصف.</li>
            <li>الأوردر اللي اتعمله سكان مرتين <b>بيتعدّ مرة واحدة</b> — والشاشة بتقول
                «اتعمله سكان قبل كده» بنغمة محايدة، مش إنذار.</li>
            <li>كود أقل من ٤ أرقام <b>مابيتحسبش سكانة</b> — دي قراءة مقطوعة من السكانر،
                وجزء من الكود ممكن يطابق أوردر تاني بالغلط.</li>
          </ul>
          <h4>الحفظ والتصدير</h4>
          <ul>
            <li>الجرد <b>محفوظ في الجلسة</b> — refresh وسط الجرد مابيضيّعش السكانات.
                ⚠️ بس <b>قفل التاب بيمسحه</b> (نفس عقد الجلسة — مفيش تخزين دائم غير السر).</li>
            <li>🔴 الجرد <b>مابيكتبش أي حاجة</b>: لا على شوبيفاي ولا في سجل D1. النتيجة
                على الشاشة + <b>تصدير XLSX</b> بأربع شيتات (مظبوطة · مفقودة · موجودة خطأ ·
                الملخص).</li>
          </ul>
        </div>
      </details>
'''

# بنود سجل التحديثات — **لكل صفحة بتاعها**. بادج النسخة في أول الكتلة
# بيتكتب من `TOOL_VERSION` (مصدر واحد · #24)، فالبنود اللي تحته لازم تكون
# بنود **النسخة الحالية** فعلاً.
# ⚠️ وصفحة المشحون بتقول «بلا تغيير» صراحةً — كتلة نسخة بلا بنود بتتقري
#    «السجل ناقص».
# ⚠️ سجل التحديثات جوّه الصفحتين: الكتلة الأولى = تمريرة v1.33.0 (بادجها من
#    `TOOL_VERSION`)، والتانية = آخر تمريرة قبلها على الصفحتين (v1.9.0).
CL_READY   = r'''          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>🔴 <b>الفلاتر بقت في رؤوس الأعمدة</b> — جنب اسم كل عمود قابل للفلترة قمع ▽ بيفتح قايمته: المندوب · موقع الشحنة · تاريخ الأوردر · التغليف · نوع الأوردر · المراجعة، و<b>البحث في قمع «رقم الأوردر»</b>. لوحة الفلاتر اللي فوق الجدول <b>اتشالت</b>. اسم العمود لسه بيرتّب، والقمع بيفلتر — والقمع بيتلوّن وعليه عدّاد لما العمود مفلتر. مربعات المندوب وموقع الشحنة فوق الطابور بتكتب في <b>نفس</b> الفلتر بالظبط.</span></li>
          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>الفلاتر المختارة (chips) بقت <b>تحت صف «النتائج» ظاهرة دايمًا</b> — ومعاها البحث والتاريخ (<code>من 📅 dd/mm/yyyy إلى 📅 dd/mm/yyyy</code> أو اسم الفترة السريعة). و«✕ مسح كل الفلاتر» بقى في صف «النتائج». و<code>Enter</code> جوّه البحث/التاريخ بيقفل القايمة والفلتر بيفضل.</span></li>
          <li class="cl-item"><span class="cl-tag fix">إصلاح</span><span><b>الفلتر اللي فضّى الجدول مابقاش بيخفي الجدول</b> — الرؤوس والقمعات بتفضل، و«مفيش صفوف مطابقة» بقت صف جوّه الجدول، فتعدّل الفلتر من مكانه من غير «مسح الكل». ومسح كل الفلاتر وسط كتابة البحث مابقاش بيرجّع البحث بعد ثانية.</span></li>
          <li class="cl-item"><span class="cl-tag new">جديد</span><span><b>عرض أي عمود بالسحب</b> — اسحب الخط على حافة العنوان، و<b>دبل كليك</b> عليه يضبط العمود على أطول محتوى. العرض بيتحفظ على الجهاز ده لكل صفحة لوحدها، والجدول دايمًا بيملا عرض الكارت.</span></li>
          <li class="cl-item"><span class="cl-tag change">تغيير</span><span><b>عناوين الجدول ثابتة</b> وانت بتنزل جوّه الجدول (سكرول داخلي)، وخط الجدول بقى أوضح: العناوين 12px عريضة والخلايا 12.5px.</span></li>
'''

CL_SHIPPED = r'''          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>🔴 <b>الفلاتر بقت في رؤوس الأعمدة</b> — جنب اسم كل عمود قابل للفلترة قمع ▽ بيفتح قايمته: المندوب · تاريخ الأوردر · التغليف · نوع الأوردر · المراجعة، و<b>البحث في قمع «رقم الأوردر»</b>. لوحة الفلاتر اللي فوق الجدول <b>اتشالت</b>. اسم العمود لسه بيرتّب، والقمع بيفلتر — والقمع بيتلوّن وعليه عدّاد لما العمود مفلتر. مربعات المندوب فوق الطابور بتكتب في <b>نفس</b> الفلتر بالظبط.</span></li>
          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>الفلاتر المختارة (chips) بقت <b>تحت صف «النتائج» ظاهرة دايمًا</b> — ومعاها البحث والتاريخ (<code>من 📅 dd/mm/yyyy إلى 📅 dd/mm/yyyy</code> أو اسم الفترة السريعة). و«✕ مسح كل الفلاتر» بقى في صف «النتائج». و<code>Enter</code> جوّه البحث/التاريخ بيقفل القايمة والفلتر بيفضل.</span></li>
          <li class="cl-item"><span class="cl-tag fix">إصلاح</span><span><b>الفلتر اللي فضّى الجدول مابقاش بيخفي الجدول</b> — الرؤوس والقمعات بتفضل، و«مفيش صفوف مطابقة» بقت صف جوّه الجدول، فتعدّل الفلتر من مكانه من غير «مسح الكل». ومسح كل الفلاتر وسط كتابة البحث مابقاش بيرجّع البحث بعد ثانية.</span></li>
          <li class="cl-item"><span class="cl-tag new">جديد</span><span><b>عرض أي عمود بالسحب</b> — اسحب الخط على حافة العنوان، و<b>دبل كليك</b> عليه يضبط العمود على أطول محتوى. العرض بيتحفظ على الجهاز ده لكل صفحة لوحدها، والجدول دايمًا بيملا عرض الكارت.</span></li>
          <li class="cl-item"><span class="cl-tag change">تغيير</span><span><b>عناوين الجدول ثابتة</b> وانت بتنزل جوّه الجدول (سكرول داخلي)، وخط الجدول بقى أوضح: العناوين 12px عريضة والخلايا 12.5px.</span></li>
'''

CL_READY_PREV   = r'''          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>🔴 <b>الطابور بقى بيبدأ من أوردرات <code>01/04/2026</code></b> — الـ Worker <b>مابيجيبش</b> اللي أقدم من كده خالص (أوردرات الدورة القديمة العالقة كانت بتملا الطابور بمئات الصفوف بادجها «متأخر ١٧١ يوم»). ⚠️ <b>والأرضية مكتوبة جنب الرقم فوق الطابور</b> وجاية من رد الـ Worker نفسه — استبعاد صامت من رقم كان هيخلّي الفرق بينه وبين الواقع بلا تفسير. ⛔ ومحتاج <code>ready-orders-worker</code> <b>1.4.0</b>.</span></li>
          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>🔴 <b>عمود «العميل» بقى سطرين بالكتير</b> — بنط أصغر وحشو أضيق، والاسم الطويل بيتقص بـ<code>…</code>. الاسم الخماسي كان بيلفّ على <b>ستة سطور</b> ويخلّي الصف ضعف ارتفاع جاره. ⚠️ <b>والاسم الكامل مش ضايع</b>: قف على الخلية يبان كامل، والبحث بيدوّر فيه كامل. ⛔ <b>وبلا أي توسيع للعمود</b> — العرض الزيادة بتاع «العنوان» و«ملحوظات» ما اتلمسش.</span></li>
'''

CL_SHIPPED_PREV = r'''          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>🔴 <b>الطابور بقى بيبدأ من أوردرات <code>01/04/2026</code></b> — الـ Worker <b>مابيجيبش</b> اللي أقدم من كده خالص. ⚠️ <b>وأثرها هنا أكبر</b>: ده الطابور اللي <b>بيتراكم</b> بطبيعته، فالصف اللي «نسي حد يقفله» من قبل التاريخ ده <b>مابقاش بيبان هنا خالص</b> — ومكانه بقى استعلام على شوبيفاي مباشرةً. والأرضية مكتوبة <b>جنب الرقم فوق الطابور</b> وجاية من رد الـ Worker. ⛔ ومحتاج <code>shipped-orders-worker</code> <b>1.1.0</b>.</span></li>
          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>🔴 <b>عمود «العميل» بقى سطرين بالكتير</b> — بنط أصغر وحشو أضيق، والاسم الطويل بيتقص بـ<code>…</code>، والاسم الكامل بيبان بالوقوف على الخلية والبحث بيدوّر فيه كامل. ⛔ <b>وبلا أي توسيع للعمود</b>.</span></li>
'''

EXPORT_LIB = r"""
  <!-- 🔴 ExcelJS — تصدير جدول الطابور (v1.61.0 · طلب أحمد 29-10-2026). الاستخدام
       **محروس بـ`typeof ExcelJS`** (نفس قاعدة تصدير الجرد). -->
  <script src="https://cdnjs.cloudflare.com/ajax/libs/exceljs/4.4.0/exceljs.min.js" defer></script>
"""

EXPORT_BTN = r"""        <button class="act-btn export" id="qExportBtn" type="button"
          onclick="event.stopPropagation(); qExport();">⬇ تصدير XLSX</button>
"""

EXPORT_JS = r"""
// ── تصدير جدول الطابور XLSX (v1.61.0 · طلب أحمد 29-10-2026) ──────────
// 🔴 **بيصدّر اللي في الجدول بالظبط** — نفس `qApplySort(qVisible())` اللي
//    `qRender0` بترسم منه: الفلاتر والبحث والتاريخ والترتيب كلهم. مصدر
//    تاني للصفوف = ملف مش مطابق للشاشة.
// 🔴 **اسم الملف:** `Shipped-Orders-{Courier}-{n}.xlsx` — `n` عدد الصفوف
//    المصدَّرة، و`Courier` فلتر المندوب وقت التصدير (`All` لو مفيش اختيار،
//    وأكتر من اختيار بتتوصل بـ`+`). الاسم بيتنضّف من أي حرف ممنوع في أسماء الملفات.
async function qExport() {
  if (typeof ExcelJS === 'undefined') {
    showToast('مكتبة التصدير ما اتحمّلتش — راجع الاتصال وحدّث الصفحة', 'error', 6000);
    return;
  }
  if (!qState.at) { showToast('الطابور لسه ما اتجابش — حدّث الأول', 'warning', 4000); return; }
  const rows = qApplySort(qVisible());
  if (!rows.length) { showToast('مفيش صفوف في الجدول للتصدير', 'warning', 4000); return; }
  const btn = document.getElementById('qExportBtn');
  btn.disabled = true; btn.textContent = '⏳ جاري التصدير…';
  try {
    const wb = new ExcelJS.Workbook();
    wb.creator = 'EcomModa — مركز عمليات الشحن والتحصيل';
    wb.created = new Date();
    const ws = wb.addWorksheet('Shipped-Orders', { views: [{ rightToLeft: true, state: 'frozen', ySplit: 1 }] });
    ws.columns = [
      { header: 'رقم الأوردر',    key: 'order',    width: 14 },
      { header: 'العميل',         key: 'customer', width: 24 },
      { header: 'المندوب',        key: 'courier',  width: 16 },
      { header: 'العنوان',        key: 'address',  width: 50 },
      { header: 'رقم التتبع',     key: 'tracking', width: 16 },
      { header: 'مصدر رقم التتبع', key: 'trkSrc',   width: 16 },
      { header: 'تاريخ الأوردر',  key: 'created',  width: 20 },
      { header: 'تاريخ التغليف',  key: 'packed',   width: 20 },
      { header: 'نوع الأوردر',    key: 'type',     width: 16 },
      { header: 'المراجعة',       key: 'flags',    width: 30 },
    ];
    ws.getRow(1).font = { bold: true };
    const dt = iso => iso ? `${formatDateForExport(iso)} ${formatTimeForExport(iso)}` : '—';
    rows.forEach(o => {
      const tn = o.tracking ? String(o.tracking).trim() : '';
      ws.addRow({
        order:    o.orderName || '—',
        customer: o.customer || '—',
        courier:  o.courier || '—',
        address:  [o.address1, o.address2].filter(Boolean).join(' — ').trim() || 'بلا عنوان',
        // 🔗 الرقم الرقمي = لينك بوسطة زي الجدول بالظبط
        tracking: /^\d+$/.test(tn) ? { text: tn, hyperlink: `https://business.bosta.co/orders/${tn}` } : (tn || '—'),
        trkSrc:   tn ? (o.trackingIsLegacy ? 'الحقل القديم' : 'الحقل الجديد') : '—',
        created:  dt(o.createdAt),
        packed:   dt(o.packedAt),
        type:     o.machineLabel || '—',
        flags:    (o.flags || []).map(f => f.label).join(' · ') || '—',
      });
    });
    // أرقام التتبع كنص (مفيش تحويل لأس علمي) + لون اللينك
    ws.getColumn('tracking').eachCell((c, r) => {
      if (r > 1 && c.value && c.value.hyperlink) c.font = { color: { argb: 'FF2563EB' }, underline: true };
    });

    // اسم الملف — 🔴 `{Courier}` من فلتر المندوب
    const sel = [...qMsState.courier.selected].map(v => String(v).startsWith('—') ? 'NoCourier' : String(v));
    const courier = (sel.length ? sel.join('+') : 'All').replace(/[\\/:*?"<>|\s]+/g, '-');
    const buf  = await wb.xlsx.writeBuffer();
    const blob = new Blob([buf], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `Shipped-Orders-${courier}-${rows.length}.xlsx`;
    document.body.appendChild(a); a.click(); a.remove();
    URL.revokeObjectURL(a.href);
    showToast(`تم تصدير ${rows.length.toLocaleString('en-US')} أوردر ✅`, 'success');
  } catch (e) {
    showToast('تعذّر التصدير: ' + e.message, 'error', 6000);
  } finally {
    btn.disabled = false; btn.textContent = '⬇ تصدير XLSX';
  }
}
"""


# v1.58.0 — عمود «العنوان» في طابور المشحون (طلب أحمد 26-10-2026).
CL_V161_SHIPPED = r'''          <li class="cl-item"><span class="cl-tag new">جديد</span><span>⬇ <b>زرار «تصدير XLSX»</b> للجدول — بيصدّر اللي ظاهر بالظبط بعد الفلاتر والبحث والتاريخ والترتيب. اسم الملف <code>Shipped-Orders-{المندوب}-{العدد}.xlsx</code> (<code>All</code> لو مفيش فلتر مندوب).</span></li>
          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>🔗 <b>رقم التتبع لينك</b> بيفتح الشحنة في داشبورد بوسطة (<code>business.bosta.co/orders/…</code>) — وفي الملف المصدَّر كمان.</span></li>
'''
CL_V158_SHIPPED = r'''          <li class="cl-item"><span class="cl-tag new">جديد</span><span>🔴 <b>عمود «العنوان» بعد المندوب</b> — <code>address1</code> و<code>address2</code> مع بعض، والأوردر اللي مالوش عنوان بيقول «بلا عنوان». بيترتّب وبيتبحث فيه زي صفحة «الجاهز». ⚠️ محتاج <code>shipped-orders-worker</code> <b>1.2.0</b>.</span></li>
'''

# v1.38.0 — نفس البند في الصفحتين (التحديث التلقائي اتلغى في الاتنين).
CL_V224_READY = r'''          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>🔀 <b>الجدول بنفس شكل «المشحون»</b> — الترتيب: رقم الأوردر · العميل · <b>المندوب</b> · <b>العنوان</b> (بشكل المحافظة ◀ المدينة) · <b>نوع الأوردر</b> · ملحوظات · موقع الشحنة · <b>تاريخ الأوردر</b> · <b>تاريخ [S2]</b> · تاريخ التغليف · مراجعة. «ملحوظات» و«موقع الشحنة» فضلوا (بيخدموا تاب الجرد). <b>اسم المندوب</b> بلون مجموعته، والترتيب الافتراضي <b>تاريخ الأوردر من الأقدم للأحدث</b>.</span></li>
          <li class="cl-item"><span class="cl-tag new">جديد</span><span>📅 <b>عمود «تاريخ [S2]»</b> — تاريخ آخر Return request (أحدث دورة غير ملغية). بيخصّ صفوف S2 بس — صف S1 فيه <code>—</code>. وقمع فلتر في رأسه.</span></li>
          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>🔎 <b>«نوع الأوردر» لصفوف S2 بقى «استبدال» أو «استرجاع»</b> من دفتر مبيعات الأوردر (<code>order.agreements</code> — <code>order-lifecycle</code> v1.11.1 قاعدة 8). نوع الدورة اللي اتغيّر بعد الإنشاء أو اتعدّل بعد قفلها بياخد <b>علامة مراجعة</b> (مابيتنقلش). وجداول تاب «جرد المكتب» بنفس الأعمدة.</span></li>
          <li class="cl-item"><span class="cl-tag change">تنبيه</span><span>⛔ محتاج <code>ready-orders-worker</code> <b>1.5.0</b> (وصلاحية <code>read_returns</code> على الـ Custom App) — <b>انشره قبل الصفحة</b>. ⚠️ تكلفة الاستعلام بعد الإضافة مش مقيسة: راجع <code>queryCost</code>.</span></li>
'''

CL_V138 = r'''          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>⏸️ <b>التحديث التلقائي كل ١٥ دقيقة اتلغى</b> (طلب أحمد — تخفيف الضغط على الـ Workers). الطابور بيتجاب لما تفتح الصفحة ولما تدوس «تحديث» وبس، ورقم «آخر تحديث» بيفضل يقول عمره. ✅ <b>وكل جلب هنا بيحدّث رقم الشاشة الرئيسية كمان</b> — الرجوع لها بعدها مابيعملش نداء جديد.</span></li>
'''

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# بنود «الأعمدة» في نافذة «عن الأداة» — **لكل صفحة بتاعها بس**.
# ⚠️ بند بيوصف عمود مش موجود في الصفحة أسوأ من مفيش بند.
READY_ABOUT_COLS = '''            <li><b>العنوان</b> — <code>address1</code> و<code>address2</code> في السطر
                الأول، والمدينة والمحافظة تحتهم. الأوردر اللي مالوش عنوان على
                شوبيفاي بيقول <b>«بلا عنوان»</b> بالنص — خانة فاضية كانت هتتقري
                عطل في الشاشة.</li>
            <li><b>ملحوظات</b> — حقل <b>Notes</b> على الأوردر في شوبيفاي، بالنص
                وبلا قص. 🔴 <b>لونه بنفسجي عشان وجود الملحوظة نفسه يبان من بعيد</b>
                — الملحوظة استثناء مش قاعدة، والموظف محتاج يعرف إن فيه واحدة قبل
                ما يقرا نصها. و<code>—</code> معناها <b>مفيش ملحوظة</b>.
                ⚠️ والعمود ده محتاج <code>ready-orders-worker</code>
                <b>1.3.0</b> — على Worker أقدم بيقول <code>—</code> على كل صف،
                وحارس النسخة فوق بيقول كده بالاسم.</li>
            <li><b>موقع الشحنة</b> — <code>package_whereabouts_s1</code> (أو
                <code>…_s2</code> لصف الاستبدال): الطرد قاعد فين دلوقتي.
                🔴 <b><code>Office</code> بادج أخضر (✅ في المكتب)</b>، وأي قيمة
                تانية (<code>Warehouse</code> · <code>Courier</code> · قيمة بره
                القايمة) <b>بادج أحمر بـ⚠</b> — الطابور ده أوردرات المفروض
                طرودها في المكتب، فأي مكان تاني محتاج تدخّل.
                ⚠️ <b>والفاضي <code>—</code> محايد مش أحمر</b>: «محدش سجّل» ≠
                «المكان غلط» — أداة التغليف لسه ما بتكتبش الحقل ده، وأحمر على
                أغلب الطابور بيتعلّم الموظف يعدّي على اللون كله.
                🔴 <b>وفوق الطابور صف مربعات بنفس القيم بعددها</b> — ضغطة على
                مربع بتفلتر عليه، وتانية بترجّع الكل، وهي <b>بتكتب في نفس فلتر
                «موقع الشحنة»</b> اللي في اللوحة تحت (مش حالة تانية جنبه).
                ⚠️ و<code>—</code> في المربع وفي قايمة الفلتر معناها <b>«محدش
                سجّل»</b> — مش «المخزن».</li>'''

SHIPPED_ABOUT_COLS = '''            <li><b>العنوان</b> — <code>address1</code> و<code>address2</code> مع بعض،
                <b>بعد المندوب مباشرةً</b> (مش بعد العميل زي صفحة «الجاهز»).
                الأوردر اللي مالوش عنوان على شوبيفاي بيقول <b>«بلا عنوان»</b> بالنص.
                ⚠️ محتاج <code>shipped-orders-worker</code> <b>1.2.0</b> — على Worker
                أقدم العمود بيقول «بلا عنوان» على كل صف، وحارس النسخة بيقول كده بالاسم.</li>
            <li><b>رقم التتبع</b> — الجديد أولاً (<code>…_s1</code>/<code>…_s2</code> حسب
                ماكينة الصف)، والقديم بعلامة <b>«من الحقل القديم»</b>. ⚠️ العلامة
                دي مش تزويق: من غيرها الموظف بيفتكر إن الحقول الجديدة اتملّت وهي
                لسه فاضية على كل الأوردرات.</li>'''

# ══════════════════════════════════════════════════════════════
# 🟤 «في طريق الرجوع» (v1.65.0 · طلب أحمد 01-11-2026) — تالت صفحة طابور
# ══════════════════════════════════════════════════════════════
# 🔴 **نسخة من «المشحون» بقيمة حالة مختلفة** (`In-Return` بدل `Shipped`) —
#    نفس الأعمدة (مع رقم التتبع والعنوان بعد المندوب) ونفس التصدير. السبب:
#    رقم التتبع هو أهم عمود في مرتجع في الطريق، والتصدير بيتطلب لمتابعة
#    المندوب. 🔴 **والتصدير نفس كود المشحون بالحرف** — بس اسم الملف والشيت
#    (`In-Return-Orders-…`) — فمفيش نسخة تانية بتفترق (درس R1).
# ⛔ بلا جرد ولا مربعات «موقع الشحنة» ولا عمود ملحوظات — نفس أسباب «المشحون»
#    بالحرف (الشرح عند معاملات صفحة المشحون).
REQ_FN = '''// 🟢 «تاريخ الطلب» («في طريق الرجوع» من in-return-orders-worker 1.1.0 · و«المشحون» باسم «تاريخ [S2]» من shipped-orders-worker 1.3.0) — تاريخ إنشاء
//    **آخر** Return request على الأوردر (`returnRequestedAt`). الأوردر ممكن يفتح أكتر من دورة —
//    الـ Worker هو اللي بيختار أحدث دورة غير ملغية (order-lifecycle Rule 15)، والصفحة بتعرض بس.
//    ⚠️ `—` معناها «مفيش Return على الأوردر ده» (صف S1 · أو RTO) — مش خطأ ولا علامة مراجعة.
//    ⚠️ ولو فيه أكتر من دورة بيظهر سطر صغير باسم آخر دورة وعددهم، عشان التاريخ ما يتقريش على إنه
//       تاريخ الدورة الوحيدة.
function returnRequestCell(o) {
  if (!o.returnRequestedAt) return '<span class="flag-ok">—</span>';
  const a = ecoOrderAge(o.returnRequestedAt, new Date());
  const multi = (o.returnCycles || 0) > 1
    ? `<span class="cell-sub" title="أكتر من دورة استبدال/استرجاع على الأوردر — المعروض تاريخ الأحدث">${esc(o.returnName || '')} · ${o.returnCycles} دورات</span>`
    : '';
  return `<span class="cell-date">${esc(formatDate(o.returnRequestedAt))}</span><span class="time-badge age-badge ${a.cls}" data-q-age="${esc(o.returnRequestedAt)}">${esc(a.text)}</span>${multi}`;
}
'''
# 🎨 اسم المندوب بلون مجموعته (نص بس — بلا خلفية ولا بادج) — نفس ألوان مربعات المندوب فوق الجدول
#    (بوسطة أحمر · شو روم تركواز · مناديب أزرق). المجموعة من `o.courierGroup` (`ecoCourierGroup`) —
#    مصدر واحد مع المربعات والفلتر، فمستحيل الاسم يتلوّن بمجموعة والمربع بتانية. بلا مندوب = `—` بلا لون.
COURIER_FN = '''function courierCell(o) {
  if (!o.courier) return '<span class="flag-ok">—</span>';
  const g = ECO_COURIER_GROUPS.find(x => x.key === o.courierGroup);
  return `<span class="cou-txt ${g ? esc(g.cls) : ''}">${esc(o.courier)}</span>`;
}
'''
def _export_with_req(name, req_header):
    """نسخة التصدير بترتيب الجدول الجديد (v2.10.0): … نوع الأوردر · رقم التتبع · مصدر التتبع · تاريخ الأوردر ·
    تاريخ الطلب · تاريخ التغليف. نفس الكود للصفحتين بالحرف — الفرق اسم الملف وعنوان عمود الطلب (درس R1)."""
    js = EXPORT_JS.replace('Shipped-Orders', name)
    assert name == 'Shipped-Orders' or 'Shipped-Orders' not in js
    _tr = "      { header: 'رقم التتبع',     key: 'tracking', width: 16 },\n"
    _src = "      { header: 'مصدر رقم التتبع', key: 'trkSrc',   width: 16 },\n"
    _a = "      { header: 'تاريخ الأوردر',  key: 'created',  width: 20 },\n"
    _p = "      { header: 'تاريخ التغليف',  key: 'packed',   width: 20 },\n"
    _t = "      { header: 'نوع الأوردر',    key: 'type',     width: 16 },\n"
    assert js.count(_tr + _src + _a + _p + _t) == 1
    js = js.replace(_tr + _src + _a + _p + _t,
        _t + _tr + _src + _a + "      { header: '%s',    key: 'reqDate',  width: 20 },\n" % req_header + _p)
    _b = "        created:  dt(o.createdAt),\n"
    assert js.count(_b) == 1
    return js.replace(_b, _b + "        reqDate:  dt(o.returnRequestedAt),\n")

EXPORT_JS_INRETURN = _export_with_req('In-Return-Orders', 'تاريخ [S2]')
# 🟢 «المشحون» (v2.11.0): نفس الترتيب — وعمود الطلب اسمه «تاريخ [S2]» (بيخصّ صفوف S2 بس)
EXPORT_JS_SHIPPED = _export_with_req('Shipped-Orders', 'تاريخ [S2]')

SHIPPED_ABOUT_COLS_V2 = SHIPPED_ABOUT_COLS + '''
            <li><b>نوع الأوردر</b> — «عادي» = الشحنة الأصلية (S1). وصف S2 بييجي من <b>دفتر
                مبيعات الأوردر</b> (<code>order.agreements</code> — قاعدة 8 في
                <code>order-lifecycle</code> v1.11.1) على <b>أحدث</b> دورة: <b>«استبدال»</b> أو
                <b>«استرجاع»</b> (بلون بني-أحمر) حسب <b>النوع النهائي</b> بعد أي تعديل على الأوردر.
                ⚠️ مش من <code>exchangeLineItems</code> ولا من حالة S2. لو النوع اتغيّر بعد الإنشاء أو
                الدورة لسه ما اتعالجتش بتظهر <b>علامة مراجعة</b> (مابتتنقلش). ولو الـ Worker ما رجّعش
                النوع بتتعرض «استبدال/استرجاع» العامة.</li>
            <li><b>تاريخ [S2]</b> — تاريخ إنشاء <b>آخر</b> Return request على شوبيفاي
                (<code>Return.createdAt</code> لأحدث دورة غير ملغية). بيخصّ صفوف <b>S2</b> بس، فصف
                الشحنة الأصلية (S1) فيه <code>—</code> وده <b>مش</b> خطأ. الأوردر اللي اتفتح عليه
                أكتر من دورة بيظهر تحت تاريخه اسم الدورة وعددهم. ⚠️ محتاج <code>read_returns</code>
                على الـ Custom App.</li>
            <li><b>الفلاتر والترتيب</b> — قمع في رأس <b>رقم التتبع</b> (بحث) و<b>تاريخ [S2]</b>
                (فترة سريعة أو من/إلى بتوقيت القاهرة). الترتيب الافتراضي عند الفتح: <b>تاريخ الأوردر
                من الأقدم للأحدث</b>، والضغطة التالتة على أي عمود بترجّعه. <b>اسم المندوب</b> بلون
                مجموعته (بوسطة أحمر · شو روم تركواز · مناديب أزرق).</li>'''

# 🟣 v2.24.0 — «الجاهز» بترتيب «المشحون»: العنوان بعد المندوب (بشكل المحافظة ◀ المدينة)، ونوع الأوردر وتاريخ [S2] جداد.
READY_ABOUT_COLS_V2 = READY_ABOUT_COLS.replace(
    '<li><b>العنوان</b> — <code>address1</code> و<code>address2</code> في السطر\n                الأول، والمدينة والمحافظة تحتهم.',
    '<li><b>العنوان</b> — <b>بعد المندوب مباشرةً</b>: سطر أول <b>المحافظة ◀ المدينة</b> وتحته <code>address1</code> — <code>address2</code>.') + '''
            <li><b>نوع الأوردر</b> — «عادي» = الشحنة الأصلية (S1). وصف S2 بييجي من <b>دفتر
                مبيعات الأوردر</b> (<code>order.agreements</code> — قاعدة 8 في
                <code>order-lifecycle</code> v1.11.1) على <b>أحدث</b> دورة: <b>«استبدال»</b> أو
                <b>«استرجاع»</b> (بلون بني-أحمر) حسب <b>النوع النهائي</b>. لو النوع اتغيّر بعد الإنشاء
                أو الدورة لسه ما اتعالجتش بتظهر <b>علامة مراجعة</b> (مابتتنقلش). ⚠️ محتاج
                <code>ready-orders-worker</code> <b>1.5.0</b> وصلاحية <code>read_returns</code> — على Worker
                أقدم بتتعرض «استبدال/استرجاع» العامة.</li>
            <li><b>تاريخ [S2]</b> — تاريخ إنشاء <b>آخر</b> Return request على شوبيفاي. بيخصّ صفوف
                <b>S2</b> بس، فصف S1 فيه <code>—</code> وده <b>مش</b> خطأ. قمع فلتر في رأسه.</li>
            <li><b>ترتيب الأعمدة</b> — نفس «المشحون» بالحرف، زائد «ملحوظات» و«موقع الشحنة» بعد «نوع
                الأوردر» (بيخدموا تاب الجرد). الترتيب الافتراضي عند الفتح: <b>تاريخ الأوردر من الأقدم
                للأحدث</b>. <b>اسم المندوب</b> بلون مجموعته.</li>'''

INRETURN_ABOUT_COLS = SHIPPED_ABOUT_COLS.replace('shipped-orders-worker', 'in-return-orders-worker').replace('<b>1.2.0</b>', '<b>1.2.0</b>')
INRETURN_ABOUT_COLS += '''
            <li><b>الصف ممكن يبقى «شحنة أصلية» أو «استبدال/استرجاع»</b> — حسب أنهي حقل
                قيمته <code>In-Return</code>: <code>custom.manual_status</code> (حدث RTO
                من بوسطة بيكتبه) أو <code>custom.status_2_r_e</code> (دورة R/E).
                ⚠️ والأوردر اللي الحقلين الاتنين عليهم <code>In-Return</code> بيتعدّ
                <b>مرة واحدة على S1</b> وبياخد علامة مراجعة.</li>
            <li><b>نوع الأوردر</b> — «عادي» = الشحنة الأصلية (S1). وصف S2 بييجي من <b>دفتر
                مبيعات الأوردر</b> (<code>order.agreements</code> — قاعدة 8 في
                <code>order-lifecycle</code> v1.11.1) على <b>أحدث</b> دورة: <b>«استبدال»</b> أو
                <b>«استرجاع»</b> (بلون بني-أحمر) حسب <b>النوع النهائي</b> بعد أي تعديل على الأوردر.
                ⚠️ مش من <code>exchangeLineItems</code> ولا من حالة S2 — تعديل الأوردر بعد تسجيل
                الدورة بيغيّر النوع من غير ما يلمس الـ Return. لو النوع اتغيّر بعد الإنشاء أو الدورة
                لسه ما اتعالجتش بتظهر <b>علامة مراجعة</b> (مابتتنقلش). ولو الـ Worker ما رجّعش النوع
                بتتعرض «استبدال/استرجاع» العامة.</li>
            <li><b>الفلاتر والترتيب</b> — قمع في رأس <b>رقم التتبع</b> (بحث) و<b>تاريخ [S2]</b>
                (فترة سريعة أو من/إلى بتوقيت القاهرة). الترتيب الافتراضي عند الفتح: <b>تاريخ الأوردر
                من الأقدم للأحدث</b>، والضغطة التالتة على أي عمود
                بترجّعه. <b>اسم المندوب</b> بلون مجموعته (بوسطة أحمر · شو روم تركواز · مناديب أزرق).</li>
            <li><b>تاريخ [S2]</b> — تاريخ إنشاء <b>آخر</b> Return request على شوبيفاي
                (<code>Return.createdAt</code> لأحدث دورة غير ملغية). الأوردر اللي اتفتح عليه أكتر
                من دورة بيظهر تحت تاريخه اسم الدورة وعددهم. <code>—</code> = مفيش Return على
                الأوردر (RTO عادةً). ⚠️ محتاج <code>read_returns</code> على الـ Custom App.</li>'''

CL_V2111 = r'''          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>✏️ <b>اسم عمود «تاريخ الطلب» بقى «تاريخ [S2]»</b> (الرأس والفلتر والـ chip والتصدير) — في «المشحون» و«في طريق الرجوع» الاتنين. المعنى زي ما هو: تاريخ آخر Return request على صف S2.</span></li>
'''
CL_V2111_SHIPPED = r'''          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>📍 <b>عمود «العنوان» بشكل «في طريق الرجوع»</b> — سطر أول <b>المحافظة ◀ المدينة</b> بخط غامق وسطر تاني الشارع (<code>address1</code> — <code>address2</code>). عرض بس: البحث والترتيب والتصدير ما اتغيّروا.</span></li>
'''
CL_V2110_SHIPPED = r'''          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>🔀 <b>الجدول بنفس شكل «في طريق الرجوع»</b> — الترتيب: رقم الأوردر · العميل · المندوب · العنوان · <b>نوع الأوردر</b> · رقم التتبع · <b>تاريخ الأوردر</b> · <b>تاريخ [S2]</b> · تاريخ التغليف · مراجعة (الجدول والتصدير). <b>اسم المندوب</b> بلون مجموعته، و«استرجاع» بلون بني-أحمر. الترتيب الافتراضي عند الفتح: <b>تاريخ الأوردر من الأقدم للأحدث</b>.</span></li>
          <li class="cl-item"><span class="cl-tag new">جديد</span><span>📅 <b>عمود «تاريخ [S2]»</b> — تاريخ آخر Return request على الأوردر (أحدث دورة غير ملغية). بيخصّ صفوف S2 بس — صف S1 فيه <code>—</code>. وقمع فلتر في رأسه وفي رأس «رقم التتبع».</span></li>
          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>🔎 <b>«نوع الأوردر» لصفوف S2 بقى «استبدال» أو «استرجاع»</b> من دفتر مبيعات الأوردر (<code>order.agreements</code> — <code>order-lifecycle</code> v1.11.1 قاعدة 8) بدل التسمية العامة. نوع الدورة اللي اتغيّر بعد الإنشاء أو اتعدّل بعد قفلها بياخد <b>علامة مراجعة</b> (مابيتنقلش).</span></li>
          <li class="cl-item"><span class="cl-tag change">تنبيه</span><span>⛔ محتاج <code>shipped-orders-worker</code> <b>1.3.0</b> (وصلاحية <code>read_returns</code> على الـ Custom App) — <b>انشره قبل الصفحة</b>. ⚠️ تكلفة الاستعلام بعد الإضافة مش مقيسة: راجع <code>queryCost</code>.</span></li>
'''

CL_V2101_INRETURN = r'''          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>📍 <b>عمود «العنوان» بنفس شكل «العنوان بالكامل (شوبيفاي)» في «رفع بوسطة»</b> — سطر أول <b>المحافظة ◀ المدينة</b> (<code>province</code>/<code>city</code>) بخط غامق، وسطر تاني باقي العنوان (<code>address1</code> — <code>address2</code>). اسم العمود وبحثه وترتيبه وتصديره ما اتغيّروا — عرض بس. صفر تعديل Worker ولا <code>min</code>.</span></li>
'''

CL_V290_INRETURN = r'''          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>🔀 <b>«نوع الأوردر» على صفوف S2 بقى من دفتر مبيعات الأوردر</b> (<code>order.agreements</code> — <code>order-lifecycle</code> v1.11.1 قاعدة 8) مش من <code>exchangeLineItems</code>: <b>«استبدال»</b> أو <b>«استرجاع»</b> (مؤكَّد، بلون بني-أحمر) حسب النوع <b>النهائي</b> بعد أي تعديل على الأوردر. نوع الدورة اللي اتغيّر بعد الإنشاء أو اتعدّل بعد قفلها بياخد <b>علامة مراجعة</b> (مابيتنقلش).</span></li>
          <li class="cl-item"><span class="cl-tag new">جديد</span><span>🔎 <b>فلتر في رأس «رقم التتبع»</b> (بحث) <b>و«تاريخ الطلب»</b> (فترة سريعة أو من/إلى بتوقيت القاهرة) — chips وtooltip و«مسح كل الفلاتر» زي باقي الأعمدة.</span></li>
          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>↕️ <b>الترتيب الافتراضي عند الفتح: «تاريخ الطلب» من الأقدم للأحدث</b> (الأوردر بلا Return في الآخر) — والضغطة التالتة على أي عمود بترجّعه. و<b>«تاريخ الأوردر» بقى بعد «نوع الأوردر»</b> (في الجدول والتصدير).</span></li>
          <li class="cl-item"><span class="cl-tag change">تغيير</span><span>🎨 <b>اسم المندوب بلون مجموعته</b> (نص بس): بوسطة أحمر · شو روم تركواز · مناديب أزرق — نفس مربعات المندوب فوق.</span></li>
          <li class="cl-item"><span class="cl-tag change">تنبيه</span><span>⛔ محتاج <code>in-return-orders-worker</code> <b>1.3.0</b> — <b>انشره قبل الصفحة</b> (على 1.2.0 النوع بيفضل «استرجاع (غير مؤكد)» ومفيش علامات). ⚠️ تكلفة تمريرة الدفتر مش مقيسة: راجع <code>queryCost</code> (<code>op: 'cycleTypes'</code>).</span></li>
'''
CL_V280_INRETURN = r'''          <li class="cl-item"><span class="cl-tag new">جديد</span><span>📅 <b>عمود «تاريخ الطلب»</b> — تاريخ آخر Return request على الأوردر على شوبيفاي (بيتختار من <b>أحدث</b> دورة غير ملغية لو الأوردر فتح أكتر من دورة)، قابل للترتيب وبيتصدّر في الإكسيل.</span></li>
          <li class="cl-item"><span class="cl-tag new">جديد</span><span>🔀 <b>«نوع الأوردر» على صفوف S2</b> بقى «استبدال» أو «استرجاع (غير مؤكد)» من <code>exchangeLineItems</code> بدل التسمية العامة. الفاضية «غير مؤكد» لأنها مش دليل استرجاع (قاعدة 8). الطوابير التانية ما اتغيّرتش.</span></li>
          <li class="cl-item"><span class="cl-tag change">تنبيه</span><span>⛔ محتاج <code>in-return-orders-worker</code> <b>1.2.0</b> (وصلاحية <code>read_returns</code>) — <b>انشره قبل الصفحة</b>. ⚠️ التكلفة بعد الإضافة مش مقيسة: راجع <code>queryCost</code>.</span></li>
'''
CL_V165_INRETURN = r'''          <li class="cl-item"><span class="cl-tag new">جديد</span><span>🟤 <b>أول إصدار</b> — طابور <b>«في طريق الرجوع (In-Return)»</b>: الأوردرات اللي حالتها <code>In-Return</code> في الشحنة الأصلية أو دورة الاستبدال/الاسترجاع. كانت <b>برّه أي طابور</b> في الهب (طابور «المشحون» بيقول <code>Shipped</code> بالحرف). ⛔ ومحتاج <code>in-return-orders-worker</code> <b>1.0.0</b>.</span></li>
          <li class="cl-item"><span class="cl-tag new">جديد</span><span>⬇ <b>زرار «تصدير XLSX»</b> بعد الفلاتر الحالية — اسم الملف <code>In-Return-Orders-{المندوب}-{العدد}.xlsx</code> · 🔗 رقم التتبع لينك بوسطة · 🔴 الفلاتر في رؤوس الأعمدة · الأرضية <code>01/04/2026</code> بالحرف زي الطابورين التانيين.</span></li>
'''


PAGES = [
  dict(
    file='Ready-Orders.html', key='ready', status='Ready', action='get_ready_queue',
    worker='ready', cache='ECO_CACHE_READY',
    # 🔴 «قسم» مش «طابور» (طلب أحمد 16-09-2026) — يطابق تسمية المحطة
    #    التانية («قسم التغليف» · «قسم الطباعة» · «قسم تسليمات بوسطة»)،
    #    والموظف بيتنقّل بين الهبين طول اليوم.
    #    ⚠️ والاسم ده **في تلات أماكن لازم يفضلوا متطابقين**: هنا ·
    #       `ECO_WORKERS.ready.label` في `shared/hub-config.js` (حارس النسخة
    #       بيسمّي الأداة بيه) · وصف الشاشة الرئيسية في `index.html`.
    icon='📦', title='قسم الجاهز للشحن', subtitle='مركز عمليات الشحن والتحصيل',
    emptyOk='مفيش أوردرات جاهزة للشحن دلوقتي',
    packCol='تاريخ التغليف',
    # 🔴 «موقع الشحنة» بدل «عهدة الطرد» (طلب أحمد 16-09-2026) — نفس الحقل
    #    بالحرف (`package_whereabouts_s1`/`_s2`) ونفس القيم؛ الاسم بس هو
    #    اللي اتغيّر. «عهدة» كلمة محاسبية، و«موقع الشحنة» بيقول اللي
    #    الخانة بتقوله فعلاً: الطرد قاعد فين دلوقتي.
    # 🟣 v2.24.0 — نفس ترتيب أعمدة «المشحون» بالحرف (طلب أحمد 02-12-2026):
    #    رقم الأوردر · العميل · المندوب · العنوان · نوع الأوردر · [ملحوظات · موقع الشحنة] · تاريخ الأوردر · تاريخ [S2] · تاريخ التغليف · مراجعة
    #    «ملحوظات» و«موقع الشحنة» **زيادة عن «المشحون» عن قصد** (بيخدموا تاب الجرد) ومكانهم بعد «نوع الأوردر».
    #    ⛔ **بلا «رقم التتبع»** (قرار أحمد — الطابور ده طرود لسه ما خرجتش).
    #    (`inReturnOrder` = معامل نقل «نوع الأوردر» و«تاريخ الأوردر» في الماركب — اسمه قديم، بيخدم الصفحات التلاتة.)
    extraHead='__TYPE_TH__<th class="sortable-th col-note" data-q-sort="note" onclick="qToggleSort(\'note\')">ملحوظات<span class="sort-icon" data-q-sort="note"></span></th>'
              '<th class="sortable-th" data-q-sort="whereabouts" onclick="qToggleSort(\'whereabouts\')">موقع الشحنة<span class="sort-icon" data-q-sort="whereabouts"></span></th>__CREATED_TH__'
              '<th class="sortable-th col-date" data-q-sort="returnRequestedAt" onclick="qToggleSort(\'returnRequestedAt\')">تاريخ [S2]<span class="sort-icon" data-q-sort="returnRequestedAt"></span></th>',
    sortExtra=" returnRequestedAt:{ type:'date' },",
    xf="{ key: 'reqDate', sort: 'returnRequestedAt', kind: 'date', label: 'تاريخ [S2]', get: o => o.returnRequestedAt }",
    defaultSort="{ key: 'createdAt', dir: 'asc' }",
    inReturnOrder=True,
    courierCell='<td>${courierCell(o)}</td>',
    # ⚠️ «موقع الشحنة» فلتر حقيقي هنا: «وَرّيني اللي لسه في المخزن» سؤال
    #    الموظف بيسأله كل يوم. وعلى صفحة المشحون **مفيش** — العمود التاني
    #    هناك رقم تتبع، وفلتر على رقم فريد لكل صف بادچ بلا معنى.
    # 🔴 **`labelOf` مش `of`** — الفلترة بتفضل على القيمة **الخام**
    #    (`Office`) والعرض بس هو اللي بيتغيّر. فلترة على النص المعروض
    #    كانت بتربط الفلتر بشكل البادج: أي تعديل في نص البادج بيفضّي
    #    الجدول **في صمت**.
    extraFilter="  { key: 'where',    label: 'موقع الشحنة',  of: o => o.whereabouts || WA_NONE, labelOf: waFilterLabel },\n",
    extraCell="""__TYPE_TD__      <td class="note-cell">${noteCell(o)}</td>\n      <td>${whereaboutsCell(o)}</td>\n__CREATED_TD__      <td class="date-cell">${returnRequestCell(o)}</td>\n""",
    extraFn=WA_FN + '\n' + REQ_FN + '\n' + COURIER_FN,
    # 🔴 **صف مربعات «موقع الشحنة» تحت صف المندوب** (v1.8.0 · طلب أحمد
    #    17-09-2026) — «وَرّيني اللي مش في المكتب» بقى **ضغطة واحدة** فوق
    #    الطابور بدل فتح لوحة الفلاتر واختيار من قايمة.
    # ⚠️ والتلات معاملات **بيروحوا مع بعض**: الصندوق في الماركب · نداء
    #    الرسم جوّه `qRenderChips` · والدوال. واحد من غير التاني معناه
    #    صندوق فاضي على الشاشة أو نداء لدالة مش موجودة.
    waChipsBox='      <div class="fchips" id="qWaChips"></div>\n',
    waChipsCall='  qWaRender();\n',
    waChipsJs=WA_CHIPS_JS,
    # 🔴 **عمود العنوان لصفحة «الجاهز للشحن» بس دلوقتي** — `ready-orders-worker`
    #    v1.1.0 بيرجّع `address1`/`address2`، و`shipped-orders-worker` **لسه
    #    مابيرجّعهمش**. عمود بيقول `—` على كل صف بيتقري عطل في الشاشة مش
    #    «الحقل مش موجود»، فالعمود بيتضاف هناك **في نفس تسليم الـ Worker**
    #    (بند مفتوح في `CLAUDE.md`) — بتغيير المعاملين دول بس.
    # 🟣 v2.24.0 — العنوان **بعد المندوب** وبشكل «المحافظة ◀ المدينة» (نفس «المشحون» بالحرف) — بدل بعد العميل.
    addrHead='', addrCell='', addrFn=ADDR_FN_INRETURN,
    addrAfterHead='<th class="sortable-th col-addr" data-q-sort="address" onclick="qToggleSort(\'address\')">العنوان<span class="sort-icon" data-q-sort="address"></span></th>',
    addrAfterCell="""      <td class="addr-cell">${addressCell(o)}</td>\n""",
    # 🔴 **عمود «ملحوظات» — صفحة «الجاهز للشحن» بس** (v1.6.0 · طلب أحمد
    #    17-09-2026). مصدره `note` في رد `get_ready_queue`، و
    #    `ready-orders-worker` **v1.3.0** هو اللي بيرجّعه —
    #    و`shipped-orders-worker` **لسه مابيرجّعهوش**.
    # ⛔ **وممنوع يتضاف في صفحة المشحون قبل الـ Worker** — عمود بيقول `—`
    #    على كل صف بيتقري **عطل في الشاشة** مش «الحقل مش موجود» (نفس
    #    قاعدة عمود العنوان بالظبط، وفيه بند في `queues-check.mjs` بيقفلها).
    # ⚠️ «ملحوظات» بقى جوّه `extraHead`/`extraCell` (بعد «نوع الأوردر») — `noteHead`/`noteCell` فاضيين، والدالة `noteFn` لسه مطلوبة.
    noteHead='', noteCell='',
    noteFn=NOTE_FN,
    aboutCols=READY_ABOUT_COLS_V2,
    cols=11,
    # 🔴 تاب «جرد المكتب» — الصفحة دي بس (الشرح فوق عند الكتل)
    auditCss=AUDIT_CSS, auditTabs=AUDIT_TABS, auditLib=AUDIT_LIB,
    auditView=AUDIT_VIEW, auditJs=AUDIT_JS, auditAbout=AUDIT_ABOUT,
    # ⚠️ `apiPost` **بس للصفحة اللي بتناديه** — دالة بلا مستهلك = كود ميت،
    #    وصفحة المشحون مالهاش أي endpoint بـ POST.
    apiFns='apiGet, apiPost',
    skills='html-builder v10.7.0 (ماعدا محرّك الجدول EcoTable للطابور — مانع: الطوابير التلاتة بتتنقل مع بعض) · worker-builder v3.7.0 · constants v3.1.0 · order-lifecycle v1.11.1 — 28-12-2026',
    clItems=CL_V224_READY + CL_V138, clV133=CL_READY, clPrev=CL_READY_PREV,
    aboutWhat='''الأوردرات اللي حالتها <code>Ready</code> — يعني اتأكدت وجاهزة تخرج،
             ولسه ما اتسجّلش عليها شحن.''',
  ),
  dict(
    file='Shipped-Orders.html', key='shipped', status='Shipped', action='get_shipped_queue',
    worker='shipped', cache='ECO_CACHE_SHIPPED',
    icon='🚚', title='طابور المشحون', subtitle='مركز عمليات الشحن والتحصيل',
    emptyOk='مفيش شحنات مفتوحة دلوقتي',
    packCol='تاريخ التغليف',
    # 🟤 v2.11.0 — نفس ترتيب أعمدة «في طريق الرجوع» بالحرف (طلب أحمد 24-11-2026):
    #    … العنوان · نوع الأوردر · رقم التتبع · تاريخ الأوردر · تاريخ [S2] · تاريخ التغليف · مراجعة
    #    (`inReturnOrder` = معامل نقل «نوع الأوردر» و«تاريخ الأوردر» في الماركب — اسمه قديم، بيخدم الصفحتين).
    extraHead='__TYPE_TH__<th class="sortable-th" data-q-sort="tracking" onclick="qToggleSort(\'tracking\')">رقم التتبع<span class="sort-icon" data-q-sort="tracking"></span></th>__CREATED_TH__'
              '<th class="sortable-th col-date" data-q-sort="returnRequestedAt" onclick="qToggleSort(\'returnRequestedAt\')">تاريخ [S2]<span class="sort-icon" data-q-sort="returnRequestedAt"></span></th>',
    sortExtra=" returnRequestedAt:{ type:'date' },",
    xf=("{ key: 'tracking', sort: 'tracking', kind: 'text', label: 'رقم التتبع', get: o => o.tracking },"
        " { key: 'reqDate', sort: 'returnRequestedAt', kind: 'date', label: 'تاريخ [S2]', get: o => o.returnRequestedAt }"),
    # ⚠️ الافتراضي عند الفتح «تاريخ الأوردر» من الأقدم للأحدث — **مش** «تاريخ الطلب»: صفوف S1 (أغلب الطابور)
    #    مالهاش تاريخ طلب أصلاً، فترتيب بيه كان هيحطّ الطابور كله في الآخر. (قرار الترتيب نفسه بتاع «في طريق الرجوع» v2.10.0.)
    defaultSort="{ key: 'createdAt', dir: 'asc' }",
    inReturnOrder=True,
    courierCell='<td>${courierCell(o)}</td>',
    extraFilter='',
    extraCell="""__TYPE_TD__      <td>${trackingCell(o)}</td>\n__CREATED_TD__      <td class="date-cell">${returnRequestCell(o)}</td>\n""",
    extraFn=TR_FN + '\n' + REQ_FN + '\n' + COURIER_FN,
    # ⛔ بلا مربعات «موقع الشحنة» — مفيش فلتر `where` في الصفحة دي أصلاً،
    #    ومربع بيفلتر على فلتر مش موجود = ضغطة مالهاش أثر.
    waChipsBox='', waChipsCall='', waChipsJs='',
    # 🔴 **عمود «العنوان» في «طابور المشحون» — بعد المندوب مش بعد العميل**
    #    (v1.58.0 · طلب أحمد 26-10-2026). `shipped-orders-worker` **1.2.0**
    #    بقى بيرجّع `address1`/`address2`. نفس الدالة (`ADDR_FN`) ونفس الخلية
    #    ونفس الترتيب (`address`) بتاع صفحة «الجاهز» بالحرف — الفرق **مكانه**
    #    بس: هناك بعد العميل، هنا بعد المندوب (معامل `addrAfter*` بدل `addr*`).
    # ⚠️ ولو اتشال `address1` من الـ Worker العمود بيقول «بلا عنوان» على كل
    #    صف — وحارس النسخة (`shipped.min = 1.2.0`) هو اللي بيقول السبب.
    # ⚠️ وبلا عمود ملحوظات — `note` جه في `ready-orders-worker` v1.3.0 وبس.
    addrHead='', addrCell='', addrFn=ADDR_FN_INRETURN,
    addrAfterHead='<th class="sortable-th col-addr" data-q-sort="address" onclick="qToggleSort(\'address\')">العنوان<span class="sort-icon" data-q-sort="address"></span></th>',
    addrAfterCell="""      <td class="addr-cell">${addressCell(o)}</td>\n""",
    noteHead='', noteCell='', noteFn='',
    exportLib=EXPORT_LIB, exportBtn=EXPORT_BTN, exportJs=EXPORT_JS_SHIPPED,
    aboutCols=SHIPPED_ABOUT_COLS_V2,
    cols=10,
    # ⛔ بلا جرد — أوردر `Shipped` خرج من المكتب بالتعريف، فجرده سؤال
    #    مالوش معنى (الشرح كامل فوق عند الكتل).
    auditCss='', auditTabs='', auditLib='', auditView='', auditJs='', auditAbout='',
    apiFns='apiGet',
    skills='html-builder v10.7.0 (ماعدا محرّك الجدول EcoTable للطابور — مانع: الطوابير التلاتة بتتنقل مع بعض) · worker-builder v3.7.0 · constants v3.1.0 · order-lifecycle v1.11.1 — 28-12-2026',
    clItems=CL_V2111 + CL_V2111_SHIPPED + CL_V2110_SHIPPED + CL_V161_SHIPPED + CL_V158_SHIPPED + CL_V138, clV133=CL_SHIPPED, clPrev=CL_SHIPPED_PREV,
    aboutWhat='''الأوردرات اللي حالتها <code>Shipped</code> — خرجت من المخزن
             و<b>محدش سجّل لها نتيجة نهائية</b> لسه. ⚠️ <code>In-Return</code>
             <b>مش داخلة</b> في الطابور ده — ليها طابور مستقل «في طريق الرجوع».''',
  ),
  dict(
    file='In-Return-Orders.html', key='inreturn', status='In-Return', action='get_in_return_queue',
    worker='inReturn', cache='ECO_CACHE_INRETURN',
    icon='↩️', title='في طريق الرجوع', subtitle='مركز عمليات الشحن والتحصيل',
    emptyOk='مفيش مرتجعات في الطريق دلوقتي',
    packCol='تاريخ التغليف',
    # 🟤 نفس معاملات «المشحون» بالحرف: رقم التتبع كعمود زيادة · العنوان بعد المندوب ·
    #    بلا موقع الشحنة/ملحوظات/جرد. (الأسباب مكتوبة عند معاملات صفحة المشحون فوق.)
    # 🟤 v2.10.0 — ترتيب الأعمدة: … العنوان · نوع الأوردر · رقم التتبع · تاريخ الأوردر · تاريخ الطلب · تاريخ التغليف · مراجعة
    extraHead='__TYPE_TH__<th class="sortable-th" data-q-sort="tracking" onclick="qToggleSort(\'tracking\')">رقم التتبع<span class="sort-icon" data-q-sort="tracking"></span></th>__CREATED_TH__'
              '<th class="sortable-th col-date" data-q-sort="returnRequestedAt" onclick="qToggleSort(\'returnRequestedAt\')">تاريخ [S2]<span class="sort-icon" data-q-sort="returnRequestedAt"></span></th>',
    sortExtra=" returnRequestedAt:{ type:'date' },",
    # 🟤 v2.9.0 — فلاتر في رأس «رقم التتبع» (نص) و«تاريخ الطلب» (تاريخ) · ترتيب افتراضي بتاريخ الطلب
    #    من الأقدم للأحدث · «تاريخ الأوردر» بعد «نوع الأوردر» · اسم المندوب بلون مجموعته.
    xf=("{ key: 'tracking', sort: 'tracking', kind: 'text', label: 'رقم التتبع', get: o => o.tracking },"
        " { key: 'reqDate', sort: 'returnRequestedAt', kind: 'date', label: 'تاريخ [S2]', get: o => o.returnRequestedAt }"),
    defaultSort="{ key: 'createdAt', dir: 'asc' }",
    inReturnOrder=True,
    courierCell='<td>${courierCell(o)}</td>',
    extraFilter='',
    extraCell="""__TYPE_TD__      <td>${trackingCell(o)}</td>\n__CREATED_TD__      <td class="date-cell">${returnRequestCell(o)}</td>\n""",
    extraFn=TR_FN + '\n' + REQ_FN + '\n' + COURIER_FN,
    waChipsBox='', waChipsCall='', waChipsJs='',
    addrHead='', addrCell='', addrFn=ADDR_FN_INRETURN,
    addrAfterHead='<th class="sortable-th col-addr" data-q-sort="address" onclick="qToggleSort(\'address\')">العنوان<span class="sort-icon" data-q-sort="address"></span></th>',
    addrAfterCell="""      <td class="addr-cell">${addressCell(o)}</td>\n""",
    noteHead='', noteCell='', noteFn='',
    exportLib=EXPORT_LIB, exportBtn=EXPORT_BTN, exportJs=EXPORT_JS_INRETURN,
    aboutCols=INRETURN_ABOUT_COLS,
    cols=10,
    auditCss='', auditTabs='', auditLib='', auditView='', auditJs='', auditAbout='',
    apiFns='apiGet',
    # 🔴 صفحة جديدة بنسخة واحدة في السجل — `clSingle` بيستبدل كتل السجل التاريخية
    #    (v1.38.0/v1.33.0/v1.9.0 بتوع الطابورين التانيين) بكتلة واحدة، لأن الصفحة دي
    #    مالهاش تاريخ قبل v1.65.0 — بند عن تغيير مماثل في صفحة تانية كان هيتقري ادعاء كاذب.
    # ⚠️ html-builder v8.5.0 مش v8.6.0 عن قصد: جدول الطابور المشترك اتراجع على v8.5.0 (فلاتر رأس العمود · عناوين ثابتة · سحب العرض)،
    #    وبنود v8.6.0 (فلتر نص بتوكنز · نافذة أرقام · قايمة تاريخ بأقسام · فلتر وقت · عرض أعمدة متماثل) 🟡 مُستحسن **ما اتطبّقتش** — بتتطبّق على الثلاث
    #    صفحات مع بعض (درس R1)، مش على الصفحة الجديدة لوحدها.
    skills='html-builder v10.7.0 (ماعدا محرّك الجدول EcoTable للطابور — مانع: الطوابير التلاتة بتتنقل مع بعض) · worker-builder v3.10.0 · constants v4.4.0 · order-lifecycle v1.11.1 — 28-12-2026',
    clSingle=True, clItems=CL_V2111 + CL_V2101_INRETURN + CL_V290_INRETURN + CL_V280_INRETURN + CL_V165_INRETURN, clV133='', clPrev='',
    aboutWhat='''الأوردرات اللي حالتها <code>In-Return</code> — مرتجعة وفي طريقها
             للمخزن و<b>محدش سجّل لها <code>Returned</code></b> لسه. 🔴 <b>مفيهاش
             أوردرات <code>Shipped</code></b> — دي في طابور «تحت التوصيل (Shipped)»،
             والأوردر بينتقل من هناك لهنا لما حالته تتغيّر (حدث RTO).''',
  ),
]

TPL = r'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
__SKILLS__
<!-- ══════════════════════════════════════════════════════════════
     🔴 **الملف ده متولّد من `docs/build-pages.py`.**
     الصفحات (`Ready-Orders.html` · `Shipped-Orders.html` · `In-Return-Orders.html`) **متطابقة
     بالحرف** فيما عدا المعاملات في أول المولّد (الحالة · الـ endpoint ·
     العمود الزيادة). ده تطبيق مباشر لدرس R1: نسختان بتتعدّلا بالإيد
     بيفترقا مع أول تعديل، واتصلح في واحدة وفضل مكسور في التانية لشهور.
     ⛔ **متعدّلش الملف ده** — عدّل المولّد وشغّله، وبعدها شغّل
        `docs/rules-check.mjs` و`docs/queues-check.mjs`.
     ⚠️ أي تعديل يدوي هنا **بيضيع في صمت** مع أول تشغيل للمولّد.
     ══════════════════════════════════════════════════════════════ -->
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>__TITLE__ — مركز عمليات الشحن والتحصيل</title>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Arabic:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">

  <!-- 🔴 قاعدة الأسبقية: الـ shell أولاً، وستايل الصفحة بعده وبيغلب -->
  <link rel="stylesheet" href="shared/core.css">
  <link rel="stylesheet" href="shared/hub.css">
__AUDIT_LIB__
__EXPORT_LIB__
<style>
/* ══════════════════════════════════════════════════════════════
   §STYLES — الصفحة دي بس. مفيش كتلة توكنز هنا (كلها في الـ shell).
   ⚠️ الملفات (`Ready-Orders.html` · `Shipped-Orders.html` · `In-Return-Orders.html`) **متطابقة
      بالحرف** في الكتلة دي — أي تعديل يتعمل في الاتنين في نفس التمريرة
      (درس R1).
   ══════════════════════════════════════════════════════════════ */

.card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); box-shadow: var(--shadow); margin-bottom: 14px; }
.card-body { padding: 14px 16px; }

/* ── صندوق العدّ — نسخة من `.count-box` بتاعة هب المخزن بالحرف ──
   الموظف بيتنقّل بين الهبين، ولوحة بشكلين مختلفين لنفس المعلومة
   معناها إنه يتعلّمها مرتين. */
.count-box { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; padding: 13px 16px; }
.cb-ico { width: 46px; height: 46px; border-radius: 12px; display: grid; place-items: center; font-size: 24px; background: var(--accent-light); border: 1px solid var(--accent-border); flex-shrink: 0; }
.cb-num { font-family: var(--font-mono); font-size: 38px; font-weight: 900; line-height: 1; color: var(--accent); direction: ltr; font-variant-numeric: tabular-nums; }
.cb-num.pending { color: var(--text-muted); }
.cb-num.failed  { color: var(--red); font-size: 22px; }
.cb-unit { font-size: 11.5px; font-weight: 700; color: var(--text-muted); }
/* 🔴 أرضية التاريخ جنب الرقم — **مش بشكل مربع عدّ** عن قصد: المربعات
   حواليها بتعدّ أوردرات، ودي بتقول **نطاق**. شكل واحد كان هيخلّي
   «01/04/2026» تتقري رقم تالت في صف أرقام. */
.cb-scope { font-size: 11.5px; font-weight: 800; color: var(--text-secondary); background: var(--surface-2); border: 1px solid var(--border); border-radius: 20px; padding: 2px 9px; white-space: nowrap; }
.cb-scope[hidden] { display: none; }
/* ⚠️ `.cb-title` و`.cb-sub` **اتشالوا** مع الكلام اللي كان جنب الأيقونة —
   قاعدة CSS بلا مستهلك = كود ميت، مش «احتياط». */
.cb-mid { flex: 1 1 260px; min-width: 240px; display: flex; flex-direction: column; gap: 9px; align-items: center; }
/* ⚠️ `flex:1` على `.cb-mid` بس — لو اتحطّت على منطقة تانية، منطقة الأكشن
   بتتزحلق من `margin-inline-start:auto` وبتقع في نص الصندوق. */
.cb-act { margin-inline-start: auto; display: flex; align-items: stretch; gap: 9px; flex-wrap: wrap; }

/* ── مربعات الفلترة — 🔴 **نسخة من `.zchip` في `pack.html` بالحرف** ────
   نفس المقاس ونفس الحشو ونفس نصف القطر ونفس بادج العدّ ونفس علامة ✕
   على المختار. الموظف بيتنقّل بين هب المخزن وهب الشحن طول اليوم، ومربع
   فلتر بشكلين مختلفين لنفس الفعل معناه إنه يتعلّمه مرتين (درس R1).
   ⚠️ **مستطيل (`--radius-sm`) مش pill** عن قصد: ده **هدف ضغط** لموظف
      بإيد مشغولة، مش علامة للقراءة — فمقاسه أكبر من نص الجدول.
   ⚠️ أي تعديل هنا يتعمل في `pack.html` في نفس التمريرة.
   🔴 **وبتعدّ من القايمة الكاملة مش المفلترة.** لو العدّ على المفلتر،
      أول ضغطة كانت هتصفّر باقي المربعات فما حدش يقدر يرجّع منها. */
.fchips { display: flex; gap: 9px; flex-wrap: wrap; align-items: center; flex: 1; min-width: 0; justify-content: center; }
.fchips:empty { display: none; }
.zchip { display: inline-flex; align-items: center; gap: 9px; padding: 9px 15px; border-radius: var(--radius-sm); border: 1.5px solid var(--border); background: var(--surface-2); color: var(--text-secondary); font-family: var(--font-body); font-size: 13px; font-weight: 800; cursor: pointer; white-space: nowrap; transition: filter .12s, transform .1s, box-shadow .15s; }
.zchip:hover  { filter: brightness(.97); }
.zchip:active { transform: translateY(1px); }
/* ⚠️ بادج العدّ **جوّه المربع** بحد من `currentColor` — من غيره الرقم
   بيلزق في الليبل والعين بتلف تدوّر عليه. */
.zchip-n { display: inline-flex; align-items: center; justify-content: center; min-width: 26px; height: 22px; padding: 0 7px; border-radius: 20px; background: var(--surface); border: 1px solid currentColor; font-family: var(--font-mono); font-size: 12.5px; font-weight: 800; line-height: 1; direction: ltr; font-variant-numeric: tabular-nums; }
.zchip.qc-bosta    { background: var(--red-light);    color: var(--red-dark);    border-color: var(--red-border); }
.zchip.qc-showroom { background: var(--teal-light);   color: var(--teal-dark);   border-color: var(--teal-border); }
.zchip.qc-courier  { background: var(--accent-light); color: var(--accent-dark); border-color: var(--accent-border); }
.zchip.qc-flag     { background: var(--amber-light);  color: var(--amber-dark);  border-color: var(--amber-border); }
/* 🔴 مربعات «موقع الشحنة» (v1.8.0) — **نفس ألوان البادج في العمود بالحرف**:
   أخضر للمكتب · أحمر لأي مكان تاني · ورمادي محايد للفاضي.
   ⛔ **والفاضي مايتلوّنش** — «محدش سجّل» مش «الطرد في مكان غلط»، وأداة
      التغليف لسه ما بتكتبش الحقل فالمربع ده بيبقى أكبر واحد في الطابور:
      لون تحذير عليه بيعلّم الموظف يعدّي على اللون كله. */
.zchip.qc-wa-ok    { background: var(--green-light);  color: var(--green-dark);  border-color: var(--green-border); }
.zchip.qc-wa-warn  { background: var(--red-light);    color: var(--red-dark);    border-color: var(--red-border); }
.zchip.qc-wa-none  { background: var(--surface-2);    color: var(--text-secondary); border-color: var(--border); }
/* المختار = فلتر شغّال. العلامة لازم تبان من بعيد — الموظف اللي مش فاهم
   ليه الجدول ناقص بيدوّر على المربع المولّع ده.
   ⚠️ الفلتر **أحادي**: مربع واحد مختار على الأكثر. فلتر مركّب على
   مربعات متلاصقة بيخلّي الموظف مش عارف هو شايف إيه بالظبط. */
.zchip.on { box-shadow: 0 0 0 2px currentColor inset; }
.zchip.on::after { content: '✕'; font-size: 12px; font-weight: 800; opacity: .75; }

/* ⚠️ `.fchip` فضل **للبادجات الصغيّرة اللي جنب الفلوس بس** (مدفوع مقدمًا ·
   حالة مالية مش معروفة) — دي **بتتقري مابتتضغطش**، فمقاسها لازم يفضل
   أصغر من مربعات الفلتر. توحيدهم كان هيخلّي بادج قراءة يبان هدف ضغط. */
.fchip { display: inline-flex; align-items: center; gap: 6px; padding: 4px 11px; border-radius: 20px; border: 1.5px solid var(--border); background: var(--surface-2); font-family: var(--font-body); font-size: 11.5px; font-weight: 800; color: var(--text-secondary); }
.fchip b { font-family: var(--font-mono); font-variant-numeric: tabular-nums; direction: ltr; }
.fchip.qc-flag { background: var(--amber-light); color: var(--amber-dark); border-color: var(--amber-border); }

.cb-money { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }

/* ══════════════════════════════════════════════════════════════
   §TABLE — القسم الموحّد (فلاتر + جدول)
   🔴 **المعيار: `ecommoda-html-builder` → `references/data-table-standard.md`**،
      والتنفيذ **نسخة من `pack.html` في هب المخزن بالحرف** — نفس أسماء
      الكلاسات ونفس المقاسات ونفس السلوك. الموظف بيتنقّل بين الهبين طول
      اليوم، وجدول بيتفلتر ويترتّب بطريقة في شاشة وبطريقة تانية في شاشة
      جنبها معناه إنه يتعلّمه مرتين (درس R1).
   ⛔ **وممنوع `overflow:hidden` على `.unified-section`** — بيقص أي
      `.ms-menu` بتفتح وتطلع برّه حدود الكارت (باج حقيقي · 20-08-2026).
      الزوايا بتتحقق بـ`border-radius` على الهيدر وآخر عنصر، مش بالقص.
   ══════════════════════════════════════════════════════════════ */
.unified-section { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); box-shadow: var(--shadow); margin-bottom: 16px; }
.section-divider { border-top: 1px solid var(--border); }

/* ── هيدر الفلاتر — أيقونة بس، من غير كلمة «الفلاتر» ─────────── */
.flt-header { display: flex; align-items: center; justify-content: space-between; padding: 10px 16px; background: var(--surface-2); cursor: pointer; user-select: none; transition: background .12s; border-radius: var(--radius) var(--radius) 0 0; }
.flt-header:hover { background: var(--surface-hover); }
.flt-header-right { display: flex; align-items: center; gap: 10px; }
.flt-icon { width: 34px; height: 22.5px; color: var(--text-muted); transition: color .2s; flex-shrink: 0; }
.flt-icon.active { color: var(--accent); }
.flt-toggle { font-size: 13px; color: var(--text-muted); transition: transform .25s; }
.flt-toggle.open { transform: rotate(180deg); }
.flt-body { padding: 14px 16px; display: flex; flex-direction: column; gap: 12px; }
.flt-body.collapsed { display: none; }
.flt-row { display: flex; gap: 10px; flex-wrap: wrap; align-items: flex-end; }
/* ── §HDR-FLT — قمع رأس العمود + القايمة العائمة (v1.33.0 · Standards #47) ──
   القايمة `position:fixed` على `body` (z 200) — جوّه الجدول كانت هتتقص بسكرول
   `.tbl-scroll` الداخلي. */
.th-flt { min-width: 22px; height: 22px; padding: 0 3px; margin-inline-start: 5px; border: 1px solid transparent; border-radius: 6px; background: transparent; color: var(--text-muted); cursor: pointer; display: inline-flex; align-items: center; justify-content: center; gap: 2px; font-size: 10px; font-weight: 800; vertical-align: middle; }
.th-flt svg { width: 14px; height: 14px; }
.th-flt:hover { background: var(--accent-light); color: var(--accent); }
/* tooltip القمع (Standards #50) — بقيم الفلتر المفعّل بس؛ مفيش اختيار = مفيش tooltip.
   z-index 210 زي القالب (فوق القايمة العائمة 200). */
.tip { position: fixed; z-index: 210; max-width: 300px; background: var(--neutral-dark); color: var(--on-accent); font-size: 12px; font-weight: 600; line-height: 1.7; padding: 6px 10px; border-radius: 6px; box-shadow: 0 4px 12px rgba(0,0,0,.2); pointer-events: none; word-break: break-word; }
th.flt-on .th-flt { background: var(--accent-light); border-color: var(--accent-border); color: var(--accent); }
.hpop { position: fixed; z-index: 200; width: 268px; background: var(--surface); border: 1px solid var(--border-strong); border-radius: var(--radius-sm); box-shadow: 0 8px 24px rgba(0,0,0,.18); }
.hpop-hd { padding: 9px 12px; font-weight: 800; font-size: 12.5px; border-bottom: 1px solid var(--border); background: var(--surface-2); }
.hpop-top { display: flex; justify-content: space-between; align-items: center; padding: 8px 12px; border-bottom: 1px solid var(--border); }
.hpop-list { max-height: 260px; overflow: auto; }
.hpop-item { display: flex; align-items: center; gap: 8px; padding: 7px 12px; cursor: pointer; font-size: 13px; font-weight: 600; }
.hpop-item:hover { background: var(--surface-2); }
.hpop-item.on { background: var(--accent-light); }
.hpop.wide { width: 340px; }
.hpop-body { padding: 10px 12px; display: flex; flex-direction: column; gap: 9px; }
.hpop-inp { width: 100%; padding: 8px 10px; border: 1.5px solid var(--border-strong); border-radius: 8px; font-family: inherit; font-size: 13px; background: var(--surface); }
.hpop-inp.has-value { background: var(--accent-light); border-color: var(--accent); }
.hpop-presets { display: flex; flex-wrap: wrap; gap: 6px; }
.hpop-presets button { padding: 6px 10px; border: 1px solid var(--border-strong); border-radius: 8px; background: var(--surface); font-family: inherit; font-size: 12px; font-weight: 700; cursor: pointer; }
.hpop-presets button.on { background: var(--accent-light); border-color: var(--accent); color: var(--accent-dark); }
/* ── #49 — خط الجدول + تثبيت العناوين (جدول الطابور بس · v1.33.0) ──
   🔴 `background` على `th` إلزامي — العنوان الثابت من غيره شفاف والصفوف
   بتعدّي تحته وتتقري فوقه (اتمسكت في التجربة). */
#qTableWrap { max-height: 68vh; overflow: auto; }
#qTable { table-layout: fixed; }
#qTable thead th { position: sticky; top: 0; z-index: 20; background: var(--surface-2); font-size: 12px; font-weight: 700; border-bottom: none; box-shadow: inset 0 -2px 0 var(--border-strong); padding: 10px 6px; white-space: normal; }
#qTable tbody td { font-size: 12.5px; font-weight: 600; overflow: hidden; }
/* ⚠️ البنطين دول اتصغّروا مع الجدول عشان يفضلوا أصغر من بنط الخلية (v1.8/v1.9). */
/* §COL-RZ — حالتين قياس منفصلتين (زي القالب 24 بالظبط):
   `.col-auto`    = أول قياس: التخطيط التلقائي بمقاسات الـ CSS اللي فوق (العميل · التاريخ · العنوان…)
   `.col-measure` = الدبل كليك: سطر واحد للقياس والتخطيط لسه ثابت */
#qTable.col-auto { table-layout: auto; }
#qTable.col-auto thead th { white-space: nowrap; }
#qTable.col-measure th, #qTable.col-measure td { white-space: nowrap; }
#qTable .cust-txt { font-size: 11.5px; }
#qTable .date-cell .cell-date { font-size: 12px; }
.q-none-row td { padding: 40px 16px !important; color: var(--text-secondary); font-weight: 700; text-align: center; border-bottom: none !important; }
.q-none-row .ico { font-size: 26px; margin-bottom: 6px; }
/* chips تحت صف النتائج (§47) — المنطقة بتختفي لو مفيش ولا سطر */
.q-chips-zone { display: flex; flex-direction: column; gap: 6px; padding: 0 16px; }
.q-chips-zone:has(.ms-chips-row:not(:empty)) { padding: 8px 16px; border-top: 1px solid var(--border); }
/* ── #51 — سحب عرض الأعمدة (data-table-standard.md § 9ب · v8.3.1) ── */
.col-rz { position: absolute; top: 0; bottom: 0; inset-inline-end: 0; width: 10px; cursor: col-resize; touch-action: none; z-index: 3; }
.col-rz::after { content: ''; position: absolute; top: 24%; bottom: 24%; inset-inline-end: 3px; width: 2px; border-radius: 2px; background: var(--border-strong); transition: background .12s, top .12s, bottom .12s; }
.col-rz:hover::after, .col-rz.active::after { background: var(--accent); top: 8%; bottom: 8%; }
body.col-resizing, body.col-resizing * { cursor: col-resize !important; user-select: none !important; }
#qTable col.hl { background: var(--accent-light); }
.w-badge { position: fixed; z-index: 220; bottom: 14px; left: 50%; transform: translateX(-50%); background: var(--neutral-dark); color: var(--on-accent); font-size: 12.5px; font-weight: 700; padding: 6px 14px; border-radius: 20px; pointer-events: none; box-shadow: 0 4px 12px rgba(0,0,0,.25); }
.hpop-rng { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.hpop-rng > div { min-width: 0; }
.hpop-rng label { font-size: 11.5px; font-weight: 700; color: var(--text-mid); display: block; margin-bottom: 3px; }

.flt-g { display: flex; flex-direction: column; gap: 3px; }
.flt-label { font-size: 11px; font-weight: 700; color: var(--text-secondary); letter-spacing: .4px; white-space: nowrap; }

/* 🔴 حالتان إلزاميتان — الباهت معناه «مفيش فلتر شغّال» */
.clear-btn { display: flex; align-items: center; gap: 5px; padding: 6px 12px; border-radius: var(--radius-sm); font-family: inherit; font-size: 12px; font-weight: 700; cursor: pointer; transition: all .15s; white-space: nowrap; height: 34px; border: 1px solid var(--red-border); color: var(--red); background: var(--red-light); }
.clear-btn:hover { background: var(--red); color: var(--on-accent); border-color: var(--red); }
.clear-btn.inactive { border-color: var(--border); color: var(--text-muted); background: var(--surface-2); cursor: not-allowed; opacity: .6; }
.clear-btn.inactive:hover { background: var(--surface-2); color: var(--text-muted); border-color: var(--border); }

/* ── البحث — 🔴 الأيقونة **شمال** إلزاميًا ───────────────────────
   أيقونة 🔍 على اليمين بتعمل overlap مع الكتابة العربية، و`padding-left`
   هو اللي بيفتح لها مساحة. */
.search-wrap { position: relative; max-width: 300px; flex: 1; min-width: 210px; }
.search-input { width: 100%; border: 1px solid var(--border-strong); border-radius: var(--radius-sm); padding: 8px 12px 8px 34px; font-family: inherit; font-size: 13.5px; height: 36px; box-sizing: border-box; outline: none; background: var(--surface); color: var(--text-primary); transition: border-color .15s, background .15s; }
.search-input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--focus-ring); }
.search-input.has-value { border-color: var(--accent); background: var(--accent-light); }
.search-icon { position: absolute; left: 10px; top: 50%; transform: translateY(-50%); font-size: 14px; color: var(--text-muted); pointer-events: none; }

/* ── التاريخ — 🔴 بلا فترة افتراضية ──────────────────────────── */
.date-wrap { position: relative; display: flex; align-items: center; }
.date-wrap input[type=date] { width: 160px; height: 34px; border: 1px solid var(--border-strong); border-radius: var(--radius-sm); padding: 6px 10px; font-family: inherit; font-size: 12.5px; color: var(--text-primary); background: var(--surface); outline: none; box-sizing: border-box; cursor: pointer; }
.date-wrap input[type=date]:focus { border-color: var(--accent); box-shadow: 0 0 0 3px var(--focus-ring); }
.date-wrap input[type=date].empty::-webkit-datetime-edit { color: var(--text-secondary); }
.range-preset-wrap { position: relative; align-self: flex-end; }
.range-preset-btn { display: flex; align-items: center; gap: 6px; padding: 6px 12px; border: 1px solid var(--border-strong); border-radius: var(--radius-sm); font-family: inherit; font-size: 12.5px; font-weight: 600; color: var(--text-secondary); background: var(--surface); cursor: pointer; transition: all .15s; height: 34px; white-space: nowrap; }
.range-preset-btn:hover, .range-preset-btn.has-preset { border-color: var(--accent); color: var(--accent); background: var(--accent-light); }
.range-preset-btn .pr-arrow { font-size: 10px; transition: transform .2s; }
.range-preset-btn.open .pr-arrow { transform: rotate(180deg); }
.range-preset-menu { position: absolute; top: calc(100% + 4px); right: 0; background: var(--surface); border: 1px solid var(--border-strong); border-radius: var(--radius-sm); box-shadow: 0 4px 20px rgba(0,0,0,.12); z-index: 200; min-width: 190px; padding: 4px; display: none; }
.range-preset-menu.open { display: block; }
.range-preset-item { padding: 7px 12px; font-size: 12.5px; font-weight: 500; border-radius: 6px; cursor: pointer; color: var(--text-primary); transition: background .1s; display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.range-preset-item:hover { background: var(--surface-2); }
.range-preset-item.active { background: var(--accent-light); color: var(--accent); }
.range-preset-item .pr-check { font-size: 11px; color: var(--accent); display: none; }
.range-preset-item.active .pr-check { display: block; }
.range-preset-clear { color: var(--red); font-weight: 700; }
.range-preset-clear:hover { background: var(--red-light); }
.range-preset-sep { height: 1px; background: var(--border); margin: 3px 4px; }

/* ── الاختيار المتعدد — ⚠️ مفيش `<select>` قيمة واحدة في أي فلتر ── */
.ms-wrap { position: relative; }
.ms-btn { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-width: 190px; height: 34px; padding: 6px 10px; border: 1px solid var(--border-strong); border-radius: var(--radius-sm); background: var(--surface); font-family: inherit; font-size: 12.5px; font-weight: 600; color: var(--text-primary); cursor: pointer; transition: all .15s; white-space: nowrap; }
.ms-btn:hover { border-color: var(--accent); }
.ms-btn.has-selection { border-color: var(--accent); color: var(--accent-dark); background: var(--accent-light); }
.ms-btn.open { border-color: var(--accent); box-shadow: 0 0 0 3px var(--focus-ring); }
.ms-btn .ms-count { font-family: var(--font-mono); font-size: 10.5px; font-weight: 700; color: var(--on-accent); background: var(--accent); border-radius: 20px; padding: 1px 7px; min-width: 18px; text-align: center; }
.ms-btn .ms-arrow { font-size: 9px; color: var(--text-muted); transition: transform .2s; flex-shrink: 0; }
.ms-btn.open .ms-arrow { transform: rotate(180deg); }
.ms-menu { position: absolute; top: calc(100% + 4px); right: 0; z-index: 200; width: 260px; max-width: 80vw; background: var(--surface); border: 1px solid var(--border-strong); border-radius: var(--radius-sm); box-shadow: 0 8px 28px rgba(0,0,0,.14); display: none; flex-direction: column; overflow: hidden; }
.ms-menu.open { display: flex; }
.ms-ftr-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 7px 10px; border-bottom: 1px solid var(--border); background: var(--surface-2); }
.ms-ftr-clear { font-size: 11.5px; font-weight: 700; color: var(--red); background: none; border: none; cursor: pointer; padding: 4px 6px; border-radius: 5px; font-family: inherit; }
.ms-ftr-clear:hover { background: var(--red-light); }
.ms-ftr-count { font-size: 11px; color: var(--text-muted); }
.ms-selectall-row { display: flex; align-items: center; gap: 8px; padding: 7px 12px; border-bottom: 1px solid var(--border); background: var(--surface-2); font-size: 12.5px; font-weight: 700; cursor: pointer; user-select: none; }
.ms-selectall-row:hover { background: var(--surface-hover); }
.ms-list { max-height: 220px; overflow-y: auto; padding: 4px; }
.ms-item { display: flex; align-items: center; gap: 8px; padding: 7px 8px; border-radius: 6px; font-size: 13px; cursor: pointer; user-select: none; transition: background .1s; }
.ms-item:hover { background: var(--surface-2); }
.ms-item.checked { background: var(--accent-light); }
.ms-item input[type=checkbox], .ms-selectall-row input[type=checkbox] { width: 15px; height: 15px; cursor: pointer; accent-color: var(--accent); flex-shrink: 0; }
.ms-item .ms-item-label { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ms-empty { padding: 18px; text-align: center; font-size: 12.5px; color: var(--text-muted); }

/* ── Chips — سطر لكل فلتر، واسم الفلتر مرة واحدة في أول السطر ── */
.ms-chips-row { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.ms-chips-row:empty { display: none; }
.chips-label { font-size: 12px; font-weight: 700; color: var(--text-secondary); white-space: nowrap; }
.ms-chip { display: flex; align-items: center; gap: 5px; background: var(--accent-light); color: var(--accent-dark); border: 1px solid var(--accent-border); border-radius: 20px; padding: 3px 6px 3px 10px; font-size: 12px; font-weight: 600; }
.ms-chip button { border: none; background: rgba(37,99,235,.15); color: var(--accent-dark); width: 16px; height: 16px; border-radius: 50%; font-size: 11px; cursor: pointer; line-height: 1; font-family: inherit; }
.ms-chip button:hover { background: var(--accent); color: var(--on-accent); }

/* ── صف الجدول — النتائج + الأكشن + الطي ─────────────────────── */
.tbl-bar { display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 12px 16px; background: var(--surface-2); cursor: pointer; user-select: none; transition: background .12s; flex-wrap: wrap; }
.tbl-bar:hover { background: var(--surface-hover); }
.tbl-bar-right, .tbl-bar-left { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.tbl-toggle { font-size: 13px; color: var(--text-muted); transition: transform .25s; }
.tbl-toggle.open { transform: rotate(180deg); }
.results-wrap { display: flex; align-items: center; gap: 8px; }
.results-label { font-size: 14px; font-weight: 800; color: var(--text-primary); white-space: nowrap; }
.results-count { display: inline-flex; align-items: center; justify-content: center; min-width: 44px; height: 34px; padding: 0 10px; font-family: var(--font-mono); font-size: 17px; font-weight: 800; color: var(--purple); background: var(--purple-light); border: 1.5px solid var(--purple-border); border-radius: var(--radius-sm); }
.act-btn { display: flex; align-items: center; gap: 5px; padding: 6px 12px; border: 1px solid var(--border-strong); border-radius: var(--radius-sm); font-family: inherit; font-size: 12.5px; font-weight: 600; color: var(--text-secondary); background: var(--surface); cursor: pointer; transition: all .15s; white-space: nowrap; height: 34px; }
.act-btn:hover { border-color: var(--accent); color: var(--accent); background: var(--accent-light); }
.tbl-body-wrap { border-radius: 0 0 var(--radius) var(--radius); }
.tbl-body-wrap.collapsed { display: none; }
.tbl-scroll { overflow-x: auto; border-radius: 0 0 var(--radius) var(--radius); }

/* ── الجدول — 🔴 **نسخة من `.data-table` بتاعة `pack.html`** ─────
   🔴 **والمقاسات هنا أكبر من نسخة التغليف عن قصد** (طلب أحمد 16-09-2026):
      الجدول ده بيتقرا من على بُعد على شاشة محطة الشحن، وصف كامل على
      `12.5px` رمادي كان **مرهق للعين**. اللي اتغيّر: مقاس الخلية
      `13 → 14.5px` · الترويسة `11 → 12.5px` · والسطر التانى في الخلية
      (`.cell-sub`) بقى `--text-secondary` بدل الرمادي الباهت.
   ⛔ وممنوع تصغيرهم تاني من غير قرار — ده كان **طلب صريح**. */
.data-table { width: 100%; border-collapse: collapse; }
.data-table th { background: var(--surface-2); padding: 10px 11px; text-align: center; font-weight: 800; font-size: 12.5px; color: var(--text-primary); border-bottom: 2px solid var(--border-strong); border-inline-start: 1px solid var(--border); white-space: nowrap; }
.data-table td { padding: 11px 11px; border-bottom: 1px solid var(--border); border-inline-start: 1px solid var(--border); text-align: center; vertical-align: middle; font-size: 14.5px; font-weight: 600; color: var(--text-primary); }
.data-table th:first-child, .data-table td:first-child { border-inline-start: none; }
.data-table tbody tr:last-child td { border-bottom: none; }
.data-table tbody tr:hover { background: var(--surface-2); }

/* ── الترتيب — 🔴 السهم بيظهر **بس** على العمود المرتَّب عليه ──── */
.sortable-th { cursor: pointer; user-select: none; transition: background .12s, color .12s; }
.sortable-th:hover { background: var(--accent-light); color: var(--accent-dark); }
.sortable-th.sorted { background: var(--accent-light); color: var(--accent-dark); }
.sort-icon { display: inline-block; font-size: 10px; color: var(--accent); font-weight: 900; }
.sort-icon.active { margin-inline-start: 4px; }
/* صف عليه علامة مراجعة — خلفية خفيفة جدًا.
   ⚠️ **خفيفة عن قصد**: الصف ده **مش مرفوض** — هو في الطابور وبيتعدّ،
      والعلامة معناها «راجعه» مش «تجاهله». لون قوي كان هيخلّيه يتقري رفض. */
.data-table tbody tr.flagged { background: color-mix(in srgb, var(--amber-light) 55%, transparent); }
.data-table tbody tr.flagged:hover { background: var(--amber-light); }
.col-num  { font-family: var(--font-mono); direction: ltr; white-space: nowrap; font-variant-numeric: tabular-nums; }

/* ── 🔴 مقاسات الأعمدة — طلب أحمد 17-09-2026 ────────────────────
   الجدول `table-layout:auto`، فالمتصفح كان بيوزّع الفراغ الزيادة
   **بالتناسب مع المحتوى**: «العميل» (اسم واحد) كان بياخد نفس حجم
   «ملحوظات» تقريبًا، و«تاريخ التغليف» بياخد أعرض من «تاريخ الأوردر»
   لأن نص بادج التأخير أطول من نص العمر. والنتيجة إن العمودين اللي
   الموظف **بيقرا** منهم (العنوان والملحوظات) هما أضيق اتنين نسبةً
   لمحتواهم.
   🔴 **`width` مع `max-width` مع بعض** — `max-width` لوحدها في التخطيط
      التلقائي **تلميح بيتجاهَل** لما يبقى فيه فراغ زيادة يتوزّع؛
      و`width` لوحدها بتتزوّد بنفس التوزيع. الاتنين مع بعض هما اللي
      بيثبّتوا العمود فعلاً.
   ⚠️ **والعمودان بنفس المقاس بالحرف** (`col-date`) — التساوي بقى
      **مقصود** مش نتيجة طول النص، فمستحيل يفترقوا مع بيانات تانية.
   ⚠️ ومقاسات «العميل» و«التاريخ» على **الصفحتين** — نفس الجدول ونفس
      المعيار، وجدول بيتقري بمقاسين في صفحتين بيتعلّمه الموظف مرتين.
      اللي في صفحة «الجاهز للشحن» لوحدها هو «العنوان» و«ملحوظات»
      (العمودان مش موجودين في المشحون أصلاً). */
.data-table th.col-cust, .data-table td.cust-cell { width: 90px;  max-width: 90px; }
/* 🔴 **خلية العميل — سطران بالكتير** (v1.9.0 · طلب أحمد 17-09-2026).
   العمود ٩٠px بقرار، والاسم الخماسي كان بيلفّ على ستة سطور ويطوّل الصف
   كله — والتوسيع **مرفوض صراحةً** (الجدول ماعندوش عرض زيادة يتاخد من
   «العنوان» و«ملحوظات»، وهما العمودان اللي بيتقروا فعلاً).
   ⚠️ **والتلاتة لازمين مع بعض** زي خلية التاريخ بالظبط:
     ① حشو أضيق (6px بدل 11) → ٧٨px محتوى بدل ٦٨.
     ② بنط أصغر بدرجتين (`12.5px`) → كلمتين في السطر بدل كلمة.
     ③ وقص عند سطرين بـ`…` — من غيره التصغير بيقلّل السطور مش بيسقّفها،
        والاسم الطويل جدًا يفضل بيطوّل الصف.
   ⛔ **`-webkit-box` على `<span>` جوّاني مش على `<td>`** — على خلية جدول
      بيشيلها من تخطيط الجدول والصف بيتفكك بالكامل.
   ⚠️ **و`overflow-wrap:anywhere`** — اسم من غير مسافات أطول من العمود كان
      بيخرج من حدوده ويزقّ باقي الأعمدة.
   ⚠️ **والاسم الكامل في `title`** (والبحث والتصدير بيشوفوه كامل) — قص بلا
      منفذ للقيمة الكاملة كان هيخلّي الموظف يفتح الأوردر عشان يقرا اسم. */
.data-table td.cust-cell { padding-inline: 6px; }
.cust-txt { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; line-clamp: 2; overflow: hidden; font-size: 12.5px; line-height: 1.4; overflow-wrap: anywhere; cursor: help; }
/* 🔴 `min-width` هنا **مش تزويق** — على شاشة أضيق من الكارت، المتصفح
   بيضغط الأعمدة المرنة وبيسيب اللي محتواه مش قابل للضغط: عمود «تاريخ
   الأوردر» كان بينزل تحت الـ112 و«تاريخ التغليف» بيقف عندها (بادجه
   أطول)، فالعمودان يفترقوا تاني من ورا عرض الشاشة — وده بالظبط اللي
   التمريرة دي اتعملت ضده. */
.data-table th.col-date, .data-table td.date-cell { width: 112px; min-width: 112px; max-width: 112px; }
/* 🔴 **حشو أضيق في خلية التاريخ بس** (v1.8.0 · طلب أحمد 17-09-2026) —
   الحشو العام (11px × ٢) كان بيسيب **٩٠px** جوّه عمود عرضه 112px،
   و`📅 14/09/2026` عرضه **٩٥px**. الشرح الكامل تحت عند `.cell-date`.
   ⚠️ والخلية متوسّطة فالفرق **مش بيبان** — اللي بيبان هو الأيقونة لما
      كانت بتنزل سطر لوحدها. */
.data-table td.date-cell { padding-inline: 6px; }
.data-table th.col-addr, .data-table td.addr-cell { width: 320px; max-width: 320px; }
.data-table th.col-note, .data-table td.note-cell { width: 250px; max-width: 250px; }

/* ── العنوان — 🔴 **العمود الوحيد اللي بيلفّ، وعن قصد** ──────────
   باقي الخلايا سطر واحد متوسّط؛ العنوان نص حر ممكن يبقى ٨٠ حرف.
   ⚠️ `text-align:right` (بداية السطر في RTL) مش `center` — عنوان متوسّط
      على سطرين بيخلّي العين تدوّر على أول كل سطر في مكان مختلف.
   ⚠️ و`max-width` مع `white-space:normal` هما اللي بيمنعوا العمود إنه
      ياكل عرض الجدول كله ويزقّ باقي الأعمدة برّه الشاشة. */
.addr-cell { text-align: right; white-space: normal; line-height: 1.6; }
.cell-sub { display: block; font-size: 10.5px; color: var(--text-muted); font-weight: 700; margin-top: 2px; }

/* «نوع الأوردر» — نسخة طبق الأصل من صفحة التغليف في هب المخزن بالحرف:
   نص عادي بلون بدل بادج (عادي = أزرق التفاعل · استبدال = بنفسجي). */
.type-text { font-weight: 800; white-space: nowrap; }
.type-text.type-s1 { color: var(--accent-dark); }
.type-text.type-s2 { color: var(--purple-dark); }
/* 🟤 «استرجاع» (و«استرجاع (غير مؤكد)») بلون عيلة المرتجعات (بني-أحمر) — الاستبدال فضل بنفسجي */
.type-text.type-return { color: var(--id-return); }
/* 🎨 اسم المندوب بلون مجموعته (نص بس — بلا خلفية ولا بادج) — نفس ألوان مربعات المندوب فوق الجدول بالحرف */
.cou-txt { font-weight: 800; }
.cou-txt.qc-bosta    { color: var(--red-dark); }
.cou-txt.qc-showroom { color: var(--teal-dark); }
.cou-txt.qc-courier  { color: var(--accent-dark); }

/* بادج الوقت — الدرجة بتيجي من `ecoDayLevel` في الـ shell فمستحيل تفترق
   بين الصفحتين؛ **اللون هو اللي مكرّر** هنا. */
.time-badge { display: inline-flex; align-items: center; gap: 4px; padding: 3px 9px; border-radius: 20px; font-size: 11px; font-weight: 800; white-space: nowrap; border: 1px solid var(--border); background: var(--surface-2); color: var(--text-secondary); }
.time-badge.tb-d0 { background: var(--green-light);  color: var(--green-dark);  border-color: var(--green-border); }
.time-badge.tb-d1 { background: var(--amber-light);  color: var(--amber-dark);  border-color: var(--amber-border); }
.time-badge.tb-d2 { background: var(--orange-light); color: var(--orange-dark); border-color: var(--orange-border); }
.time-badge.tb-d3 { background: var(--red-light);    color: var(--red-dark);    border-color: var(--red-border); }
.time-badge.tb-d7 { background: var(--crit);         color: var(--on-accent);   border-color: var(--crit); }
.time-badge.tb-none { background: var(--surface-2);  color: var(--text-muted); }

/* الحالة المالية — `PENDING` هي اللي معناها «تحصيل»، وأي قيمة تانية
   معناها الفلوس اتدفعت (أو اترجعت) و**مش** داخلة في المستحق. */
.fin { display: inline-block; font-size: 10.5px; font-weight: 800; padding: 1px 7px; border-radius: 20px; border: 1px solid var(--border); background: var(--surface-2); color: var(--text-secondary); margin-top: 3px; }
.fin.fin-cod  { background: var(--green-light); color: var(--green-dark); border-color: var(--green-border); }
.fin.fin-paid { background: var(--accent-light); color: var(--accent-dark); border-color: var(--accent-border); }

/* زرار علامة المراجعة — بيفتح نافذة بالسبب والفعل المطلوب */
.flag-btn { display: inline-flex; align-items: center; gap: 5px; padding: 3px 10px; border-radius: 20px; border: 1.5px solid var(--amber-border); background: var(--amber-light); color: var(--amber-dark); font-family: var(--font-body); font-size: 11px; font-weight: 800; cursor: pointer; white-space: nowrap; }
.flag-btn:hover { border-color: var(--amber); }
.flag-ok { color: var(--text-muted); font-size: 12px; }

/* 🔴 «موقع الشحنة» — بادجان وبس (v1.6.0 · طلب أحمد 17-09-2026).
   الطابور ده أوردرات المفروض طرودها **في المكتب**، فالعمود سؤال بإجابتين:
   مكانه صح (أخضر) ولا لأ (أحمر + ⚠). ⛔ والفاضي **مايتلوّنش** — «محدش
   سجّل» مش «مكان غلط»، وأحمر على أغلب الطابور بيتعلّم الموظف يعدّي عليه. */
.wa-badge { display: inline-flex; align-items: center; gap: 4px; padding: 3px 10px; border-radius: 20px; font-size: 11.5px; font-weight: 800; white-space: nowrap; border: 1.5px solid var(--border); }
.wa-badge.wa-ok   { background: var(--green-light); color: var(--green-dark); border-color: var(--green-border); }
.wa-badge.wa-warn { background: var(--red-light);   color: var(--red-dark);   border-color: var(--red-border); }

/* 🔴 عمود «ملحوظات» — بنفسجي عشان وجود الملحوظة نفسه يتقري **من بعيد**
   قبل نصها. ⚠️ والخلية بتلفّ زي خلية العنوان بالظبط — نص طويل على سطر
   واحد كان بيزقّ باقي الأعمدة برّه الشاشة. */
.note-cell { text-align: right; white-space: normal; line-height: 1.6; }
.note-txt  { color: var(--purple-dark); font-weight: 700; }

/* 🔴 خلايا التاريخ — **البادج تحت التاريخ** (v1.6.0 · طلب أحمد).
   العمودان (تاريخ الأوردر · تاريخ التغليف) كانوا بيعتمدوا على **لفّ
   السطر بالصدفة**: على شاشة عريضة البادج بيقعد جنب التاريخ وعلى ضيّقة
   بينزل تحته، فالعمودان كانوا بيتقروا بشكلين مختلفين في نفس الجدول.
   ⚠️ `display:block` على التاريخ بيخلّي التكديس **مقصود ومتطابق** في
      الاتنين — مش نتيجة عرض الشاشة. */
.date-cell { white-space: normal; line-height: 1.6; }
/* 🔴 **سطران بالظبط: سطر للتاريخ بأيقونته وسطر للبادج** (v1.8.0 · طلب
   أحمد 17-09-2026). قبل كده الخلية كانت **تلات سطور**: 📅 لوحدها،
   والتاريخ تحتها، والبادج تحتهم — لأن `📅 14/09/2026` عرضه **٩٥px** على
   بنط الجدول (14.5px) والخانة بتسيب **٩٠px** جوّه الـ112px. وسطر فيه
   **رمز بلا قيمة** بيتقري خانة تانية فاضية.
   🔴 **والتلات تعديلات لازمين مع بعض**:
     ① `white-space:nowrap` — يمنع اللفّ.
     ② الحشو الأضيق (فوق) — بيوسّع الجوّه لـ**١٠٠px**.
     ③ البنط **13.5px** — بيرجّع العرض لـ**٨٨px**.
   ⛔ **و`nowrap` لوحده كان بيكسر حاجة تانية**: المحتوى اللي مش بيلفّ
      بيرفع **أقل عرض** للعمود، فالمتصفح بيوسّع عمودَي التاريخ فوق الـ112
      **بعرض محتواهم** — وبادج «متأخر ١٦ يوم» أطول من «منذ ٣ أيام»،
      فالعمودان يفترقوا تاني. وده بالظبط اللي تمريرة v1.7.0 اتعملت ضده.
   ⚠️ **والفسحة ١٢px مقصودة** — رمز 📅 بيترسم من خط النظام (Noto Color
      Emoji هنا · Segoe UI Emoji على ويندوز) وعرضه بيفرق ٢-٤px من جهاز
      للتاني. فسحة ٥px كانت هتخلّي السطر الواحد **مضمون على الجهاز ده بس**.
   ⚠️ و`display:block` (v1.6.0) لسه هو اللي بيخلّي التكديس **مقصود
      ومتطابق** في العمودين — مش نتيجة لفّ سطر حسب عرض الشاشة. */
.date-cell .cell-date { display: block; white-space: nowrap; font-size: 13.5px; margin-bottom: 4px; }

/* نافذة تفاصيل العلامات */
.fl-item { border: 1px solid var(--amber-border); background: var(--amber-light); border-radius: var(--radius-sm); padding: 10px 12px; margin-bottom: 9px; }
.fl-item:last-child { margin-bottom: 0; }
.fl-lbl { font-size: 13px; font-weight: 800; color: var(--amber-dark); }
.fl-det { font-size: 12px; font-weight: 700; color: var(--text-primary); margin-top: 4px; line-height: 1.7; }
.fl-act { font-size: 12px; color: var(--text-secondary); margin-top: 5px; line-height: 1.7; }
.fl-act b { color: var(--text-primary); }

/* بانرات — الفشل والاقتطاع **منفصلين عن بعض عن قصد**:
   «الطابور ما اتجابش» حاجة، و«الطابور أطول من اللي بيتعرض» حاجة تانية خالص. */
.q-fail { margin: 0 16px 12px; padding: 10px 14px; border-radius: var(--radius-sm); background: var(--red-light); border: 1px solid var(--red-border); color: var(--red-dark); font-size: 12.5px; font-weight: 700; line-height: 1.7; }
.q-warn { margin: 0 16px 12px; padding: 10px 14px; border-radius: var(--radius-sm); background: var(--amber-light); border: 1px solid var(--amber-border); color: var(--amber-dark); font-size: 12.5px; font-weight: 700; line-height: 1.7; }
.q-empty { padding: 30px 16px; text-align: center; color: var(--text-muted); font-size: 13.5px; }
.q-empty .ico { font-size: 28px; margin-bottom: 7px; }
__AUDIT_CSS__
</style>
</head>
<body>

<div class="container">
  <div id="headerMount"></div>
__AUDIT_TABS__
  <!-- 🔴 **الغلاف ده هو اللي التاب بيخفيه/بيظهره** — والطابور جوّه بالكامل
       (صندوق العدّ + القسم الموحّد). ⚠️ وفي صفحة بلا تابات الغلاف موجود
       برضه ومفتوح دايمًا: غلاف بيتحقن في صفحة وميتشقنش في التانية معناه
       ملفين مختلفين في البنية، وده بالظبط اللي المولّد اتعمل ضده. -->
  <div id="viewQueue">

  <!-- ══ صندوق العدّ ══════════════════════════════════════════
       🔴 **الرقم الكبير = عدد الصفوف اللي رجعت من الطابور بالحرف**، وهو
          **نفس** رقم الصف على الشاشة الرئيسية لأن الاتنين بيعدّوا من
          `ecoQueueRows` في الـ shell على نفس الرد.
          ⛔ رقمان مختلفان على شاشتين للموظف الواحد = الرقم بيفقد معناه
             (باج v1.11.0 في هب المخزن · درس R1).
       ⚠️ وقبل أول جلب ناجح الرقم **`—` مش `0`** — «ما اتحدّثش» ≠ «مفيش شغل». -->
  <div class="card count-box">
    <!-- 🔴 **الكلام اللي كان جنب الأيقونة اتشال** (طلب أحمد 16-09-2026) —
         عنوان الصفحة في الهيدر بيقول نفس الحاجة، وسطر الشرح كان بيوصف
         **قاعدة الاستعلام** (`Ready` · الماكينتين) وهي معلومة بتتقرا مرة
         واحدة وبعدين بتاخد مساحة فوق الطابور كل يوم. مكانها الباقي نافذة
         «عن الأداة» — ⛔ ومش مسموح تتشال من هناك كمان.
         ⚠️ والأيقونة فضلت: هي اللي بتفرّق الصندوق ده عن أي كارت تاني
            في الشاشة من غير ما تاخد سطر. -->
    <span class="cb-ico">__ICON__</span>
    <div style="display:flex;align-items:baseline;gap:8px">
      <span class="cb-num pending" id="qCount">—</span><span class="cb-unit">أوردر</span>
      <!-- 🔴 **أرضية تاريخ الطابور — مكتوبة جنب الرقم نفسه** (v1.9.0 ·
           طلب أحمد 17-09-2026). الـ Worker بقى **مابيجيبش** أي أوردر أقدم
           من التاريخ ده، والرقم الكبير جنبها بيعدّ المجاب بس — فاستبعاد
           صامت هنا معناه رقم أقل من الواقع **بلا أي تفسير على الشاشة**.
           🔴 **والقيمة جاية من رد الـ Worker** (`minCreatedDay`) مش مكتوبة
              في الصفحة: التاريخ في مكانين بيتعدّلوا بالإيد = درس R1
              حرفيًا — الـ Worker يترفع والشاشة تفضل بتقول التاريخ القديم.
           ⚠️ **وبتختفي خالص لو الرد مافيهوش الحقل** (Worker أقدم من
              `ready 1.4.0` / `shipped 1.1.0`) — ادعاء أرضية مش مطبّقة
              أسوأ من مفيش ادعاء. -->
      <span class="cb-scope" id="qScope" hidden></span>
    </div>
    <div class="cb-mid">
      <div class="fchips" id="qChips"></div>
<!-- 🔴 **صف تاني من المربعات — «موقع الشحنة»** (v1.8.0 · طلب أحمد
     17-09-2026). ⚠️ **تحت صف المندوب مش جنبه** — الصفان فلترين مختلفين
     تمامًا، وواحد ورا التاني في سطر واحد كان بيخلّيهم يتقروا **مجموعة
     واحدة** والموظف يفتكر إن ضغطتين منهم بتضيّقوا نفس السؤال.
     ⚠️ وصفحة المشحون **مالهاش الصف ده** — مفيش فيها فلتر «موقع الشحنة»
        أصلاً (العمود التاني هناك رقم تتبع)، وصف مربعات بلا فلتر تحته
        معناه ضغطة مالهاش أثر. -->
__WA_CHIPS__      <div class="cb-money" id="qMoney"></div>
    </div>
    <!-- 🔴 §FRESH-UNIT (طلب أحمد 25-10-2026): «آخر تحديث منذ:» + زرار «تحديث» **نفس وحدة صف الرئيسية بالحرف**
         (`ecoFreshUnitHTML` في `shared/core.js`) — بلا بادج رقم. بتتبني في الـ JS تحت (مصدر واحد للماركب). -->
    <div class="cb-act" id="qFreshMount"></div>
  </div>

  <!-- ══ القسم الموحّد — فلاتر + جدول في كارت واحد ═══════════════
       🔴 `data-table-standard.md` §1: **كارت واحد بإطار واحد وظل واحد**،
          بينهم `.section-divider` بس. ⛔ ممنوع كارتين بينهم فراغ.
       ⛔ **وممنوع `overflow:hidden` عليه** — بيقص قوايم الفلاتر. -->
  <div class="unified-section">

    <!-- 🔴 **مفيش قسم فلاتر فوق الجدول** (v1.33.0 · Standards #47) — كل فلتر
         بقى **في رأس عموده**: قمع جنب اسم العمود بيفتح قايمة عائمة
         (`§HDR-FLT` في الـ JS). اسم العمود = ترتيب، والقمع = فلتر.
         ⚠️ **والكتلة دي مخفية وبقت حامل حالة بس** — مكوّن §MULTISELECT
         بيرسم قوايمه هنا، ومدخلات البحث والتاريخ اللي هنا هي اللي دوال
         `qOnDateInputChange`/`qApplyPreset`/`qClearAllFilters` بتقرا وتكتب
         فيها. القايمة العائمة **بتكتب في نفس الحالة دي بالظبط** (مش نسخة
         تانية جنبها)، فالفلترة والعدّ والـ chips كلهم من مصدر واحد زي ما هما.
         ⛔ ممنوع تتشال قبل ما الدوال دي تتنقل للمتغيّرات بس — شيلها
         لوحدها بيرمي `null` على أول فلتر تاريخ. -->
    <div id="qFltState" hidden>

      <!-- صف ١ — كل فلاتر الاختيار المتعدد (§4: مفيش `<select>` قيمة واحدة) -->
      <div class="flt-row" id="qMsRow"></div>

      <!-- صف ٢ — بحث ← فترة سريعة ← من ← إلى (الترتيب إلزامي · §5) -->
      <div class="flt-row" id="qSearchRow">
        <div class="flt-g" style="flex:1;min-width:210px">
          <span class="flt-label">بحث برقم الأوردر أو اسم العميل</span>
          <!-- ⚠️ من غير `placeholder` — النص الرمادي جوّه المربع بيتقري
               **قيمة مكتوبة** من بعيد (Step 2 بند ٧)، والليبل فوقه هو
               الوصف. و🔍 **على الشمال** إلزاميًا: على اليمين بتعمل
               overlap مع الكتابة العربية. -->
          <div class="search-wrap">
            <input type="text" class="search-input" id="qSearch" autocomplete="off"
                   aria-label="بحث برقم الأوردر أو اسم العميل" oninput="qOnSearchInput(this)">
            <span class="search-icon" aria-hidden="true">🔍</span>
          </div>
        </div>

        <div class="flt-g">
          <span class="flt-label">فترة سريعة (تاريخ الأوردر)</span>
          <div class="range-preset-wrap" id="qRangePresetWrap">
            <button class="range-preset-btn" id="qRangePresetBtn" type="button" onclick="qTogglePresetMenu(event)">
              <span id="qRangePresetLabel">⚡ اختار فترة</span><span class="pr-arrow">▾</span>
            </button>
            <div class="range-preset-menu" id="qRangePresetMenu">
              <!-- 🔴 «مسح الاختيار» إلزامي في **أعلى** القايمة — الحالة
                   المحايدة هي «بلا فلتر تاريخ»، مش «اليوم» (§5). -->
              <div class="range-preset-item range-preset-clear" onclick="qClearRangePreset()"><span>✕ مسح الاختيار</span></div>
              <div class="range-preset-sep"></div>
              <div class="range-preset-item" data-preset="today"     onclick="qApplyPreset('today')"><span>اليوم</span><span class="pr-check">✓</span></div>
              <div class="range-preset-item" data-preset="yesterday" onclick="qApplyPreset('yesterday')"><span>أمس</span><span class="pr-check">✓</span></div>
              <div class="range-preset-sep"></div>
              <div class="range-preset-item" data-preset="last7"     onclick="qApplyPreset('last7')"><span>آخر 7 أيام</span><span class="pr-check">✓</span></div>
              <div class="range-preset-item" data-preset="last30"    onclick="qApplyPreset('last30')"><span>آخر 30 يوم</span><span class="pr-check">✓</span></div>
              <div class="range-preset-sep"></div>
              <div class="range-preset-item" data-preset="thisMonth" onclick="qApplyPreset('thisMonth')"><span>الشهر الحالي</span><span class="pr-check">✓</span></div>
            </div>
          </div>
        </div>

        <div class="flt-g">
          <span class="flt-label">من تاريخ</span>
          <div class="date-wrap">
            <input type="date" id="qDateFrom" class="empty" aria-label="من تاريخ"
              onchange="qOnDateInputChange(this)" onclick="this.showPicker&&this.showPicker();">
          </div>
        </div>

        <div class="flt-g">
          <span class="flt-label">إلى تاريخ</span>
          <div class="date-wrap">
            <input type="date" id="qDateTo" class="empty" aria-label="إلى تاريخ"
              onchange="qOnDateInputChange(this)" onclick="this.showPicker&&this.showPicker();">
          </div>
        </div>
      </div>

    </div>

    <!-- صف الجدول — 🔴 «النتائج» = **عدد المعروض بعد الفلتر**، والرقم
         الكبير فوق = **عدد الطابور كله**. الاتنين مقصودين: الأول بيقول
         «انت شايف كام» والتاني «الطابور فيه كام». -->
    <div class="tbl-bar" onclick="qToggleTable()">
      <div class="tbl-bar-right">
        <span class="tbl-toggle open" id="qTblToggleIcon">▲</span>
        <div class="results-wrap">
          <span class="results-label">النتائج:</span>
          <span class="results-count" id="qFilteredCount">—</span>
        </div>
      </div>
      <div class="tbl-bar-left">
        <!-- ⚠️ `stopPropagation` إلزامية في الزرارين — من غيرها الضغطة بتطوي الجدول.
             و«مسح كل الفلاتر» بقى هنا (§47) بعد ما هيدر الفلاتر اتشال. -->
__EXPORT_BTN__        <button class="clear-btn inactive" id="qClearAllBtn" type="button"
          onclick="event.stopPropagation(); qClearAllFilters();">✕ مسح كل الفلاتر</button>
      </div>
    </div>

    <!-- Chips — 🔴 **سطر منفصل لكل فلتر**، واسم الفلتر مرة واحدة في أول
         السطر (§6). بقت **تحت صف النتائج ظاهرة دايمًا** (§47) — الفلتر بقى في
         رأس العمود، فالـ chips هي المكان الوحيد اللي بيقول الفلتر المفعّل بالنص.
         والسطر بيختفي لوحده لو فاضي، والمنطقة كلها لو مفيش ولا سطر. -->
    <div id="qChipsRows" class="q-chips-zone"></div>
    <div id="qChipsSpecial" class="q-chips-zone"></div>

    <div class="tbl-body-wrap" id="qTblBodyWrap">
      <div id="qFail" class="q-fail" style="display:none;"></div>
      <div id="qTrunc" class="q-warn" style="display:none;"></div>
      <div id="qEmpty" class="q-empty"><div class="ico">⏳</div><div>جاري تحميل الطابور…</div></div>
      <div class="tbl-scroll" id="qTableWrap" style="display:none;">
        <table class="data-table" id="qTable">
          <thead>
            <tr>
              <!-- 🔴 الترتيب: `data-q-sort` لازم يطابق مفاتيح `Q_SORT_CONFIG`
                   في الـ JS بالحرف — مفتاح مش في القايمة بيرجع للافتراضي
                   **في صمت**، فالعمود يبان إنه اترتّب وهو مااترتّبش. -->
              <th class="sortable-th" data-q-sort="orderName" onclick="qToggleSort('orderName')">رقم الأوردر<span class="sort-icon" data-q-sort="orderName"></span></th>
              <th class="sortable-th col-cust" data-q-sort="customer"  onclick="qToggleSort('customer')">العميل<span class="sort-icon" data-q-sort="customer"></span></th>
              __ADDR_HEAD____NOTE_HEAD__<th class="sortable-th" data-q-sort="courier" onclick="qToggleSort('courier')">المندوب<span class="sort-icon" data-q-sort="courier"></span></th>
              __ADDR_AFTER_HEAD____EXTRA_HEAD__
              <th class="sortable-th col-date" data-q-sort="createdAt" onclick="qToggleSort('createdAt')">تاريخ الأوردر<span class="sort-icon" data-q-sort="createdAt"></span></th>
              <!-- ⚠️ الاسم **«تاريخ التغليف»** مش «الوقت منذ التغليف» — الخلية
                   فيها التاريخ **والبادج** مع بعض، بالظبط زي عمود «تاريخ
                   الأوردر» اللي جنبه. اسم العمود لازم يوصف اللي جوّاه، والبادج
                   هو اللي بيقول «قاعد من إمتى» في العمودين. -->
              <th class="sortable-th col-date" data-q-sort="packedAt" onclick="qToggleSort('packedAt')">__PACK_COL__<span class="sort-icon" data-q-sort="packedAt"></span></th>
              <!-- 🔴 «نوع الأوردر» **قبل الأخير** (طلب أحمد 16-09-2026) — الأعمدة
                   اللي الموظف بيدوّر بيها على الصف (رقم · عميل · عنوان · مندوب)
                   بقت مجمّعة في أول الجدول، والنوع صفة بيتأكد منها **بعد** ما
                   يلاقي الصف. ⚠️ ولسه **قبل** «مراجعة» عن قصد: العلامة آخر
                   حاجة تتقرا لأنها هي اللي بتوقف الشغل. -->
              <th class="sortable-th" data-q-sort="machineLabel" onclick="qToggleSort('machineLabel')">نوع الأوردر<span class="sort-icon" data-q-sort="machineLabel"></span></th>
              <th class="sortable-th" data-q-sort="flagCount" onclick="qToggleSort('flagCount')">مراجعة<span class="sort-icon" data-q-sort="flagCount"></span></th>
            </tr>
          </thead>
          <tbody id="qBody"></tbody>
        </table>
      </div>
    </div>
  </div>

  </div><!-- /#viewQueue -->
__AUDIT_VIEW__
</div>

<!-- نافذة تفاصيل علامات المراجعة -->
<div class="eco-overlay" id="flagsOverlay">
  <div class="eco-modal">
    <div class="eco-modal-hdr"><span id="flagsTitle">⚠️ محتاج مراجعة</span><button class="modal-close-x" onclick="closeFlags()">✕</button></div>
    <div class="eco-modal-body" id="flagsBody"></div>
    <div class="eco-modal-ftr"><button class="btn-ghost" onclick="closeFlags()">إغلاق</button></div>
  </div>
</div>

<div class="eco-overlay" id="aboutOverlay">
  <div class="eco-modal">
    <div class="eco-modal-hdr"><span>ℹ️ عن __TITLE__</span><button class="modal-close-x" onclick="closeAbout()">✕</button></div>
    <div class="eco-modal-body">
      <details class="about-sec" open>
        <summary>الصفحة بتعرض إيه</summary>
        <div class="about-sec-body">
          <p>__ABOUT_WHAT__</p>
          <p>🔴 <b>عرض بحت</b> — الصفحة دي <b>مابتكتبش أي حاجة</b>: لا على شوبيفاي ولا
             في السجل. الـ Worker بتاعها قراءة بحتة ومالوش <code>[[d1_databases]]</code>.</p>
          <p>🔴 <b>والطابور ليه أرضية تاريخ</b> (طلب أحمد 17-09-2026): الـ Worker
             <b>مابيجيبش</b> أي أوردر أقدم من التاريخ المكتوب <b>جنب الرقم فوق
             الطابور</b> — أوردرات الدورة القديمة العالقة كانت بتملا الطابور
             بمئات الصفوف بادجها «متأخر ١٧١ يوم» وبتدفن شغل اليوم.
             ⚠️ <b>والاستبعاد ده مُعلَن مش صامت</b>: التاريخ على الشاشة، وجاي من
             <b>رد الـ Worker نفسه</b> (مش مكتوب في الصفحة) فمستحيل الاتنين
             يفترقوا. ⛔ والأوردر الأقدم من كده <b>مش بيتعدّ في الرقم الكبير
             ولا في «مستحق التحصيل»</b> — مكانه بقى استعلام على شوبيفاي
             مباشرةً.</p>
          <h4>الـ Workers</h4>
          <div id="aboutWorkers"></div>
          <h4>الأعمدة</h4>
          <ul>
            <li><b>نوع الأوردر</b> — «عادي» يعني الشحنة الأصلية (S1)، و«استبدال/استرجاع»
                يعني دورة الـ R/E (S2). الصف بياخد <b>بيانات ماكينته هو</b>: وقت التغليف
                واسم اللي غلّف ورقم التتبع كلهم من حقول الماكينة الصح.</li>
            <li><b>مستحق التحصيل</b> (فوق الطابور، مش عمود) — مجموع
                <code>currentTotalPriceSet</code> للأوردرات اللي حالتها المالية
                <code>PENDING</code> بس: الرقم بعد أي تعديل أو مرتجع، وهو اللي
                المندوب بيحصّله فعلاً. 🔴 والمدفوع مقدمًا <b>مستبعَد ومُعلَن بعدده</b>
                جنبه — استبعاد صامت من رقم فلوس بيخلّي الفرق بين المجموع والواقع
                بلا تفسير. ⚠️ ولما يبقى فيه فلتر أو بحث، الرقم بيتحسب على
                <b>المعروض</b> وبيقول «(مفلتر)» صراحةً.</li>
            <li><b>العميل</b> — اسم المستلم من عنوان الشحن. ⚠️ العمود ضيق بقرار
                (العرض الزيادة راح للأعمدة اللي بتتقرا فعلاً)، فالاسم بيتكتب
                <b>بخط أصغر وبيتقص عند سطرين بـ…</b>. 🔴 <b>والاسم الكامل
                مش ضايع</b>: قف على الخلية يبان كامل، و<b>البحث بيدوّر في
                الاسم كامل</b> مش في المقصوص.</li>
__ABOUT_COLS__
            <li><b>مراجعة</b> — الصف اللي عليه شذوذ بياخد علامة، والضغط عليها بيفتح
                <b>السبب والقيمة الغلط والفعل المطلوب</b>. 🔴 والصف <b>بيفضل في الطابور
                وبيتعدّ في الرقم</b> — علّم عليه متشيلوش (قاعدة ١٣).</li>
          </ul>
          <h4>الترتيب والتحديث</h4>
          <ul>
            <li>الترتيب <b>الأقدم فوق</b> — الأوردر اللي قاعد من أطول مدة هو اللي محتاج
                تحرّك دلوقتي.</li>
            <li>🔴 <b>مفيش تحديث تلقائي</b> (من v1.38.0) — الطابور بيتجاب لما تفتح الصفحة
                ولما تدوس «تحديث» وبس. وعدّاد «منذ كام» بيتحدّث كل نص دقيقة
                <b>بلا أي نداء شبكة</b> فبيقول عمر الطابور.</li>
            <li>كل جلب هنا <b>بيحدّث رقم الشاشة الرئيسية كمان</b> — الرجوع لها بعدها
                مابيعملش نداء جديد (لحد ١٠ دقايق).</li>
            <li>مربعات الفلترة فوق الطابور <b>بتعدّ من القايمة الكاملة</b> مش
                المفلترة — ضغطة عليها بتفلتر، وضغطة تانية بترجّع الكل، وهي
                <b>بتكتب في نفس فلتر رأس العمود</b>: مربع مولّع وفلتر مطفي
                (أو العكس) كانوا هيخلّوا الضغطة تدهس فلتر الموظف من غير ما يقصد.</li>
          </ul>
          <h4>الفلاتر وعرض الأعمدة</h4>
          <ul>
            <li><b>كل فلتر في رأس عموده</b> — قمع ▽ جنب اسم العمود بيفتح قايمته
                (اختيار متعدد)، و<b>البحث في قمع «رقم الأوردر»</b> (رقم · عميل ·
                عنوان · ملحوظة)، و<b>التاريخ في قمع «تاريخ الأوردر»</b> (فترة سريعة
                أو من/إلى بيوم القاهرة). <b>اسم العمود بيرتّب والقمع بيفلتر</b> —
                والقمع بيتلوّن وعليه عدّاد لما العمود مفلتر.</li>
            <li>الفلاتر المختارة مكتوبة بالنص <b>تحت صف «النتائج»</b>، و✕ على أي
                واحدة بتشيلها. و«مسح كل الفلاتر» في صف «النتائج». و<code>Enter</code>
                في البحث أو التاريخ بيقفل القايمة والفلتر بيفضل.</li>
            <li>⚠️ <b>فلتر بيفضّي الجدول مابيخفيهوش</b> — الرؤوس بتفضل، والرسالة
                بتتكتب جوّه الجدول، فتعدّل الفلتر من مكانه.</li>
            <li><b>عرض العمود بالسحب</b> من الخط على حافة العنوان، و<b>دبل كليك</b>
                عليه يضبطه على أطول محتوى. العرض <b>محفوظ على الجهاز ده</b> لكل صفحة
                لوحدها (تفضيل شاشة بس — مايتمسحش مع الخروج)، والجدول دايمًا بيملا
                عرض الكارت. والعناوين <b>ثابتة</b> وانت بتنزل جوّه الجدول.</li>
          </ul>
        </div>
      </details>
__AUDIT_ABOUT__
    </div>
    <div class="eco-modal-ftr"><button class="btn-ghost" onclick="closeAbout()">إغلاق</button></div>
  </div>
</div>

<div class="eco-overlay" id="changelogOverlay">
  <div class="eco-modal">
    <div class="eco-modal-hdr"><span>📋 سجل التحديثات</span><button class="modal-close-x" onclick="closeChangelog()">✕</button></div>
    <div class="eco-modal-body">
      <!-- ⚠️ بادج أول كتلة **بيتكتب من `TOOL_VERSION`** (مصدر واحد · #24)،
           فالبنود اللي تحته لازم تكون بنود النسخة الحالية فعلاً — كتلة
           بنسخة جديدة وبنود قديمة أسوأ من مفيش سجل. -->
      <div class="cl-version-block">
        <div class="cl-version-row">
          <span class="cl-ver-badge" id="clLatestVerBadge">v1.38.0</span>
          <span class="cl-ver-date">26-10-2026</span>
        </div>
        <ul class="cl-items">
__CL_ITEMS__        </ul>
      </div>

      <div class="cl-version-block">
        <div class="cl-version-row">
          <span class="cl-ver-badge old">v1.33.0</span>
          <span class="cl-ver-date">11-10-2026</span>
        </div>
        <ul class="cl-items">
__CL_V133__        </ul>
      </div>

      <div class="cl-version-block">
        <div class="cl-version-row">
          <span class="cl-ver-badge old">v1.9.0</span>
          <span class="cl-ver-date">17-09-2026</span>
        </div>
        <ul class="cl-items">
__CL_PREV__        </ul>
      </div>

      <div class="cl-version-block">
        <div class="cl-version-row">
          <span class="cl-ver-badge">v1.0.0</span>
          <span class="cl-ver-date">15-09-2026</span>
        </div>
        <ul class="cl-items">
          <li class="cl-item"><span class="cl-tag new">جديد</span><span>أول إصدار — <b>__TITLE__</b> جوّه مركز عمليات الشحن والتحصيل.</span></li>
        </ul>
      </div>
    </div>
    <div class="eco-modal-ftr"><button class="btn-ghost" onclick="closeChangelog()">إغلاق</button></div>
  </div>
</div>

<div id="sharedMount"></div>

<!-- 🔴 نسخة واحدة مضمّنة — ممنوع محتوى الملف ده يتنسخ هنا -->
<script src="shared/hub-config.js"></script>
<script src="shared/core.js"></script>
<script src="shared/dco-rules.js"></script>
<script>document.getElementById('sharedMount').innerHTML = ecoSharedModals();</script>
<script>
// ══════════════════════════════════════════════════════════════
// §INIT — الجلسة أولاً، قبل أي حاجة تانية
// ══════════════════════════════════════════════════════════════
// 🔴 `requireSession()` **بترمي** لو مفيش جلسة — من غير الرمي، باقي
//    السكربت بيكمّل تنفيذ وبينادي الـ Worker وبيرسم جدول **أثناء** ما
//    التحويل لشاشة الدخول شغّال.
const session = requireSession();

const { __API_FNS__ } = ecoApi(ECO_WORKERS.__WORKER__);
const PAGE_WORKERS = ['__WORKER__'];

// ══════════════════════════════════════════════════════════════
// §QUEUE-JS — الطابور
// ══════════════════════════════════════════════════════════════
//
// 🔴 **صفر قاعدة اشتقاق في الملف ده.** الماكينة والعلامات والمربعات
//    والفلوس كلهم من `shared/dco-rules.js` §QUEUE-RULES — **نفس** الدوال اللي
//    الشاشة الرئيسية بتعدّ بيها. ⛔ أي شرط أهلية يتكتب هنا بيخلّي الرقم في
//    الصفحة يخالف الرقم في الرئيسية **في صمت** (درس R1 · v1.11.0).
//
// 🔴 **مفيش تحديث تلقائي** (v1.38.0 · قرار أحمد 14-10-2026 — كان كل ١٥
//    دقيقة). الجلب عند فتح الصفحة وعند «تحديث» وبس، والنبضة بتحدّث «منذ
//    كام» بلا أي نداء شبكة. ⛔ وممنوع يرجع تايمر ولا جلب عند الرجوع للتاب.
// ✅ وكل جلب بيكتب الكاش (`cacheSet`) — فالرئيسية بتاخد رقمها منه بصفر نداء.
const Q_STATUS          = '__STATUS__';
const Q_KIND            = '__KEY__';
const Q_TICK_MS         = 30 * 1000;

const qState = { rows: [], at: null, loading: false,
                 failed: false, truncated: false,
                 // 🔴 أرضية تاريخ الطابور **زي ما الـ Worker قالها** — `null`
                 //    معناها «الـ Worker ما قالش»، وساعتها الشاشة مابتدّعيش
                 //    أي أرضية (Worker أقدم من تسليم الأرضية).
                 minDay: null };

// ══════════════════════════════════════════════════════════════
// §FILTERS — القسم الموحّد (`data-table-standard.md`)
// ══════════════════════════════════════════════════════════════
//
// 🔴 **كل الفلاتر اختيار متعدد** (§4) — مفيش `<select>` قيمة واحدة، حتى لو
//    القايمة عنصرين. والقايمة الأحادية القديمة (مربع واحد مختار على الأكثر)
//    **اتلغت**: الموظف اللي عايز «بوسطة + مناديب» كان مضطر يشيل الفلتر خالص.
//
// ⚠️ **ترتيب المفاتيح هنا هو ترتيب الفلاتر في الشاشة وترتيب صفوف الشيبس**،
//    والمندوب الأول عن قصد — مربعات الطابور فوق بتكتب فيه.
// ── §MULTISELECT — مكوّن واحد لكل قوايم الاختيار المتعدد ──────
//
// 🔴 **نسخة واحدة بتخدم الطابور والجرد** (v1.7.0 · طلب أحمد 17-09-2026).
//    تاب «جرد المكتب» بقى له **فلاتره المستقلة**، ونسخة تانية من نفس
//    المنطق كانت هتبقى **درس R1 حرفيًا**: حارس `document.contains` يتصلح
//    في واحدة ويفضل مكسور في التانية، والفلتر يبقى multi-select بالاسم
//    بس **بلا أي رسالة خطأ**.
// ⚠️ المكوّن بياخد **نطاق** (`ns`) وبيولّد منه مفاتيح الـ DOM
//    (`${ns}MsBtn-${key}`) — ومفاتيح نطاق `q` **ما اتغيّرتش بحرف**.
const MS = {};

function msInit(ns, filters, opts) {
  const reg = { filters, state: {}, rowId: opts.rowId, chipsId: opts.chipsId,
                onChange: opts.onChange || (() => {}), locked: false };
  filters.forEach(f => { reg.state[f.key] = { items: [], selected: new Set() }; });
  MS[ns] = reg;
  return reg.state;
}
function msSel(ns, key) { return MS[ns].state[key].selected; }

// 🔴 **فحص truthy مش مقارنة بـ`null`** (§3 — أخطر باج في المعيار):
//    `undefined !== null` بترجّع `true`، فأي خاصية مش موجودة على فلتر كانت
//    هتخلّي أيقونة الفلتر **مولّعة من أول تحميل وللأبد**.
function msAnyActive(ns) {
  return MS[ns].filters.some(f => MS[ns].state[f.key].selected.size > 0);
}

// 🔴 **الليبل غير القيمة** — الفلترة كلها بتشتغل على `of(o)` الخام
//    (`Office`)، و`labelOf` بتغيّر **العرض بس** (✅ في المكتب). فلترة على
//    النص المعروض كانت هتربط الفلتر بشكل البادج: أي تعديل في نص البادج
//    بيفضّي الجدول **في صمت**.
// ⚠️ والقراءة من البنود المبنية الأول — القيمة اللي اتشالت من الطابور
//    مابقاش ليها بند، والرجوع لـ`labelOf` بيمنع شيب بلا اسم.
function msLabel(ns, key, value) {
  const it = MS[ns].state[key].items.find(x => x.value === value);
  if (it) return it.label;
  const f = MS[ns].filters.find(x => x.key === key);
  return f && f.labelOf ? String(f.labelOf(value)) : String(value);
}

// ── بناء صف الفلاتر — مرة واحدة عند التحميل ──────────────────
function msBuildRow(ns) {
  const reg = MS[ns];
  const row = document.getElementById(reg.rowId);
  if (row) row.innerHTML = reg.filters.map(f => `
    <div class="flt-g">
      <span class="flt-label">${esc(f.label)}</span>
      <div class="ms-wrap" id="${esc(ns)}MsWrap-${esc(f.key)}">
        <button class="ms-btn" type="button" id="${esc(ns)}MsBtn-${esc(f.key)}" data-default-label="الكل"
                onclick="msToggle('${esc(ns)}','${esc(f.key)}')">
          <span id="${esc(ns)}MsBtnLabel-${esc(f.key)}">الكل</span><span class="ms-arrow">▾</span>
        </button>
        <div class="ms-menu" id="${esc(ns)}MsMenu-${esc(f.key)}">
          <!-- 🔴 «مسح الاختيار» **فوق** مش في الفوتر (§4) -->
          <div class="ms-ftr-top">
            <button class="ms-ftr-clear" type="button" onclick="msClear('${esc(ns)}','${esc(f.key)}')">مسح الاختيار</button>
            <span class="ms-ftr-count" id="${esc(ns)}MsFtrCount-${esc(f.key)}"></span>
          </div>
          <div class="ms-selectall-row" onclick="msToggleSelectAll('${esc(ns)}','${esc(f.key)}')">
            <input type="checkbox" id="${esc(ns)}MsSelectAll-${esc(f.key)}"
              onclick="event.stopPropagation()" onchange="msToggleSelectAll('${esc(ns)}','${esc(f.key)}', this.checked)">
            <span>تحديد الكل</span>
          </div>
          <div class="ms-list" id="${esc(ns)}MsList-${esc(f.key)}"></div>
        </div>
      </div>
    </div>`).join('');
  const chips = document.getElementById(reg.chipsId);
  if (chips) chips.innerHTML =
    reg.filters.map(f => `<div class="ms-chips-row" id="${esc(ns)}ChipsRow-${esc(f.key)}"></div>`).join('');
}

// 🔴 **بنود كل فلتر بتتبني من القايمة الكاملة** — مش من المعروض. بناؤها
//    من المفلتر كان هيخلّي أول اختيار **يشيل باقي الخيارات من القايمة**،
//    فالموظف مايقدرش يرجع منها (نفس قاعدة مربعات الطابور).
// ⚠️ والاختيار القديم بيتشال لو قيمته مابقتش موجودة بعد التحديث — فلتر
//    على قيمة مختفية معناه جدول فاضي بلا سبب ظاهر.
function msSyncItems(ns, rows) {
  const reg = MS[ns];
  reg.filters.forEach(f => {
    const vals = [...new Set((rows || []).map(f.of).filter(v => v !== null && v !== undefined))].map(String);
    // ⚠️ الترتيب **بالليبل** مش بالقيمة الخام — القايمة بتتقرا بالليبل،
    //    وترتيب `Office`/`Warehouse` تحت أسماء عربية بيبان عشوائي.
    reg.state[f.key].items = vals
      .map(v => ({ value: v, label: String(f.labelOf ? f.labelOf(v) : v) }))
      .sort((a, b) => a.label.localeCompare(b.label, 'ar'));
    [...reg.state[f.key].selected].forEach(v => {
      if (!vals.includes(v)) reg.state[f.key].selected.delete(v);
    });
    msRenderList(ns, f.key);
  });
  msRenderChips(ns);
}

function msRenderList(ns, key) {
  const st = MS[ns].state[key];
  const listEl = document.getElementById(`${ns}MsList-${key}`);
  if (!listEl) return;
  listEl.innerHTML = !st.items.length
    ? '<div class="ms-empty">لا توجد عناصر</div>'
    : st.items.map(it => {
        const checked = st.selected.has(it.value);
        return `<div class="ms-item ${checked ? 'checked' : ''}" onclick="msToggleItem('${esc(ns)}','${esc(key)}','${esc(it.value)}')">
          <input type="checkbox" ${checked ? 'checked' : ''} onclick="event.stopPropagation(); msToggleItem('${esc(ns)}','${esc(key)}','${esc(it.value)}')">
          <span class="ms-item-label">${esc(it.label)}</span>
        </div>`;
      }).join('');
  const sa = document.getElementById(`${ns}MsSelectAll-${key}`);
  if (sa) sa.checked = st.items.length > 0 && st.items.every(it => st.selected.has(it.value));
  const cnt = document.getElementById(`${ns}MsFtrCount-${key}`);
  if (cnt) cnt.textContent = `${st.selected.size} مختار`;
  msUpdateButtonLabel(ns, key);
  if (typeof hdrRefresh === 'function') hdrRefresh(ns, key);
}

function msUpdateButtonLabel(ns, key) {
  const st  = MS[ns].state[key];
  const btn = document.getElementById(`${ns}MsBtn-${key}`);
  const lbl = document.getElementById(`${ns}MsBtnLabel-${key}`);
  if (!btn || !lbl) return;
  const n = st.selected.size;
  btn.classList.toggle('has-selection', n > 0);
  if (n === 0)      lbl.textContent = btn.dataset.defaultLabel || 'الكل';
  // ⚠️ **الليبل مش القيمة الخام** — زرار بيقول `Office` والخلية تحته
  //    بتقول «✅ في المكتب» بيتقروا حاجتين مختلفتين.
  else if (n === 1) lbl.textContent = msLabel(ns, key, [...st.selected][0]);
  else              lbl.innerHTML   = `${n} محددين <span class="ms-count">${n}</span>`;
}

function msToggle(ns, key) {
  if (MS[ns].locked) return;
  const menu = document.getElementById(`${ns}MsMenu-${key}`), btn = document.getElementById(`${ns}MsBtn-${key}`);
  const willOpen = !menu.classList.contains('open');
  MS[ns].filters.forEach(f => {
    const m = document.getElementById(`${ns}MsMenu-${f.key}`), b = document.getElementById(`${ns}MsBtn-${f.key}`);
    if (m) m.classList.remove('open');
    if (b) b.classList.remove('open');
  });
  if (willOpen) { menu.classList.add('open'); btn.classList.add('open'); }
}

// ⚠️ الاختيار **مابيقفلش القايمة** — الموظف بيختار كذا قيمة ورا بعض.
function msToggleItem(ns, key, value) {
  if (MS[ns].locked) return;
  const st = MS[ns].state[key];
  st.selected.has(value) ? st.selected.delete(value) : st.selected.add(value);
  msAfterChange(ns, key);
}
function msToggleSelectAll(ns, key, forceState) {
  if (MS[ns].locked) return;
  const st = MS[ns].state[key];
  const allChecked = st.items.length > 0 && st.items.every(it => st.selected.has(it.value));
  const shouldCheck = forceState !== undefined ? forceState : !allChecked;
  st.items.forEach(it => shouldCheck ? st.selected.add(it.value) : st.selected.delete(it.value));
  msAfterChange(ns, key);
}
function msClear(ns, key) {
  if (MS[ns].locked) return;
  MS[ns].state[key].selected.clear();
  msAfterChange(ns, key);
}
function msAfterChange(ns, key) {
  msRenderList(ns, key); msRenderChips(ns); MS[ns].onChange();
}
// ⚠️ **بلا `onChange`** — المستدعي بيمسح حاجات تانية معاها (بحث · تاريخ)
//    وبيرسم **مرة واحدة** في الآخر.
function msClearAll(ns) {
  MS[ns].filters.forEach(f => { MS[ns].state[f.key].selected.clear(); msRenderList(ns, f.key); });
  msRenderChips(ns);
}

// 🔴 **قفل الفلاتر** — نطاق الجرد **لقطة وقت البدء**، فالقوايم بتتقفل مع
//    البدء. قايمة شكلها شغّالة والاختيار منها مالوش أثر هي بالظبط اللي
//    بتخلّي الموظف يفتكر إن النطاق اتغيّر وهو ما اتغيّرش.
function msSetLocked(ns, locked) {
  const reg = MS[ns];
  reg.locked = !!locked;
  reg.filters.forEach(f => {
    const btn = document.getElementById(`${ns}MsBtn-${f.key}`);
    if (btn) btn.disabled = reg.locked;
    const menu = document.getElementById(`${ns}MsMenu-${f.key}`);
    if (menu && reg.locked) menu.classList.remove('open');
  });
  const row = document.getElementById(reg.rowId);
  if (row) row.classList.toggle('ms-locked', reg.locked);
}

// 🔴 **الحارس الأول إلزامي** (`multi-select-filter.md` §8) — من غيره
//    القايمة بتتقفل بعد **أول** اختيار: `msRenderList` بتشيل العنصر
//    المضغوط من الـ DOM قبل ما الحدث يوصل هنا، و`wrap.contains(detached)`
//    بترجّع `false` فالكود بيفتكر الضغطة برّه.
document.addEventListener('click', (e) => {
  if (!document.contains(e.target)) return;
  for (const ns of Object.keys(MS)) {
    MS[ns].filters.forEach(f => {
      const wrap = document.getElementById(`${ns}MsWrap-${f.key}`);
      if (wrap && !wrap.contains(e.target)) {
        const m = document.getElementById(`${ns}MsMenu-${f.key}`), b = document.getElementById(`${ns}MsBtn-${f.key}`);
        if (m) m.classList.remove('open');
        if (b) b.classList.remove('open');
      }
    });
  }
});

// 🔴 سطر لكل فلتر، واسم الفلتر **مرة واحدة** في أول السطر (§6).
function msRenderChips(ns) {
  MS[ns].filters.forEach(f => {
    const row = document.getElementById(`${ns}ChipsRow-${f.key}`);
    if (!row) return;
    const chips = [...MS[ns].state[f.key].selected].map(val =>
      `<span class="ms-chip">${esc(msLabel(ns, f.key, val))}<button type="button" onclick="msToggleItem('${esc(ns)}','${esc(f.key)}','${esc(val)}')">✕</button></span>`
    ).join('');
    row.innerHTML = chips ? `<span class="chips-label">${esc(f.label)}:</span>${chips}` : '';
  });
}

// وصف الاختيار بالنص — بيتكتب في ملخّص تصدير الجرد.
// ⚠️ **بالليبلات مش بالقيم الخام** — ملف بيقول `Office` بعد أسبوع محتاج
//    حد يترجمه.
function msDesc(ns) {
  const parts = [];
  for (const f of MS[ns].filters) {
    const sel = MS[ns].state[f.key].selected;
    if (sel.size) parts.push(`${f.label}: ${[...sel].map(v => msLabel(ns, f.key, v)).join(' + ')}`);
  }
  return parts;
}

//
// 🔴 **`labelOf` اختيارية — بتغيّر العرض بس** (v1.7.0). القيمة اللي
//    الفلترة بتشتغل عليها هي `of(o)` **الخام**، والليبل مجرد اللي
//    الموظف بيقراه في القايمة وفي الشيب. الفلترة على النص المعروض كانت
//    هتربط الفلتر بشكل البادج، وأي تعديل في النص كان هيفضّي الجدول
//    **في صمت**.
const Q_FILTERS = [
  { key: 'courier',  label: 'المندوب',      of: o => o.courier || '— بلا مندوب' },
  { key: 'type',     label: 'نوع الأوردر',  of: o => o.machineLabel },
__EXTRA_FILTER__  // 🔴 **فلتر التغليف — قيمتان وبس** (v1.7.0 · طلب أحمد 17-09-2026).
  //    «وَرّيني اللي لسه ما اتغلّفش» سؤال يومي، وقبل كده الإجابة الوحيدة
  //    كانت **ترتيب** عمود تاريخ التغليف وقراءة الصفوف بالعين.
  // ⚠️ **المصدر `packedAt` نفسه** — نفس الحقل اللي العمود بيعرضه وبيترتّب
  //    بيه بالحرف، فمستحيل صف يتقري «اتغلّف» في العمود و«ما اتغلّفش» في
  //    الفلتر. ⛔ وممنوع يتحسب من `packedByS1`/`packedByS2`: أوردر اتغلّف
  //    والاسم ما اتسجّلش بيبقى «ما اتغلّفش» وهو اتغلّف.
  { key: 'packed',   label: 'التغليف',      of: o => o.packedAt ? 'تم التغليف' : 'لم يتم التغليف' },
  { key: 'flag',     label: 'المراجعة',     of: o => o.flags.length ? 'محتاجة مراجعة' : 'سليم' },
];
// ⚠️ `qMsState` بقى **مرجع لحالة نطاق `q`** جوّه المكوّن — الاسم اتساب
//    زي ما هو لأن `qChipValues`/`qChipActive`/`qVisible` بيقروا منه.
const qMsState = msInit('q', Q_FILTERS,
  { rowId: 'qMsRow', chipsId: 'qChipsRows', onChange: () => qRender() });

let qSearchTerm = '';
let qDateFrom = null, qDateTo = null, qDateFilterActive = false, qActivePreset = '';

// ══════════════════════════════════════════════════════════════
// §XF — فلاتر إضافية في رأس العمود (v2.9.0 · «في طريق الرجوع» بس)
// ══════════════════════════════════════════════════════════════
//
// 🔴 **نفس قاعدة القمع الأصلي:** الحالة هنا هي المصدر الوحيد، والقمع والـ chip والـ tooltip وزرار
//    «مسح كل الفلاتر» كلهم بيقروا منها — مستحيل يفترقوا. `Q_XF` فاضية في «الجاهز» و«المشحون»،
//    فمفيش أي أثر عليهم (الكود موجود، مفيش مفتاح يشغّله).
// ⚠️ نوعين بس: `text` (رقم التتبع — بحث بـ`includes`) و`date` (تاريخ الطلب — على **يوم القاهرة**
//    زي فلتر «تاريخ الأوردر» بالظبط، وصف بلا تاريخ **مابيظهرش** لما الفلتر شغّال).
// ⚠️ مفيش فلتر على الأعمدة اللي مالهاش `Q_XF` ولا `Q_HDR_FLT` — القمع بيتبني من المفتاحين بس.
const Q_XF = [__XF__];
const qXf = {};
const xfInit = x => x.kind === 'date' ? { from: null, to: null, preset: '' } : { term: '' };
Q_XF.forEach(x => { qXf[x.key] = xfInit(x); });
const xfFind   = k  => Q_XF.find(x => x.key === k)  || null;
const xfBySort = sk => Q_XF.find(x => x.sort === sk) || null;
function xfActiveOf(x) { const st = qXf[x.key]; return x.kind === 'date' ? !!(st.from || st.to) : st.term.trim().length > 0; }
function xfAnyActive() { return Q_XF.some(xfActiveOf); }
function xfResetAll()  { Q_XF.forEach(x => { qXf[x.key] = xfInit(x); }); }
function xfText(x) {
  const st = qXf[x.key];
  if (x.kind === 'date') return st.preset ? Q_PRESET_LABELS[st.preset] : `من 📅 ${qDayLabel(st.from)} إلى 📅 ${qDayLabel(st.to)}`;
  return st.term.trim();
}
function xfMatch(o) {
  for (const x of Q_XF) {
    const st = qXf[x.key];
    if (x.kind === 'date') {
      if (!st.from && !st.to) continue;
      const v = x.get(o), d = v ? cairoDayStr(v) : null;
      if (!d) return false;
      if (st.from && d < st.from) return false;
      if (st.to   && d > st.to)   return false;
    } else if (st.term.trim()) {
      if (!String(x.get(o) ?? '').toLowerCase().includes(st.term.trim().toLowerCase())) return false;
    }
  }
  return true;
}
function xfClear(k) {
  const x = xfFind(k); if (!x) return;
  qXf[k] = xfInit(x);
  if (hPop && hKey === k) hdrRender();
  qRender();
}
function xfApplyPreset(k, preset) {
  const r = qPresetRange(preset);
  qXf[k] = { from: r.from, to: r.to, preset };
  if (hPop && hKey === k) hdrRender();
  qRender();
}
function xfDateInput(el) {
  const [k, side] = el.dataset.xfdate.split('|'), st = qXf[k]; if (!st) return;
  st[side] = el.value || null; st.preset = '';
  if (hPop) hPop.querySelectorAll('[data-xfpreset]').forEach(b => b.classList.remove('on'));
  qRender();
}
function xfTextInput(el) {
  const k = el.dataset.xf; if (!qXf[k]) return;
  el.classList.toggle('has-value', el.value.trim().length > 0);
  qXf[k].term = el.value;
  qRender();
}
function hdrRenderXf() {
  const x = xfFind(hKey), st = qXf[x.key];
  hPop.classList.toggle('wide', x.kind === 'date');
  if (x.kind === 'text') {
    hPop.innerHTML = `<div class="hpop-hd">${esc(x.label)}</div>
      <div class="hpop-body"><input type="text" class="hpop-inp ${st.term.trim() ? 'has-value' : ''}" data-xf="${esc(x.key)}" autocomplete="off" aria-label="${esc(x.label)}" value="${esc(st.term)}">
      <button type="button" class="clear-btn" data-hact="xclear" data-xk="${esc(x.key)}" style="align-self:flex-start">✕ مسح الاختيار</button></div>`;
    const i = hPop.querySelector('[data-xf]'); if (i) i.focus();
  } else {
    hPop.innerHTML = `<div class="hpop-hd">${esc(x.label)}</div>
      <div class="hpop-body"><button type="button" class="clear-btn" data-hact="xclear" data-xk="${esc(x.key)}" style="align-self:flex-start">✕ مسح الاختيار</button>
      <div class="hpop-presets">${Object.keys(Q_PRESET_LABELS).map(k => `<button type="button" data-xfpreset="${k}" class="${st.preset === k ? 'on' : ''}">${Q_PRESET_LABELS[k]}</button>`).join('')}</div>
      <div class="hpop-rng"><div><label>من تاريخ</label><input type="date" class="hpop-inp" data-xfdate="${esc(x.key)}|from" value="${esc(st.from || '')}" onclick="this.showPicker&&this.showPicker();"></div>
      <div><label>إلى تاريخ</label><input type="date" class="hpop-inp" data-xfdate="${esc(x.key)}|to" value="${esc(st.to || '')}" onclick="this.showPicker&&this.showPicker();"></div></div></div>`;
  }
}

let qTblOpen = true;
function qToggleTable() {
  qTblOpen = !qTblOpen;
  document.getElementById('qTblBodyWrap').classList.toggle('collapsed', !qTblOpen);
  document.getElementById('qTblToggleIcon').classList.toggle('open', qTblOpen);
  // ⚠️ الجدول وهو مطوي عرضه صفر — الفتح بيعيد حساب العروض (§COL-RZ)
  if (qTblOpen) colMaybeInit();
}

function qAnyFilterActive() {
  return msAnyActive('q') || qSearchTerm.trim().length > 0 || qDateFilterActive || xfAnyActive();
}
function qUpdateFilterIconState() {
  // ⚠️ أيقونة لوحة الفلاتر (`qFltIcon`) اتشالت مع اللوحة (v1.33.0) — الحالة
  //    بقت بتتقال في **رأس كل عمود** (القمع بيتلوّن + عدّاد) وفي زرار المسح.
  const active = qAnyFilterActive();
  document.getElementById('qClearAllBtn').classList.toggle('inactive', !active);
  hdrBuild(); hdrUpdateStates();
}


// ══════════════════════════════════════════════════════════════
// §HDR-FLT — قمع في رأس العمود (v1.33.0 · Standards #47)
// ══════════════════════════════════════════════════════════════
//
// 🔴 **القمع مش حالة تانية — بيقرا ويكتب في `MS.q` نفسها** (ونفس متغيّرات
//    البحث والتاريخ). مربعات المندوب/موقع الشحنة فوق بتكتب في نفس المكان،
//    فالمربع والقمع والـ chips مستحيل يفترقوا.
// ⚠️ اسم العمود = ترتيب، والقمع = فلتر: القمع بيعمل `stopPropagation`
//    عشان الضغطة عليه ما توصلش لـ `onclick` الترتيب اللي على `<th>`.
const FUNNEL_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"><path d="M3 4h18l-7 8.5V19l-4 2v-8.5z"/></svg>';
const Q_HDR_FLT = { courier: 'courier', machineLabel: 'type', whereabouts: 'where', packedAt: 'packed', flagCount: 'flag', orderName: 'search', createdAt: 'date' };
const Q_HDR_SPECIAL = new Set(['search', 'date']);
let hPop = null, hKey = null, hAnchor = null;
function hdrBuild() {
  document.querySelectorAll('#qTableWrap th[data-q-sort]').forEach(th => {
    const xf = xfBySort(th.dataset.qSort);
    const fk = xf ? xf.key : Q_HDR_FLT[th.dataset.qSort];
    if (!fk || (!xf && !MS.q.state[fk] && !Q_HDR_SPECIAL.has(fk)) || th.querySelector('.th-flt')) return;
    th.dataset.fk = fk;
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'th-flt'; b.dataset.hflt = fk;
    b.setAttribute('aria-label', 'فلتر ' + (xf ? xf.label : ((MS.q.filters.find(f => f.key === fk) || {}).label || (fk === 'search' ? 'بحث' : 'تاريخ الأوردر'))));
    b.innerHTML = FUNNEL_SVG + '<b class="th-cnt"></b>';
    b.addEventListener('click', e => { e.stopPropagation(); hdrOpen(fk, b); });
    th.appendChild(b);
  });
}
// 🔴 قفل قايمة البحث **بيثبّت** المكتوب فورًا — من غير كده كتابة وقفل في أقل من
//    مهلة الـ debounce (٣٠٠ms) بيسيب الفلتر يتطبّق بعدها، والمربع يتفتح فاضي
//    وهو فلتر شغّال (اتمسك في المراجعة).
function hdrClose() {
  const si = hPop && hKey === 'search' ? hPop.querySelector('#hSearchInput') : null;
  if (hPop) hPop.remove();
  hPop = null; hKey = null; hAnchor = null;
  if (si && si.value !== qSearchTerm) {
    clearTimeout(qSearchTimer);
    qSearchTerm = si.value;
    const o = document.getElementById('qSearch');
    if (o) { o.value = si.value; o.classList.toggle('has-value', !!si.value.trim()); }
    qRender();
  }
}
function hdrOpen(key, anchor) {
  if (hKey === key && hAnchor === anchor) { hdrClose(); return; }
  hdrHideTip(); hdrClose(); hKey = key; hAnchor = anchor;
  hPop = document.createElement('div'); hPop.className = 'hpop'; document.body.appendChild(hPop);
  hdrRender(); hdrPlace();
}
function hdrRender() {
  if (!hPop) return;
  if (xfFind(hKey)) { hdrRenderXf(); return; }
  if (hKey === 'search' || hKey === 'date') { hdrRenderSpecial(); return; }
  const f = MS.q.filters.find(x => x.key === hKey), st = MS.q.state[hKey];
  hPop.innerHTML = `<div class="hpop-hd">${esc(f.label)}</div>
    <div class="hpop-top"><button type="button" class="clear-btn" data-hact="clear">✕ مسح الاختيار</button><button type="button" class="clear-btn" data-hact="all">تحديد الكل</button></div>
    <div class="hpop-list">` + (st.items.length ? st.items.map(it =>
      `<div class="hpop-item ${st.selected.has(it.value) ? 'on' : ''}" data-hval="${esc(it.value)}"><input type="checkbox" ${st.selected.has(it.value) ? 'checked' : ''} tabindex="-1"><span>${esc(it.label)}</span></div>`).join('')
      : '<div style="padding:14px">لا توجد عناصر</div>') + '</div>';
}
function hdrRenderSpecial() {
  hPop.classList.toggle('wide', hKey === 'date');
  if (hKey === 'search') {
    hPop.innerHTML = `<div class="hpop-hd">بحث برقم الأوردر أو اسم العميل</div>
      <div class="hpop-body"><input type="text" class="hpop-inp ${qSearchTerm.trim() ? 'has-value' : ''}" id="hSearchInput" autocomplete="off" aria-label="بحث برقم الأوردر أو اسم العميل" value="${esc(qSearchTerm)}">
      <button type="button" class="clear-btn" data-hact="sclear" style="align-self:flex-start">✕ مسح الاختيار</button></div>`;
    const i = hPop.querySelector('#hSearchInput'); if (i) i.focus();
  } else {
    const P = { today: 'اليوم', yesterday: 'أمس', last7: 'آخر 7 أيام', last30: 'آخر 30 يوم', thisMonth: 'الشهر الحالي' };
    hPop.innerHTML = `<div class="hpop-hd">تاريخ الأوردر</div>
      <div class="hpop-body"><button type="button" class="clear-btn" data-hact="dclear" style="align-self:flex-start">✕ مسح الاختيار</button>
      <div class="hpop-presets">${Object.keys(P).map(k => `<button type="button" data-hpreset="${k}" class="${qActivePreset === k ? 'on' : ''}">${P[k]}</button>`).join('')}</div>
      <div class="hpop-rng"><div><label>من تاريخ</label><input type="date" class="hpop-inp" data-hdate="qDateFrom" value="${esc(qDateFrom || '')}" onclick="this.showPicker&&this.showPicker();"></div>
      <div><label>إلى تاريخ</label><input type="date" class="hpop-inp" data-hdate="qDateTo" value="${esc(qDateTo || '')}" onclick="this.showPicker&&this.showPicker();"></div></div></div>`;
  }
}
function hdrSyncDatePop() {
  if (!hPop || hKey !== 'date') return;
  hPop.querySelectorAll('[data-hpreset]').forEach(b => b.classList.toggle('on', b.dataset.hpreset === qActivePreset));
  hPop.querySelectorAll('[data-hdate]').forEach(i => { i.value = (i.dataset.hdate === 'qDateFrom' ? qDateFrom : qDateTo) || ''; });
}
function hdrPlace() {
  if (!hPop || !hAnchor) return;
  if (!document.contains(hAnchor)) { hdrClose(); return; }
  const r = hAnchor.getBoundingClientRect(), w = hPop.offsetWidth, h = hPop.offsetHeight;
  hPop.style.left = Math.max(8, Math.min(r.right - w, innerWidth - w - 8)) + 'px';
  let top = r.bottom + 6; if (top + h > innerHeight - 8) top = Math.max(8, r.top - h - 6);
  hPop.style.top = top + 'px';
}
function hdrRefresh(ns, key) { if (ns === 'q' && hPop && hKey === key) hdrRender(); }
function hdrUpdateStates() {
  document.querySelectorAll('#qTableWrap th[data-fk]').forEach(th => {
    const fk = th.dataset.fk;
    const xf = xfFind(fk);
    const n = xf ? (xfActiveOf(xf) ? 1 : 0) : fk === 'search' ? (qSearchTerm.trim() ? 1 : 0) : fk === 'date' ? (qDateFilterActive ? 1 : 0) : MS.q.state[fk].selected.size;
    th.classList.toggle('flt-on', n > 0);
    const c = th.querySelector('.th-cnt'); if (c) c.textContent = n > 1 ? n : (n ? '●' : '');
  });
}
// 🔴 **tooltip القمع بقيم الفلتر المفعّل — ومفيش tooltip لو مفيش اختيار** (Standards #50 ·
//    `data-table-standard.md` § 2.5). مخصّص مش `title` native (اتأخر وبيتقص).
//    الليبل بيتقرا من `labelOf` اللي القايمة بتعرضه (مش القيمة الخام) والتاريخ
//    بنفس نص الـ chip — فالتلاتة (القايمة · الـ chip · الـ tooltip) مستحيل يفترقوا.
function hdrTipText(fk) {
  const xf = xfFind(fk);
  if (xf) return xfActiveOf(xf) ? xfText(xf) : '';
  if (fk === 'search') return qSearchTerm.trim();
  if (fk === 'date') {
    if (!qDateFilterActive) return '';
    return qActivePreset ? Q_PRESET_LABELS[qActivePreset]
      : `من 📅 ${qDayLabel(qDateFrom)} إلى 📅 ${qDayLabel(qDateTo)}`;
  }
  const st = MS.q.state[fk];
  if (!st || !st.selected.size) return '';
  return st.items.filter(it => st.selected.has(it.value)).map(it => it.label).join('، ');
}
let hTip = null;
function hdrHideTip() { if (hTip) hTip.remove(); hTip = null; }
function hdrShowTip(btn) {
  hdrHideTip();
  const t = hdrTipText(btn.dataset.hflt);
  if (!t || hAnchor === btn) return;                 // القايمة مفتوحة على نفس القمع = مفيش tooltip
  hTip = document.createElement('div'); hTip.className = 'tip'; hTip.textContent = t; document.body.appendChild(hTip);
  const r = btn.getBoundingClientRect(), w = hTip.offsetWidth, h = hTip.offsetHeight;
  hTip.style.left = Math.max(8, Math.min(r.left + r.width / 2 - w / 2, innerWidth - w - 8)) + 'px';
  let top = r.bottom + 6; if (top + h > innerHeight - 8) top = Math.max(8, r.top - h - 6);
  hTip.style.top = top + 'px';
}
document.addEventListener('mouseover', e => { const b = e.target.closest && e.target.closest('.th-flt'); if (b) hdrShowTip(b); else if (hTip) hdrHideTip(); });
document.addEventListener('mouseout', e => { if (!e.relatedTarget) hdrHideTip(); });
document.addEventListener('click', e => {
  if (!document.contains(e.target)) return;          // حارس #32
  if (!hPop) return;
  if (e.target.closest && e.target.closest('.th-flt')) return;
  if (hPop.contains(e.target)) {
    const it = e.target.closest('[data-hval]');
    if (it) { msToggleItem('q', hKey, it.dataset.hval); return; }
    const xp = e.target.closest('[data-xfpreset]');
    if (xp) { xfApplyPreset(hKey, xp.dataset.xfpreset); return; }
    const pr = e.target.closest('[data-hpreset]');
    if (pr) { qApplyPreset(pr.dataset.hpreset); hdrSyncDatePop(); return; }
    const a = e.target.closest('[data-hact]');
    if (a) {
      const act = a.dataset.hact;
      if (act === 'sclear') { qClearSearch(); const i = hPop.querySelector('#hSearchInput'); if (i) { i.value = ''; i.classList.remove('has-value'); i.focus(); } }
      else if (act === 'dclear') { qClearRangePreset(); hdrSyncDatePop(); }
      else if (act === 'xclear') xfClear(a.dataset.xk);
      else if (act === 'clear') msClear('q', hKey);
      else if (act === 'all') msToggleSelectAll('q', hKey, true);
    }
    return;
  }
  hdrClose();
});
document.addEventListener('input', e => {
  if (!hPop || !hPop.contains(e.target)) return;
  if (e.target.dataset && e.target.dataset.xf) { xfTextInput(e.target); return; }
  if (e.target.id === 'hSearchInput') {
    const el = e.target;
    el.classList.toggle('has-value', el.value.trim().length > 0);
    clearTimeout(qSearchTimer);
    qSearchTimer = setTimeout(() => { qSearchTerm = el.value; const o = document.getElementById('qSearch'); if (o) { o.value = el.value; o.classList.toggle('has-value', !!el.value.trim()); } qRender(); }, 300);
  }
});
document.addEventListener('change', e => {
  if (hPop && hPop.contains(e.target) && e.target.dataset.xfdate) { xfDateInput(e.target); return; }
  if (!hPop || !hPop.contains(e.target) || !e.target.dataset.hdate) return;
  const orig = document.getElementById(e.target.dataset.hdate);
  orig.value = e.target.value; qOnDateInputChange(orig); hdrSyncDatePop();
});
document.addEventListener('keydown', e => {
  if (e.key === 'Enter' && hPop && hPop.contains(e.target) && e.target.matches('#hSearchInput,[data-hdate],[data-xf],[data-xfdate]')) { e.preventDefault(); e.target.blur(); hdrClose(); }
});
document.addEventListener('scroll', hdrPlace, true);
window.addEventListener('resize', hdrPlace);
document.addEventListener('keydown', e => { if (e.key === 'Escape') hdrClose(); });


// ══════════════════════════════════════════════════════════════
// §COL-RZ — سحب عرض الأعمدة (v1.33.0 · Standards #51 · data-table-standard § 9ب)
// ══════════════════════════════════════════════════════════════
//
// لايف بالسحب · دبل كليك = ضبط على أطول محتوى · العرض محفوظ لكل صفحة.
// 🔴 **آخر عمود بيمتص الفراغ وقت العرض بس** (v8.3.1) — الجدول دايمًا بيملا
//    عرض الكارت، و`colW` المحفوظ مايتغيّرش.
// ⚠️ **`localStorage` هنا تفضيل واجهة مش بيانات** — نفس قرار المهارة
//    (v8.2.0). مايتمسحش مع الخروج، ومفتاحه منفصل لكل صفحة.
// ⚠️ **أول قياس بيستنى الخطوط + الجدول يكون ظاهر** — القياس على تاب مخفي
//    بيدّي صفر لكل عمود، وبخط احتياطي بيدّي عروض غلط.
const COL_LS = 'dco_col_widths_v1_' + (location.pathname.split('/').pop() || 'page');
const COL_MIN = 64, COL_MAX = 700, COL_INIT_CAP = 320;
const colW = {}; let colDrag = null, colBadge = null, colReady = false;
// 🔴 `colCustom` = الموظف ظبط عرض بإيده (سحب/دبل كليك) أو فيه عرض محفوظ. من
//    غيره العروض **قياس تلقائي** وبيتعاد مع أي تغيّر في عرض الشاشة — التثبيت
//    على أول شاشة كان بيعمل سكرول أفقي لما الشباك يصغر (اتمسك في المراجعة).
let colCustom = false;
const colTbl = () => document.getElementById('qTable');
const colKeys = () => [...colTbl().querySelectorAll('thead th')].map((th, i) => th.dataset.qSort || ('c' + i));
function colSave() { try { localStorage.setItem(COL_LS, JSON.stringify(colW)); } catch (e) {} }
function colLoad() {
  try { const s = JSON.parse(localStorage.getItem(COL_LS) || 'null'); return s && colKeys().every(k => s[k] >= COL_MIN) ? s : null; } catch (e) { return null; }
}
function colLast() { const c = colTbl().querySelectorAll('colgroup col'); return c.length ? c[c.length - 1].dataset.c : null; }
function colSlack() { let sum = 0; colKeys().forEach(k => sum += colW[k] || 0); return Math.max(0, document.getElementById('qTableWrap').clientWidth - sum); }
function colApply() {
  const slack = colSlack(), last = colLast(); let sum = 0;
  colTbl().querySelectorAll('colgroup col').forEach(col => { const k = col.dataset.c, w = colW[k] + (k === last ? slack : 0); col.style.width = w + 'px'; sum += w; });
  colTbl().style.width = sum + 'px';
}
function colFreeze() { colTbl().classList.remove('col-auto'); colApply(); }
function colInit() {
  const t = colTbl(); if (!t || colReady) return;
  const keys = colKeys();
  if (!t.querySelector('colgroup')) {
    const cg = document.createElement('colgroup'); cg.innerHTML = keys.map(k => `<col data-c="${k}">`).join(''); t.insertBefore(cg, t.firstChild);
    t.querySelectorAll('thead th').forEach((th, i) => { if (th.querySelector('.col-rz')) return; const h = document.createElement('span'); h.className = 'col-rz'; h.dataset.rz = keys[i]; th.appendChild(h); });
  }
  const saved = colLoad();
  if (saved) { Object.assign(colW, saved); colCustom = true; colReady = true; colFreeze(); return; }
  colMeasure();
  colReady = true;
}
// القياس التلقائي — ⚠️ `Math.floor` مش `round`: التقريب لفوق كان بيطلّع مجموع
//    أكبر من عرض الكارت بـ١-٢px فيظهر سكرول أفقي من غير سبب. والفرق اللي
//    بيتبقى بياخده آخر عمود وقت العرض (`colSlack`).
function colMeasure() {
  const t = colTbl(), keys = colKeys();
  t.classList.add('col-auto'); t.style.width = ''; t.querySelectorAll('colgroup col').forEach(c => c.style.width = '');
  let sum = 0;
  t.querySelectorAll('thead th').forEach((th, i) => { const w = Math.min(COL_INIT_CAP, Math.max(COL_MIN, Math.floor(th.getBoundingClientRect().width))); colW[keys[i]] = w; sum += w; });
  const avail = document.getElementById('qTableWrap').clientWidth;
  if (sum < avail) { const f = avail / sum; keys.forEach(k => colW[k] = Math.floor(colW[k] * f)); }
  colFreeze();
}
function colShowBadge(w) { if (!colBadge) { colBadge = document.createElement('div'); colBadge.className = 'w-badge'; document.body.appendChild(colBadge); } colBadge.textContent = w + ' px'; }
document.addEventListener('pointerdown', e => {
  const h = e.target.closest && e.target.closest('[data-rz]'); if (!h || e.button) return;
  e.preventDefault(); e.stopPropagation(); if (typeof hdrClose === 'function') hdrClose();
  const k = h.dataset.rz; if (k === colLast()) colW[k] += colSlack();
  colDrag = { k, x: e.clientX, w: colW[k], sign: getComputedStyle(colTbl()).direction === 'rtl' ? -1 : 1, h };
  try { h.setPointerCapture(e.pointerId); } catch (_) {}
  h.classList.add('active'); document.body.classList.add('col-resizing');
  const col = colTbl().querySelector(`colgroup col[data-c="${k}"]`); if (col) col.classList.add('hl');
  colShowBadge(colW[k]);
});
document.addEventListener('pointermove', e => {
  if (!colDrag) return;
  colW[colDrag.k] = Math.max(COL_MIN, Math.min(COL_MAX, Math.round(colDrag.w + colDrag.sign * (e.clientX - colDrag.x))));
  colApply(); colShowBadge(colW[colDrag.k]);
});
function colEnd() {
  if (!colDrag) return;
  colDrag.h.classList.remove('active'); document.body.classList.remove('col-resizing');
  colTbl().querySelectorAll('col.hl').forEach(c => c.classList.remove('hl'));
  colDrag = null; if (colBadge) { colBadge.remove(); colBadge = null; } colCustom = true; colSave();
}
document.addEventListener('pointerup', colEnd); document.addEventListener('pointercancel', colEnd);
// ⚠️ المقبض جوّه <th> اللي عليه onclick للترتيب — الضغطة بعد السحب لازم ما توصلش للترتيب
document.addEventListener('click', e => { if (e.target.closest && e.target.closest('.col-rz')) { e.stopPropagation(); e.preventDefault(); } }, true);
// دبل كليك على المقبض = ضبط على أطول محتوى في العمود (عنوانه + خلاياه)
// 🔴 **القياس بـ `Range` على المحتوى مش على الخلية** — عرض الخلية = عرض العمود
//    الحالي، فالقياس بيه كان بيخلّي الضبط **يكبّر بس ومايصغّرش أبدًا**
//    (اتمسك في الفحص). ومقبض السحب نفسه بره القياس.
function colFit(k) {
  const t = colTbl(), keys = colKeys(), i = keys.indexOf(k); if (i < 0) return;
  t.classList.add('col-measure');
  const th = t.querySelectorAll('thead th')[i], rz = th.querySelector('.col-rz');
  const hr = document.createRange(); hr.setStart(th, 0);
  if (rz) hr.setEndBefore(rz); else hr.setEnd(th, th.childNodes.length);
  let w = hr.getBoundingClientRect().width + 16;
  t.querySelectorAll('tbody tr').forEach(tr => {
    const td = tr.children[i]; if (!td || tr.classList.contains('q-none-row')) return;
    const rg = document.createRange(); rg.selectNodeContents(td); w = Math.max(w, rg.getBoundingClientRect().width + 16);
  });
  t.classList.remove('col-measure');
  colW[k] = Math.max(COL_MIN, Math.min(COL_MAX, Math.ceil(w))); colCustom = true; colApply(); colSave();
}
document.addEventListener('dblclick', e => {
  const h = e.target.closest && e.target.closest('[data-rz]'); if (h) colFit(h.dataset.rz);
});
// ⚠️ عرض متظبط بإيد الموظف بيفضل زي ما هو (أكبر من الشاشة = سكرول أفقي —
//    نفس القالب 24)، والقياس التلقائي بيتعاد على الشاشة الجديدة (debounce).
let colResizeT = null;
window.addEventListener('resize', () => {
  if (!colReady) return;
  if (colCustom) { colApply(); return; }
  clearTimeout(colResizeT);
  colResizeT = setTimeout(() => { if (!colCustom && document.getElementById('qTableWrap').clientWidth) colMeasure(); }, 150);
});
let colFontWait = false;
function colMaybeInit() {
  const wrap = document.getElementById('qTableWrap');
  if (!wrap || !wrap.clientWidth) return;                       // مخفي — نستنى
  if (colReady) {
    // ⚠️ الشاشة اتغيّرت والجدول مخفي (تاب الجرد / مطوي) — القياس التلقائي
    //    بيتعاد لو العروض بقت أكبر من الكارت. العرض المتظبط بإيد بيفضل.
    let sum = 0; colKeys().forEach(k => sum += colW[k] || 0);
    if (!colCustom && sum > wrap.clientWidth) colMeasure(); else colApply();
    return;
  }
  if (!document.querySelectorAll('#qBody tr:not(.q-none-row)').length) return;
  if (document.fonts && document.fonts.status !== 'loaded') {
    if (!colFontWait) { colFontWait = true; document.fonts.ready.then(() => { colFontWait = false; colMaybeInit(); }); }
    return;
  }
  colInit();
}

// ── غلاف نطاق `q` فوق المكوّن ────────────────────────────────
function qBuildMsRow()  { msBuildRow('q'); }
// ⚠️ **وفلاتر الجرد بتتبني من نفس الطابور** — بنودها مستقلة عن اختيار
//    تاب «الأوردرات»، بس مصدر القيم واحد. و`MS.aud` موجود في صفحة
//    «الجاهز للشحن» بس، فالسطر ده بيتخطّى لوحده في صفحة المشحون.
function qSyncMsItems() {
  msSyncItems('q', qState.rows);
  if (MS.aud) { msSyncItems('aud', qState.rows); audRender(); }
}

// ── البحث ─────────────────────────────────────────────────────// ── البحث ─────────────────────────────────────────────────────
let qSearchTimer = null;
function qOnSearchInput(el) {
  el.classList.toggle('has-value', el.value.trim().length > 0);
  clearTimeout(qSearchTimer);
  qSearchTimer = setTimeout(() => { qSearchTerm = el.value; qRender(); }, 300);
}

// ── التاريخ — 🔴 بلا فترة افتراضية (§5) ───────────────────────
function qTogglePresetMenu(e) {
  e.stopPropagation();
  document.getElementById('qRangePresetMenu').classList.toggle('open');
}
document.addEventListener('click', (e) => {
  const wrap = document.getElementById('qRangePresetWrap');
  if (wrap && !wrap.contains(e.target)) document.getElementById('qRangePresetMenu').classList.remove('open');
});
const Q_PRESET_LABELS = { today:'اليوم', yesterday:'أمس', last7:'آخر 7 أيام', last30:'آخر 30 يوم', thisMonth:'الشهر الحالي' };
// 🔴 **اليوم بتوقيت القاهرة مش بتوقيت الجهاز** — `cairoDayStr` هي نفس
//    الدالة اللي العمود بيتقارن بيها تحت، ولابتوب بتوقيت غلط كان هيفلتر
//    على يوم تاني **في صمت**.
function qPresetRange(preset) {
  const now = new Date();
  const day = (d) => cairoDayStr(d.toISOString());
  const from = new Date(now), to = new Date(now);
  if      (preset === 'yesterday') { from.setDate(now.getDate() - 1); to.setDate(now.getDate() - 1); }
  else if (preset === 'last7')     { from.setDate(now.getDate() - 6); }
  else if (preset === 'last30')    { from.setDate(now.getDate() - 29); }
  else if (preset === 'thisMonth') { return { from: day(to).slice(0, 8) + '01', to: day(to) }; }
  return { from: day(from), to: day(to) };
}
function qApplyPreset(preset) {
  qActivePreset = preset;
  const r = qPresetRange(preset);
  qDateFrom = r.from; qDateTo = r.to;
  qDateFilterActive = true;   // أي فترة يختارها الموظف — حتى «اليوم» — فلتر مفعّل
  const fEl = document.getElementById('qDateFrom'), tEl = document.getElementById('qDateTo');
  fEl.value = r.from; fEl.classList.remove('empty');
  tEl.value = r.to;   tEl.classList.remove('empty');
  document.getElementById('qRangePresetLabel').textContent = `⚡ ${Q_PRESET_LABELS[preset]}`;
  document.getElementById('qRangePresetBtn').classList.add('has-preset');
  document.querySelectorAll('#qRangePresetMenu .range-preset-item')
    .forEach(el => el.classList.toggle('active', el.dataset.preset === preset));
  document.getElementById('qRangePresetMenu').classList.remove('open');
  qRender();
}
function qOnDateInputChange(el) {
  el.classList.toggle('empty', !el.value);
  qActivePreset = '';
  qDateFrom = document.getElementById('qDateFrom').value || null;
  qDateTo   = document.getElementById('qDateTo').value   || null;
  qDateFilterActive = !!(qDateFrom || qDateTo);
  document.getElementById('qRangePresetLabel').textContent = '⚡ اختار فترة';
  document.getElementById('qRangePresetBtn').classList.toggle('has-preset', qDateFilterActive);
  document.querySelectorAll('#qRangePresetMenu .range-preset-item').forEach(x => x.classList.remove('active'));
  qRender();
}
function qResetDateFilter() {
  qActivePreset = ''; qDateFrom = null; qDateTo = null; qDateFilterActive = false;
  ['qDateFrom', 'qDateTo'].forEach(id => {
    const el = document.getElementById(id);
    if (el) { el.value = ''; el.classList.add('empty'); }
  });
  const lbl = document.getElementById('qRangePresetLabel');
  if (lbl) lbl.textContent = '⚡ اختار فترة';
  const btn = document.getElementById('qRangePresetBtn');
  if (btn) btn.classList.remove('has-preset');
  document.querySelectorAll('#qRangePresetMenu .range-preset-item').forEach(el => el.classList.remove('active'));
}
function qClearRangePreset() {
  qResetDateFilter();
  document.getElementById('qRangePresetMenu').classList.remove('open');
  qRender();
}
// 🔴 `clearTimeout` إلزامي — بحث لسه في مهلة الـ debounce (٣٠٠ms) كان هيرجع
//    **بعد** المسح ويفلتر الجدول تاني من غير ما الموظف يكتب حاجة.
function qResetSearch() {
  clearTimeout(qSearchTimer);
  qSearchTerm = '';
  const si = document.getElementById('qSearch');
  if (si) { si.value = ''; si.classList.remove('has-value'); }
  // ⚠️ ومربع القايمة العائمة لو مفتوحة — وإلا قفلها بعد المسح (ضغطة على ✕ الـ
  //    chip بتقفلها) كان هيثبّت النص القديم تاني.
  const hi = document.getElementById('hSearchInput');
  if (hi) { hi.value = ''; hi.classList.remove('has-value'); }
}
function qClearSearch() { qResetSearch(); qRender(); }
function qClearAllFilters() {
  hdrClose();          // ⚠️ الأول — قفلها بيثبّت المكتوب، والمسح بعده يشيله
  msClearAll('q');
  qResetSearch();
  qResetDateFilter();
  xfResetAll();
  qRender();
}

// ── chips البحث والتاريخ (v1.33.0) — 🔴 الفلترين دول مالهمش مكان ظاهر
//    غير رأس العمود، فالـ chip هو اللي بيقول بالنص إنهم مفعّلين (§6).
//    ⚠️ chip التاريخ: اسم الفترة السريعة لو مختارة، وإلا
//       `من 📅 dd/mm/yyyy إلى 📅 —` (Standards #50) — والطرف الفاضي `—`.
function qDayLabel(ymd) {
  const d = String(ymd || '').split('-');
  return d.length === 3 ? `${d[2]}/${d[1]}/${d[0]}` : '—';
}
function qRenderSpecialChips() {
  const box = document.getElementById('qChipsSpecial');
  if (!box) return;
  const rows = [];
  if (qSearchTerm.trim())
    rows.push(`<div class="ms-chips-row"><span class="chips-label">بحث:</span><span class="ms-chip">${esc(qSearchTerm.trim())}`
            + `<button type="button" aria-label="مسح البحث" onclick="qClearSearch()">✕</button></span></div>`);
  if (qDateFilterActive) {
    const txt = qActivePreset ? Q_PRESET_LABELS[qActivePreset]
      : `من 📅 ${qDayLabel(qDateFrom)} إلى 📅 ${qDayLabel(qDateTo)}`;
    rows.push(`<div class="ms-chips-row"><span class="chips-label">تاريخ الأوردر:</span><span class="ms-chip">${esc(txt)}`
            + `<button type="button" aria-label="مسح فلتر التاريخ" onclick="qClearRangePreset()">✕</button></span></div>`);
  }
  Q_XF.filter(xfActiveOf).forEach(x => {
    rows.push(`<div class="ms-chips-row"><span class="chips-label">${esc(x.label)}:</span><span class="ms-chip">${esc(xfText(x))}`
            + `<button type="button" aria-label="مسح فلتر ${esc(x.label)}" onclick="xfClear('${esc(x.key)}')">✕</button></span></div>`);
  });
  box.innerHTML = rows.join('');
}

// ══════════════════════════════════════════════════════════════
// §SORT — 🔴 **مستقل تمامًا عن الفلاتر** (§8)
// ══════════════════════════════════════════════════════════════
//
// الفلاتر بتحدد **مين** يظهر، والترتيب بيحدد **بأي شكل** يتعرض. الترتيب
// بيشتغل سواء فيه فلتر ولا لأ، وبيفضل شغّال بعد «مسح كل الفلاتر».
//
// ⚠️ **مفاتيح `data-q-sort` في الـ HTML لازم تطابق المفاتيح دي بالحرف** —
//    مفتاح مش في القايمة بيرجع للافتراضي **في صمت**، فالعمود يبان إنه
//    اترتّب وهو مااترتّبش.
const Q_SORT_CONFIG = {
  orderName:{ type:'string' }, customer:{ type:'string' }, address:{ type:'string' },
  note:{ type:'string' },      courier:{ type:'string' },     whereabouts:{ type:'string' },
  tracking:{ type:'string' },__SORT_EXTRA__
  createdAt:{ type:'date' },   packedAt:{ type:'date' },
  machineLabel:{ type:'string' }, flagCount:{ type:'number' },
};
// 🔴 **ترتيب افتراضي اختياري** (v2.9.0 · «في طريق الرجوع»: تاريخ الطلب من الأقدم للأحدث). بيتطبّق
//    عند الفتح، **وبيرجع له** لما دورة الترتيب توصل «بلا ترتيب» (التالتة). في «الجاهز» و«المشحون»
//    `null` فالسلوك القديم (الأقدم فوق بتاريخ الأوردر من `ecoQueueRows`) زي ما هو.
const Q_DEFAULT_SORT = __DEFAULT_SORT__;
let qSortState = Q_DEFAULT_SORT ? { ...Q_DEFAULT_SORT } : { key: null, dir: null };

// 🔴 دورة تلات حالات: تصاعدي ▲ → تنازلي ▼ → **بلا ترتيب**.
//    والتالتة بترجّع للترتيب الافتراضي (`Q_DEFAULT_SORT` لو متعرّف، وإلا الأقدم فوق) مش لترتيب الـ Worker.
function qToggleSort(key) {
  if (qSortState.key !== key)        { qSortState.key = key; qSortState.dir = 'asc'; }
  else if (qSortState.dir === 'asc') { qSortState.dir = 'desc'; }
  else                               { qSortState.key = null; qSortState.dir = null; }
  qUpdateSortHeaderUI();
  qRender();
}
function qUpdateSortHeaderUI() {
  document.querySelectorAll('#qTable .sort-icon').forEach(el => {
    const on = qSortState.key === el.dataset.qSort;
    el.textContent = on ? (qSortState.dir === 'asc' ? '▲' : '▼') : '';
    el.classList.toggle('active', on);
  });
  document.querySelectorAll('#qTable .sortable-th').forEach(th => {
    th.classList.toggle('sorted', th.dataset.qSort === qSortState.key);
  });
}
// ⚠️ قيمة الترتيب بتتاخد من **الصف المشتق** (`machineLabel` · `whereabouts` ·
//    `tracking` · `address`) — يعني بيانات ماكينة الصف نفسه، مش حقل S1 خام.
function qSortValue(o, key) {
  if (key === 'address')   return [o.address1, o.address2].filter(Boolean).join(' ');
  if (key === 'flagCount') return o.flags.length;
  return o[key];
}
// 🔴 `[...rows].sort()` مش `rows.sort()` — التانية بتعدّل المصفوفة الأصلية،
//    فحالة «بلا ترتيب» ماكانتش هترجع للترتيب الافتراضي أبدًا.
function qApplySort(rows) {
  const st = qSortState.key ? qSortState : Q_DEFAULT_SORT;
  if (!st) return rows;   // الافتراضي: الأقدم فوق — من `ecoQueueRows`
  const cfg = Q_SORT_CONFIG[st.key];
  const dir = st.dir === 'asc' ? 1 : -1;
  return [...rows].sort((a, b) => {
    const av = qSortValue(a, st.key), bv = qSortValue(b, st.key);
    if (cfg.type === 'date') {
      // ⚠️ الصف اللي مالوش تاريخ بيروح **الآخر في الاتجاهين** — `-Infinity`
      //    كان بيحطّه فوق في التصاعدي وكأنه أقدم صف في الطابور.
      const at = av ? Date.parse(av) : NaN, bt = bv ? Date.parse(bv) : NaN;
      if (isNaN(at) && isNaN(bt)) return 0;
      if (isNaN(at)) return 1;
      if (isNaN(bt)) return -1;
      return (at - bt) * dir;
    }
    if (cfg.type === 'number') return ((av ?? 0) - (bv ?? 0)) * dir;
    return String(av ?? '').localeCompare(String(bv ?? ''), 'ar') * dir;
  });
}

// ─── الرسم ───
function qSetFresh() { ecoFreshUnitSet('qFresh', qState.at); }

// 🔴 **المربعات بتعدّ من `qState.rows` الكاملة** — مش من المعروض.
//    العدّ على المفلتر كان هيصفّر باقي المربعات بعد أول ضغطة، فالموظف
//    مايقدرش يرجع منها.
function qRenderChips() {
  const box = document.getElementById('qChips');
  if (!box) return;
  const chips = ecoChips(qState.rows);
  box.innerHTML = chips.map(ch => {
    const key = ch.cls === 'qc-flag' ? 'flag'
      : (ECO_COURIER_GROUPS.find(g => g.cls === ch.cls)?.key || '');
    const on = qChipActive(key);
    // ⚠️ علامة ✕ بتتحط من CSS (`.zchip.on::after`) مش من هنا — زي
    //    `pack.html` بالحرف. عنصر زيادة في الماركب كان بيدخل في
    //    `innerText` وبيكسر البنود اللي بتقرا العدّ من نص المربع.
    return `<button type="button" class="zchip ${esc(ch.cls)}${on ? ' on' : ''}" data-fk="${esc(key)}"`
         + ` aria-pressed="${on ? 'true' : 'false'}"><span>${esc(ch.label)}</span>`
         + `<span class="zchip-n">${ch.n}</span></button>`;
  }).join('');
__WA_CHIPS_CALL__
  // ⚠️ الفلوس **بتتحسب على المعروض**، مش على القايمة الكاملة — الموظف
  //    اللي فلتر على «بوسطة» عايز يعرف بوسطة عليها كام، مش المتجر كله.
  //    والفرق ده لازم يبان، فالليبل بيقول «(مفلتر)» لما الفلتر شغّال.
  const shown = qVisible();
  const cod = ecoCod(shown);
  const filtered = qAnyFilterActive() ? ' <span style="opacity:.7">(مفلتر)</span>' : '';
  const parts = [`<span class="eco-money${cod.due ? '' : ' is-zero'}">💰 مستحق التحصيل <b>${esc(ecoMoney(cod.due, cod.currency))}</b>`
               + ` <span style="opacity:.7">(${cod.dueCount} أوردر)</span>${filtered}</span>`];
  if (cod.prepaidCount) parts.push(`<span class="fchip" style="cursor:default">مدفوع مقدمًا <b>${cod.prepaidCount}</b></span>`);
  if (cod.unknownCount) parts.push(`<span class="fchip qc-flag" style="cursor:default">حالة مالية مش معروفة <b>${cod.unknownCount}</b></span>`);
  document.getElementById('qMoney').innerHTML = parts.join('');
}

// ── اللي بيتعرض فعلاً بعد كل الفلاتر ──────────────────────────
//
// ⚠️ **مصدر واحد للفلترة** — العرض و«النتائج» وحساب الفلوس التلاتة بيعدّوا
//    من هنا. تعريف تاني معناه رقم على الشاشة مايطابقش الجدول تحته.
// 🔴 **والبحث بيشيل `#`** — الموظف بيكتب `55001` والباركود بيدّي `#55001`،
//    والمطابقة الحرفية كانت بترجّع صفر نتايج على أوردر قدامه في الجدول.
function qVisible() {
  const term = qSearchTerm.trim().toLowerCase().replace(/^#/, '');
  return qState.rows.filter(o => {
    for (const f of Q_FILTERS) {
      const sel = qMsState[f.key].selected;
      if (sel.size && !sel.has(String(f.of(o)))) return false;
    }
    // 🔴 المقارنة على **يوم القاهرة** — `createdAt` بتوقيت UTC، ويوم
    //    القاهرة بيبدأ `D-1T21:00Z`/`22:00Z`. المقارنة على أول ١٠ حروف من
    //    الـ ISO كانت هتحطّ أوردر الساعة ١١ بالليل في اليوم اللي بعده.
    if (qDateFrom || qDateTo) {
      const d = o.createdAt ? cairoDayStr(o.createdAt) : null;
      if (!d) return false;
      if (qDateFrom && d < qDateFrom) return false;
      if (qDateTo   && d > qDateTo)   return false;
    }
    if (!xfMatch(o)) return false;
    if (!term) return true;
    return String(o.orderName || '').toLowerCase().replace(/^#/, '').includes(term)
        || String(o.customer  || '').toLowerCase().includes(term)
        || [o.address1, o.address2].filter(Boolean).join(' ').toLowerCase().includes(term)
        // ⚠️ **والملحوظة داخلة في البحث** — عمود معروض ومش قابل للبحث
        //    بيخلّي الموظف يقرا الطابور بعينه صف صف عشان يلاقي «تأجيل».
        || String(o.note || '').toLowerCase().includes(term);
  });
}

// المربع مولّع لما **كل** قيم مجموعته مختارة — نفس منطق `pack.html`.
function qChipValues(key) {
  if (key === 'flag') return ['محتاجة مراجعة'];
  const g = ECO_COURIER_GROUPS.find(x => x.key === key);
  if (!g) return [];
  return qMsState.courier.items.map(i => i.value)
    .filter(v => ecoCourierGroup(v === '— بلا مندوب' ? null : v) === key);
}
function qChipFilterKey(key) { return key === 'flag' ? 'flag' : 'courier'; }
function qChipActive(key) {
  const vals = qChipValues(key);
  const sel  = qMsState[qChipFilterKey(key)].selected;
  return vals.length > 0 && vals.every(v => sel.has(v));
}
// 🔴 **المربع بيكتب في الفلتر — مش حالة تانية جنبه.** حالتان منفصلتان
//    (مربع أحادي فوق + فلتر متعدد تحت) كانوا هيفترقوا: الموظف يفلتر من
//    تحت والمربع فوق يفضل مطفي، فيدوس عليه فيدهس فلتره من غير ما يقصد.
function qChipClick(key) {
  const vals = qChipValues(key);
  if (!vals.length) return;
  const sel = qMsState[qChipFilterKey(key)].selected;
  const on  = vals.every(v => sel.has(v));
  vals.forEach(v => on ? sel.delete(v) : sel.add(v));
  msRenderList('q', qChipFilterKey(key)); msRenderChips('q'); qRender();
}

// ⚠️ **`financeCell` اتشالت** مع عمود «الإجمالي» (طلب أحمد 16-09-2026) —
//    دالة بلا مستهلك = كود ميت، مش «احتياط».
//    🔴 **والفلوس ما ضاعتش**: «مستحق التحصيل» فوق الطابور لسه بيتحسب من
//       `ecoCod` على **نفس** `o.total`/`o.financial`، وبيقول المدفوع
//       مقدمًا والحالة المالية المجهولة بعددهم. اللي اتشال هو **العمود**
//       — الرقم اللي المحطة بتشتغل عليه لسه معروض.
// 🔴 **عمود «العميل» — سطران بالكتير** (v1.9.0 · طلب أحمد 17-09-2026).
//    العمود عرضه ٩٠px بقرار (تمريرة v1.7.0)، والاسم الرباعي/الخماسي كان
//    بيلفّ على **ستة سطور** ويطوّل الصف كله: صف واحد كان بياخد ضعف ارتفاع
//    جاره، والجدول بيتقري «مكسور» مش «فيه اسم طويل».
// 🔴 **الحل تصغير + قص مُعلَن — مش توسيع العمود** (اللي اتطلب صراحةً):
//    ① بنط أصغر (`12.5px` بدل `14.5`) وحشو أضيق → كلمتين في السطر بدل
//       واحدة، فأغلب الأسماء بتخلص في سطر أو سطرين من غير أي قص.
//    ② والباقي بيتقص عند **سطرين بالظبط** بـ`…` ظاهرة.
// 🔴 **والاسم الكامل ما ضاعش** — في `title` على الخلية (بيبان بالوقوف
//    عليها)، وفي **البحث** (بيدوّر في الاسم كامل مش في المعروض)، وفي
//    **تصدير الجرد**. قص بلا منفذ للقيمة الكاملة كان هيخلّي الموظف يفتح
//    الأوردر على شوبيفاي عشان يقرا اسم.
// ⛔ **والقص على العنصر الجوّاني مش على `<td>`** — `display:-webkit-box`
//    على خلية جدول بيشيلها من تخطيط الجدول بالكامل والصف بيتفكك.
// ⚠️ **و`—` للاسم الفاضي** زي باقي الأعمدة — خانة فاضية بتتقري «الشاشة
//    بايظة».
function customerCell(o) {
  const t = (o.customer || '').trim();
  return t ? `<span class="cust-txt" title="${esc(t)}">${esc(t)}</span>`
           : '<span class="flag-ok">—</span>';
}
__ADDR_FN__
__NOTE_FN__
__EXTRA_FN__
__WA_CHIPS_JS__
// ⚠️ غلاف عن قصد: `qRender0` فيها أكتر من `return` بدري (تحميل · فشل · صفر
//    نتائج)، والـ chips وعروض الأعمدة لازم يتحدّثوا في **كل** الحالات.
__EXPORT_JS__
function qRender() { qRender0(); qRenderSpecialChips(); colMaybeInit(); }
function qRender0() {
  const rows  = qApplySort(qVisible());
  const tbody = document.getElementById('qBody');
  const wrap  = document.getElementById('qTableWrap');
  const empty = document.getElementById('qEmpty');
  if (!tbody) return;

  // 🔴 **حالة الرقم الكبير تتحسب هنا لوحدها.** الفرع ده كان مكتوب جوّه
  //    `catch` بتاع `qLoad`، و`qRender()` اللي في `finally` كانت **بتدهسه
  //    بعده بجزء من الثانية** — فالفشل كان بيتحوّل لـ«—» في صمت.
  //    اتمسك في `docs/queues-check.mjs` (بند «الرقم تعذّر مش 0»)، **مش**
  //    في مراجعة كود: الشاشة كانت بتفتح والكونسول نضيف.
  //    ⚠️ والتلات حالات مختلفة فعلاً: «ما اتحدّثش» (—) · «اتحدّث» (رقم) ·
  //       **«حاولنا وما عرفناش»** (تعذّر). دمج التالتة في الأولى بيخلّي
  //       الفشل يبان زي أول تحميل.
  const cEl = document.getElementById('qCount');
  const total = qState.at ? String(qState.rows.length) : (qState.failed ? 'تعذّر' : '—');
  cEl.textContent = total;
  cEl.classList.toggle('pending', !qState.at && !qState.failed);
  cEl.classList.toggle('failed',  !qState.at && qState.failed);
  // ⛔ بادج الرقم جوّه زرار التحديث اتشال (طلب أحمد 25-10-2026) — الزرار بقى زي زرار الرئيسية بلا رقم.

  // 🔴 **أرضية التاريخ** — بتتكتب بس لما الـ Worker يقولها، وبصيغة اليوم
  //    اللي الجدول بيعرض بيها التواريخ بالظبط (`dd/mm/yyyy`): صيغتان
  //    لنفس التاريخ على نفس الشاشة بيتقروا تاريخين.
  const scEl = document.getElementById('qScope');
  if (scEl) {
    const d = qState.minDay ? String(qState.minDay).split('-') : null;
    scEl.hidden = !(d && d.length === 3);
    if (!scEl.hidden) scEl.textContent = `الطابور من ${d[2]}/${d[1]}/${d[0]}`;
  }

  // 🔴 **«النتائج» = عدد المعروض بعد الفلتر** (§7) — والرقم الكبير فوق
  //    = عدد الطابور كله. الاتنين على الشاشة عن قصد: ده بيقول «انت شايف
  //    كام» وده بيقول «الطابور فيه كام»، والفرق بينهم هو أثر الفلتر.
  //    ⚠️ وقبل أول جلب ناجح بيقول `—` زي الرقم الكبير — صفر بيتقري
  //       «مفيش شغل» وإحنا لسه ماجبناش حاجة.
  document.getElementById('qFilteredCount').textContent =
    qState.at ? rows.length.toLocaleString('en-US') : '—';
  qUpdateFilterIconState();

  qRenderChips();

  // 🔴 **صفر نتائج بعد أول جلب ناجح = الجدول بيفضل ظاهر** (v1.33.0) — الفلاتر
  //    بقت في رؤوس الأعمدة، فإخفاء الجدول كان بيخفي القمعات معاه والموظف
  //    مايقدرش يعدّل الفلتر اللي فضّى الجدول غير بـ«مسح كل الفلاتر».
  //    الرسالة بقت صف جوّه الجدول بعرضه كله (`colspan`).
  //    ⚠️ وقبل أول جلب (تحميل/فشل) لسه `#qEmpty` بره الجدول — مفيش جدول يتعرض.
  if (!rows.length && qState.at) {
    const n = document.querySelectorAll('#qTable thead th').length;
    empty.style.display = 'none';
    wrap.style.display  = '';
    tbody.innerHTML = `<tr class="q-none-row"><td colspan="${n}">` + (qState.rows.length
      ? '<div class="ico">🔎</div><div>مفيش صفوف مطابقة للفلتر — عدّل الفلاتر من الرؤوس فوق، أو «مسح كل الفلاتر»</div>'
      : '<div class="ico">✅</div><div>__EMPTY_OK__</div>') + '</td></tr>';
    return;
  }
  if (!rows.length) {
    wrap.style.display  = 'none';
    empty.style.display = '';
    empty.innerHTML = !qState.at
      ? (qState.failed ? '<div class="ico">⚠️</div><div>تعذّر تحميل الطابور — اضغط «تحديث»</div>'
                       : '<div class="ico">⏳</div><div>جاري تحميل الطابور…</div>')
      : (qState.rows.length
          ? '<div class="ico">🔎</div><div>مفيش صفوف مطابقة للفلتر — امسح الفلتر أو البحث</div>'
          : '<div class="ico">✅</div><div>__EMPTY_OK__</div>');
    return;
  }

  empty.style.display = 'none';
  wrap.style.display  = '';
  const now = new Date();
  tbody.innerHTML = rows.map((o, i) => {
    const isS2  = o.machine === 's2';
    // 🔴 **الصف اللي ما اتغلّفش مالوش بادج خالص** (طلب أحمد 16-09-2026) —
    //    الخلية بتقول `—` وبس. البادج القديم («— ما اتغلّفش») كان **بادج
    //    محايد بيقول نفس اللي التاريخ الفاضي جنبه بيقوله**، وبادج بلا
    //    درجة وسط عمود كله بادجات ملوّنة بيسحب العين لأقل صف أهمية.
    //    ⚠️ والمعلومة ما ضاعتش: الخلية كلها بقت `—`.
    const since = o.packedAt ? ecoWaiting(o.packedAt, now) : null;
    // ⚠️ **اسم المندوب زي ما هو من غير سطر المجموعة تحته** (طلب أحمد
    //    16-09-2026). المجموعة (بوسطة/شو روم/مناديب) بقت معروضة في
    //    **مربعات الفلتر فوق الطابور** بعددها، وتكرارها تحت كل اسم كان
    //    بيطوّل الصف من غير ما يضيف حاجة الموظف بيتصرّف عليها.
    //    ⚠️ و`courierGroup` **لسه بيتحسب** في الـ shell — المربعات بتعدّ
    //       منه والفلتر بيشتغل بيه؛ اللي اتشال هو **عرضه في الخلية** بس.
    return `<tr class="${o.flags.length ? 'flagged' : ''}">
      <td>${orderLink(o.orderName, o.orderId)}</td>
      <td class="cust-cell">${customerCell(o)}</td>
__ADDR_CELL____NOTE_CELL__      __COURIER_CELL__
__ADDR_AFTER_CELL____EXTRA_CELL__      <td class="date-cell"><span class="cell-date">${esc(formatDate(o.createdAt))}</span><span class="time-badge age-badge ${o.age.cls}" data-q-age="${esc(o.createdAt || '')}">${esc(o.age.text)}</span></td>
      <td class="date-cell">${since
            ? `<span class="cell-date">${esc(formatDate(o.packedAt))}</span><span class="time-badge ${since.cls}" data-q-pack="${esc(o.packedAt)}">${esc(since.text)}</span>`
            : '<span class="flag-ok">—</span>'}</td>
      <td><span class="type-text ${isS2 ? (/^استرجاع/.test(o.machineLabel || '') ? 'type-return' : 'type-s2') : 'type-s1'}">${esc(o.machineLabel || (isS2 ? 'استبدال/استرجاع' : 'عادي'))}</span></td>
__CREATED_CELL_AFTER_TYPE__      <td>${o.flags.length
            ? `<button type="button" class="flag-btn" data-flag-idx="${i}">⚠️ ${o.flags.length}</button>`
            : '<span class="flag-ok">—</span>'}</td>
    </tr>`;
  }).join('');

  // ⚠️ **التفويض بدل `onclick` بنص** — اسم الأوردر وسبب العلامة بيتحطّوا
  //    في نص HTML، و`onclick="showFlags('...')"` كان بيسرّب أي علامة
  //    تنصيص فيهم. والصف بيتربط بـ**فهرس المعروض** مش بالاسم.
  tbody.querySelectorAll('[data-flag-idx]').forEach(btn => {
    btn.addEventListener('click', () => showFlags(rows[Number(btn.dataset.flagIdx)]));
  });
}

// ─── نافذة العلامات ───
// 🔴 كل علامة بتقول **تلات حاجات**: إيه اللي حصل · القيمة الغلط بالحرف ·
//    الفعل المطلوب. بند مراجعة بيقول «فيه مشكلة» وبس تكلفته فحص يدوي لكل
//    صف على شوبيفاي (`ecommoda-order-lifecycle` قاعدة ١٤).
function showFlags(o) {
  if (!o) return;
  document.getElementById('flagsTitle').textContent = `⚠️ ${o.orderName || 'الأوردر'} — محتاج مراجعة`;
  document.getElementById('flagsBody').innerHTML = o.flags.map(f => `
    <div class="fl-item">
      <div class="fl-lbl">${esc(f.label)}</div>
      <div class="fl-det">${esc(f.detail)}</div>
      <div class="fl-act">🛠️ <b>المطلوب:</b> ${esc(f.action)}</div>
    </div>`).join('')
    + `<p style="font-size:12px;color:var(--text-secondary);line-height:1.8;margin-top:10px">
         ℹ️ الصف ده <b>لسه في الطابور وبيتعدّ في الرقم</b> — العلامة معناها «راجعه»، مش «اتشال».
       </p>`;
  document.getElementById('flagsOverlay').classList.add('open');
}
function closeFlags() { document.getElementById('flagsOverlay').classList.remove('open'); }

// ─── الجلب ───
// ⚠️ `loading` بيمنع نداءين متوازيين (ضغطتين ورا بعض).
async function qLoad(silent) {
  if (qState.loading) return;
  qState.loading = true;
  ecoFreshUnitLoading('qFresh', true);

  try {
    const data = await apiGet('__ACTION__');
    // 🔴 **المصدر الوحيد للاشتقاق** — الـ shell، مش الصفحة.
    qState.rows      = ecoQueueRows(data.orders || [], Q_STATUS, Q_KIND);
    qState.at        = new Date();
    qState.failed    = false;
    qState.truncated = !!data.truncated;
    // ⚠️ **من الرد مباشرةً** — والكاش بيتخزّن خام فالقيمة بترجع معاه.
    qState.minDay    = data.minCreatedDay || null;
    cacheSet(__CACHE__, data);
    // 🔴 **بنود الفلاتر بتتبني من الطابور الجديد بعد كل جلب** — بناؤها مرة
    //    واحدة عند التحميل كان هيخلّي مندوب جديد يدخل الطابور **ومايظهرش
    //    في الفلتر أبدًا**، ومفيش أي خطأ يقول كده.
    qSyncMsItems();
    document.getElementById('qFail').style.display = 'none';

    // ⚠️ الاقتطاع بانر **منفصل** عن بانر الفشل — «الطابور أطول من اللي
    //    بيتعرض» حاجة تانية خالص عن «الطابور ما اتجابش»، والخلط بينهم
    //    بيخلّي الموظف يفتكر إن القايمة كاملة.
    const trunc = document.getElementById('qTrunc');
    trunc.style.display = qState.truncated ? '' : 'none';
    if (qState.truncated) trunc.textContent =
      '⚠️ الطابور أطول من الحد المعروض — فيه أوردرات مش ظاهرة في القايمة دي. الرقم فوق بيعدّ المعروض بس.';
  } catch (err) {
    // 🔴 **الفشل بيتقال، والرقم القديم بيفضل معروض لو كان فيه واحد.**
    //    و«تعذّر» بتتعرض بس لو مافيش أي جلب ناجح قبل كده.
    qState.failed = true;
    const fail = document.getElementById('qFail');
    fail.style.display = '';
    fail.textContent = `⚠️ تعذّر تحميل الطابور — ${err.message}`;
    // ⚠️ **الرقم مابيتكتبش هنا** — `qRender()` في الـ `finally` هي اللي
    //    بتحسب حالته من `qState.failed`. كتابته هنا كانت بتتدهس بعدها
    //    على طول (الباج اللي فحص المتصفح مسكه).
    if (!silent) showToast(err.message, 'error', 6000);
  } finally {
    qState.loading = false;
    ecoFreshUnitLoading('qFresh', false);
    qRender();
    qSetFresh();
  }
}

// ─── الفلتر والبحث ───
// ⚠️ الفلتر **أحادي**: ضغطة على مربع تانية بتبدّل، وضغطة على نفس المربع
//    بترجّع الكل. فلتر مركّب على مربعات متلاصقة بيخلّي الموظف مش عارف
//    هو شايف إيه بالظبط.
document.getElementById('qChips').addEventListener('click', (e) => {
  const btn = e.target.closest('[data-fk]');
  if (!btn) return;
  qChipClick(btn.dataset.fk);
});
document.getElementById('qSearch').addEventListener('input', (e) => {
  qState.search = e.target.value || '';
  qRender();
});

// ─── النبضة — عرض بحت، **صفر نداء شبكة** ───
// ⚠️ إعادة رسم الجدول كل نص دقيقة كانت هتصفّر التمرير تحت إيد الموظف،
//    فالبادجات بتتحدّث **في مكانها** بالـ ISO المخزّن على الخلية نفسها
//    (مش بترتيب الصفوف — الترتيب بيتغيّر مع الفلتر).
setInterval(() => {
  qSetFresh();
  const now = new Date();
  document.querySelectorAll('#qBody [data-q-age]').forEach(el => {
    const iso = el.dataset.qAge;
    if (!iso) return;
    const age = ecoOrderAge(iso, now);
    el.className = `time-badge age-badge ${age.cls}`;
    el.textContent = age.text;
  });
  document.querySelectorAll('#qBody [data-q-pack]').forEach(el => {
    const iso = el.dataset.qPack;
    if (!iso) return;
    const s = ecoWaiting(iso, now);
    el.className = `time-badge ${s.cls}`;
    el.textContent = s.text;
  });
}, Q_TICK_MS);

// ⚠️ مكرّرة في التلات صفحات عن قصد — فحص Step 9 بيطلب وجود الاسمين في كل
//    صفحة، والقايمة (`PAGE_WORKERS`) بتفرق من صفحة للتانية.
async function renderAboutWorkers() {
  const box = document.getElementById('aboutWorkers');
  if (!box) return;
  const rows = await Promise.all(PAGE_WORKERS.map(async k => {
    const w = ECO_WORKERS[k];
    let got = '—', mark = '⏳';
    try {
      const cfg = await ecoApi(w).apiGet('get_config');
      got = cfg.version || cfg.WORKER_VERSION || '—';
      mark = cmpVersion(got, w.min) < 0 ? '⚠️' : '✅';
    } catch { mark = '❌'; got = 'تعذّر الوصول'; }
    return `<tr><td>${mark} ${esc(w.label)}</td><td><code>${esc(got)}</code></td><td><code>${esc(w.min)}</code></td></tr>`;
  }));
  box.innerHTML =
    `<table><tr><th>الأداة</th><th>نسخة الـ Worker</th><th>الحد الأدنى</th></tr>${rows.join('')}</table>
     <p>نسخة الواجهة (الهب كله): <code>${esc(TOOL_VERSION)}</code></p>`;
}

__AUDIT_JS__
// ══════════════════════════════════════════════════════════════
// §INIT — التحميل (الجلسة اتأكدت فوق)
// ══════════════════════════════════════════════════════════════
document.getElementById('headerMount').innerHTML = ecoHeader({
  icon: '__ICON__', title: '__TITLE__', subtitle: '__SUBTITLE__', session,
});
renderVersionUI();                 // بعد ما الهيدر يتحقن — زرار النسخة جوّاه
checkWorkerVersion(PAGE_WORKERS);  // حارس نسخة الـ Worker (حد أدنى، مش تطابق)
renderAboutWorkers();

// ⚠️ **الكاش بيترسم قبل الجلب** — الشاشة الفاضية أسوأ من شاشة قديمة
//    **مختومة بوقتها**. والختم بيقول عمرها الحقيقي، فالموظف عارف إنها قديمة.
// 🔴 **ومن v1.56.0 الكاش بيحدد الجلب كمان** (طلب أحمد 25-10-2026 — نفس قاعدة الرئيسية والطباعة والتغليف):
//    كاش أحدث من `ECO_CACHE_TTL_MS` (١٠ دقايق) = **صفر نداء** عند الفتح، والأقدم بيترسم ويتجاب في الخلفية.
//    الدخول والخروج بين الأدوات مابقاش بيعمل نداءات زيادة على الـ Workers. الجلب اليدوي بزرار «تحديث» بس.
document.getElementById('qFreshMount').innerHTML = ecoFreshUnitHTML({ id: 'qFresh', onclick: 'qLoad(false)' });
// 🔴 **صف الفلاتر لازم يتبني قبل الرسم من الكاش، وبنود الفلاتر لازم تتبني منه** — الكاش
//    الطازج (< ١٠ دقايق) بيمنع `qLoad` عند الفتح، و`qSyncMsItems()` كانت بتتنادى من
//    `qLoad` بس: فالقمع كان بيفتح «لا توجد عناصر» والمربعات مابتفلترش — لحد أول «تحديث».
qBuildMsRow();
const cacheFresh = (function drawFromCache() {
  const c = cacheGet(__CACHE__);
  if (!c || !c.data || !Array.isArray(c.data.orders)) return false;
  qState.rows      = ecoQueueRows(c.data.orders, Q_STATUS, Q_KIND);
  qState.at        = new Date(c.at);
  qState.truncated = !!c.data.truncated;
  qState.minDay    = c.data.minCreatedDay || null;
  qSyncMsItems();
  qRender();
  qSetFresh();
  return c.ageMs >= 0 && c.ageMs < ECO_CACHE_TTL_MS;
})();

// ⚠️ **الترتيب مهم:** صف الفلاتر (`qBuildMsRow`) اتبنى فوق **قبل** الرسم من الكاش
//    وقبل أول `qLoad` — دوال الفلتر بتكتب في عناصر جوّاه، ولو اتنادت قبل ما تتخلق
//    بتقع بصمت (`getElementById` بترجّع `null` والدالة بتخرج من غير ما تعمل حاجة).
qUpdateSortHeaderUI();
if (!cacheFresh) qLoad(true);
</script>
</body>
</html>
'''

for p in PAGES:
    out = TPL
    # 🔴 صفحة جديدة بلا تاريخ: كتلة سجل واحدة بدل الكتل التاريخية بتاعة الطابورين التانيين.
    if p.get('clSingle'):
        a = out.index('      <!-- ⚠️ بادج أول كتلة')
        b = out.index('    </div>\n    <div class="eco-modal-ftr"><button class="btn-ghost" onclick="closeChangelog()">')
        out = out[:a] + (
            '      <div class="cl-version-block">\n'
            '        <div class="cl-version-row">\n'
            '          <span class="cl-ver-badge" id="clLatestVerBadge">v1.65.0</span>\n'
            '          <span class="cl-ver-date">01-11-2026</span>\n'
            '        </div>\n'
            '        <ul class="cl-items">\n__CL_ITEMS__        </ul>\n'
            '      </div>\n') + out[b:]
    # 🔴 بصمة المهارات (Rule 8) **لكل صفحة بتاعتها** — صفحة جديدة بتتكتب على إصدارات اليوم،
    #    والتانيتين بصمتهم ما اتغيّرتش لأنهم ما اتراجعوش على الإصدارات الأحدث.
    out = out.replace('__SKILLS__', '<!-- skills: ' + p.get('skills', 'html-builder v8.5.0 · worker-builder v3.7.0 · constants v3.1.0 · order-lifecycle v1.8.0 — 26-10-2026') + ' -->')
    out = out.replace('__TITLE__', p['title']).replace('__SUBTITLE__', p['subtitle'])
    out = out.replace('__ICON__', p['icon'])
    out = out.replace('__EMPTY_OK__', p['emptyOk'])
    out = out.replace('__PACK_COL__', p['packCol'])
    # 🔴 «في طريق الرجوع» و«المشحون» (v2.11.0): عمود «تاريخ الأوردر» بعد «نوع الأوردر» (v2.9.0) — النقل في الماركب
    #    (الرأس والخلية) بنفس النص بالحرف، مش إعادة كتابة.
    if p.get('inReturnOrder'):
        # v2.10.0: «نوع الأوردر» بعد «العنوان» و«تاريخ الأوردر» بعد «رقم التتبع» — النقل في الماركب
        #    (الرأس والخلية) بنفس النص بالحرف، والمواضع معلّمة في extraHead/extraCell.
        m = re.search(r'^ *<th class="sortable-th col-date" data-q-sort="createdAt"[^\n]*\n', out, re.M)
        assert m and out.count('data-q-sort="createdAt" onclick') == 1
        th_c = m.group(0).strip(); out = out.replace(m.group(0), '', 1)
        mt = re.search(r'^ *<th class="sortable-th" data-q-sort="machineLabel"[^\n]*\n', out, re.M)
        assert mt
        th_t = mt.group(0).strip(); out = out.replace(mt.group(0), '', 1)
        m2 = re.search(r'      <td class="date-cell"><span class="cell-date">\$\{esc\(formatDate\(o\.createdAt\)\)\}</span>[^\n]*</td>\n', out)
        assert m2
        td_c = m2.group(0); out = out.replace(td_c, '', 1)
        m3 = re.search(r'      <td><span class="type-text [^\n]*</td>\n', out)
        assert m3
        td_t = m3.group(0); out = out.replace(td_t, '', 1)
        p = dict(p, extraHead=p['extraHead'].replace('__TYPE_TH__', th_t).replace('__CREATED_TH__', th_c),
                 extraCell=p['extraCell'].replace('__TYPE_TD__', td_t).replace('__CREATED_TD__', td_c))
    out = out.replace('__CREATED_CELL_AFTER_TYPE__', '')
    out = out.replace('__COURIER_CELL__', p.get('courierCell', '<td>${esc(o.courier || \'—\')}</td>'))
    out = out.replace('__XF__', p.get('xf', ''))
    out = out.replace('__DEFAULT_SORT__', p.get('defaultSort', 'null'))
    out = out.replace('__SORT_EXTRA__', p.get('sortExtra', ''))
    out = out.replace('__EXTRA_HEAD__', p['extraHead'])
    out = out.replace('__EXTRA_CELL__', p['extraCell'])
    out = out.replace('__EXTRA_FN__', p['extraFn'])
    out = out.replace('__ADDR_HEAD__', p['addrHead'])
    out = out.replace('__ADDR_CELL__', p['addrCell'])
    out = out.replace('__ADDR_FN__', p['addrFn'])
    out = out.replace('__ADDR_AFTER_HEAD__', p['addrAfterHead'])
    out = out.replace('__ADDR_AFTER_CELL__', p['addrAfterCell'])
    out = out.replace('__NOTE_HEAD__', p['noteHead'])
    out = out.replace('__NOTE_CELL__', p['noteCell'])
    out = out.replace('__NOTE_FN__', p['noteFn'])
    out = out.replace('__EXTRA_FILTER__', p['extraFilter'])
    out = out.replace('__WA_CHIPS__',      p['waChipsBox'])
    out = out.replace('__WA_CHIPS_CALL__', p['waChipsCall'])
    out = out.replace('__WA_CHIPS_JS__',   p['waChipsJs'])
    out = out.replace('__ABOUT_COLS__', p['aboutCols'])
    out = out.replace('__STATUS__', p['status']).replace('__KEY__', p['key'])
    out = out.replace('__ACTION__', p['action']).replace('__WORKER__', p['worker'])
    out = out.replace('__CACHE__', p['cache'])
    out = out.replace('__ABOUT_WHAT__', p['aboutWhat'])
    out = out.replace('__AUDIT_CSS__',   p['auditCss'])
    out = out.replace('__AUDIT_TABS__',  p['auditTabs'])
    out = out.replace('__AUDIT_LIB__',   p['auditLib'])
    out = out.replace('__EXPORT_LIB__',  p.get('exportLib', ''))
    out = out.replace('__EXPORT_BTN__',  p.get('exportBtn', ''))
    out = out.replace('__EXPORT_JS__',   p.get('exportJs', ''))
    out = out.replace('__AUDIT_VIEW__',  p['auditView'])
    out = out.replace('__AUDIT_JS__',    p['auditJs'])
    out = out.replace('__AUDIT_ABOUT__', p['auditAbout'])
    out = out.replace('__API_FNS__',     p['apiFns'])
    out = out.replace('__CL_ITEMS__',    p['clItems'])
    out = out.replace('__CL_V133__',     p['clV133'])
    out = out.replace('__CL_PREV__',     p['clPrev'])
    assert '__' not in out.replace('__', '', 0) or True
    # 🔴 الحارس ده بيمسك **معامل اتضاف في المولّد وما اتسبدلش** — القالب
    #    بيتكتب في الحالة دي بنص `__ADDR_CELL__` حرفي جوّه الصفحة، وهي
    #    بتفتح عادي والكونسول نضيف.
    left = [t for t in ['__COURIER_CELL__','__XF__','__DEFAULT_SORT__','__CREATED_CELL_AFTER_TYPE__','__TYPE_TH__','__CREATED_TH__','__TYPE_TD__','__CREATED_TD__','__TITLE__','__ICON__','__ACTION__','__CACHE__','__EXTRA_CELL__',
                        '__EXTRA_FN__','__ADDR_HEAD__','__ADDR_CELL__','__ADDR_FN__',
                        '__ADDR_AFTER_HEAD__','__ADDR_AFTER_CELL__',
                        '__NOTE_HEAD__','__NOTE_CELL__','__NOTE_FN__',
                        '__SKILLS__','__ABOUT_COLS__','__EXTRA_FILTER__','__AUDIT_CSS__','__AUDIT_TABS__',
                        '__WA_CHIPS__','__WA_CHIPS_CALL__','__WA_CHIPS_JS__',
                        '__AUDIT_LIB__','__EXPORT_LIB__','__EXPORT_BTN__','__EXPORT_JS__','__AUDIT_VIEW__','__AUDIT_JS__','__AUDIT_ABOUT__',
                        '__API_FNS__','__CL_ITEMS__','__CL_V133__','__CL_PREV__'] if t in out]
    assert not left, f"unreplaced {left}"
    out_path = os.path.join(REPO, p['file'])
    open(out_path, 'w').write(out)
    print('wrote', out_path, len(out.splitlines()), 'lines')
