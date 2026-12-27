// ══════════════════════════════════════════════════════════════
// §COURIER-DIR — دليل المناديب: الاسم بالعربي + نشط/غير نشط (v2.35.0)
// ══════════════════════════════════════════════════════════════
// المصدر: `get_courier_profiles` في `courier-names-worker` (≥ 2.1.0 · D1 بس).
// 🔴 **للعرض بس.** القيمة اللي بتتبعت للـ Workers وبتتكتب على الأوردر وفي `value`/`data-*`
//    هي اسم شوبيفاي (الإنجليزي) زي ما هو — العربي بيتحط وقت الرسم.
// ⚠️ فشل التحميل = كل الأسماء بالإنجليزي وكلهم نشطين — وبيتقال للموظف مش بيتسكت عليه.
// بيتحمّل بعد `hub-config.js` و`core.js`.
const ECO_COURIER_DIR_KEY = 'dco_courier_dir';
const ecoCourierApi = ecoApi(ECO_WORKERS.couriers);
let ecoCourierMap = {};          // مفتاح مطبَّع → { nameAr, active, hasPhoto, phonePrimary, phoneSecondary }
let ecoCourierState = 'idle';    // idle | ok | error
let ecoCourierBusy = null;
let ecoCourierShowInactive = false;
const ecoCourierListeners = [];

const ecoCourierKey = (n) => String(n ?? '').replace(/\s+/g, ' ').trim().toLowerCase();
try {
  // الكاش: أول رسم بعد التنقل بين الصفحات يطلع بالعربي على طول (بلا تليفونات).
  ecoCourierMap = JSON.parse(sessionStorage.getItem(ECO_COURIER_DIR_KEY) || '{}') || {};
} catch { ecoCourierMap = {}; }

function ecoCourierInfo(name)   { return ecoCourierMap[ecoCourierKey(name)] || null; }
function ecoCourierLabel(name)  { const p = ecoCourierInfo(name); return (p && p.nameAr) || String(name ?? ''); }
function ecoCourierActive(name) { const p = ecoCourierInfo(name); return !p || p.active !== false; }
// للبحث: بالعربي أو بالإنجليزي
function ecoCourierHay(name)    { return `${ecoCourierLabel(name)} ${name ?? ''}`.toLowerCase(); }

// قايمة اختيار: غير النشطين بيستخبّوا إلا لو الزرار مفتوح أو `keep(name)` (مختار أصلاً).
function ecoCourierSplit(names, keep) {
  const inactive = names.filter(n => !ecoCourierActive(n));
  const shown = names.filter(n => ecoCourierActive(n) || ecoCourierShowInactive || (keep && keep(n)));
  return { shown, inactive };
}
function ecoInactiveBtnHTML(count, cls) {
  if (!count) return '';
  return `<button type="button" class="${cls || 'eco-inactive-btn'}" data-eco-inactive aria-pressed="${ecoCourierShowInactive}">${ecoCourierShowInactive ? 'إخفاء' : 'عرض'} المناديب غير النشطين (${count})</button>`;
}
function ecoInactiveTagHTML(name) {
  return ecoCourierActive(name) ? '' : '<span class="eco-inactive-tag">غير نشط</span>';
}

function ecoCouriersOnChange(fn) { ecoCourierListeners.push(fn); }
function ecoCouriersEmit() { ecoCourierListeners.forEach(fn => { try { fn(); } catch (e) { console.error(e); } }); }

function ecoCouriersLoad(force = false) {
  if (!force && ecoCourierState === 'ok') return Promise.resolve(true);
  if (ecoCourierBusy) return ecoCourierBusy;
  if (!isConfigured()) return Promise.resolve(false);
  ecoCourierBusy = ecoCourierApi.apiGet('get_courier_profiles', { status: 'all' })
    .then(d => {
      if (!d || !Array.isArray(d.profiles)) throw new Error('رد غير متوقّع');
      const map = {};
      d.profiles.forEach(p => { map[ecoCourierKey(p.name)] = {
        nameAr: p.nameAr || null, active: p.active !== false, hasPhoto: !!p.hasPhoto,
        phonePrimary: p.phonePrimary || null, phoneSecondary: p.phoneSecondary || null }; });
      ecoCourierMap = map;
      ecoCourierState = 'ok';
      try {
        sessionStorage.setItem(ECO_COURIER_DIR_KEY, JSON.stringify(map, (k, v) => (k === 'phonePrimary' || k === 'phoneSecondary') ? undefined : v));
      } catch { /* الكاش تحسين مش شرط */ }
      ecoCouriersEmit();
      return true;
    })
    .catch(e => {
      ecoCourierState = 'error';
      showToast(`⚠️ تعذّر تحميل بيانات المناديب (الاسم بالعربي والحالة): ${e.message}`, 'warning', 6000);
      return false;
    })
    .finally(() => { ecoCourierBusy = null; });
  return ecoCourierBusy;
}

// capture + stopPropagation: إعادة الرسم بتشيل الزرار من الـ DOM، ومستمعي «الضغط برّه» كانوا هيقفلوا القايمة.
document.addEventListener('click', (e) => {
  const b = e.target.closest && e.target.closest('[data-eco-inactive]');
  if (!b) return;
  e.preventDefault(); e.stopPropagation();
  ecoCourierShowInactive = !ecoCourierShowInactive;
  ecoCouriersEmit();
}, true);

// ─── §COURIER-AVATARS — صور المناديب (get_courier_photo) — مصدر واحد للأداتين (v2.38.0) ───
// الصورة تحسين عرض: الفشل أو غيابها = الصورة الافتراضية. ٣ نداءات في نفس الوقت، وبتتخزّن في الجلسة.
const courierPhotos = {};          // name → dataUrl | null (مفيش صورة / فشل)
const photoQueue = new Set();
const DEFAULT_AVATAR_SVG = '<svg class="av-def" viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" fill="#9ca3af"/><circle cx="20" cy="15.5" r="7.2" fill="#111827"/><path d="M5.5 40c0-8.6 6.5-14 14.5-14s14.5 5.4 14.5 14z" fill="#111827"/></svg>';
const ecoCEsc = (s) => String(s ?? '').replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));

function cAvatar(name, size) {
  const url = courierPhotos[name];
  return `<span class="av" data-av="${ecoCEsc(name)}" style="--s:${size || 36}px">${url ? `<img src="${url}" alt="">` : DEFAULT_AVATAR_SVG}</span>`;
}
function paintAvatar(name) {
  const url = courierPhotos[name];
  if (!url) return;
  document.querySelectorAll('.av[data-av]').forEach(el => { if (el.dataset.av === name) el.innerHTML = `<img src="${url}" alt="">`; });
}
async function ensureCourierPhotos(names) {
  const fresh = [...new Set(names)].filter(n => n && !(n in courierPhotos) && !photoQueue.has(n));
  if (!fresh.length || !isConfigured()) return;
  fresh.forEach(n => photoQueue.add(n));
  if (!(await ecoCouriersLoad())) { fresh.forEach(n => photoQueue.delete(n)); return; }   // فشل التحميل: نحاول تاني أول ما يتعاد الرسم
  const todo = fresh.filter(n => ecoCourierInfo(n)?.hasPhoto);
  fresh.filter(n => !todo.includes(n)).forEach(n => { courierPhotos[n] = null; photoQueue.delete(n); });
  let i = 0;
  const work = async () => {
    while (i < todo.length) {
      const n = todo[i++];
      try {
        const d = await ecoCourierApi.apiGet('get_courier_photo', { name: n });
        courierPhotos[n] = (d && d.dataUrl) || null;
        paintAvatar(n);
      } catch { courierPhotos[n] = null; }
      finally { photoQueue.delete(n); }
    }
  };
  await Promise.all([work(), work(), work()]);
}

// ─── §COURIER-PICKER — البلاطة والبطاقة المؤكَّدة والبحث بالاسم (v2.38.0 · التنسيق في hub.css) ───
const ECO_COURIER_SYS = new Set(['bosta', 'showroom']);
const ecoCourierNorm = (s) => String(s ?? '').toLowerCase().replace(/[أإآ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه').replace(/\s+/g, ' ').trim();

// `attrs` = سمات الزرار الخاصة بالأداة (مهرَّبة من المستدعي) · `sub`/`tag` = HTML جاهز
function ecoCourierTileHTML(name, { on = false, cls = '', attrs = '', sub = '', tag = '' } = {}) {
  const sys = ECO_COURIER_SYS.has(ecoCourierKey(name));
  return `<button type="button" class="eco-ctile${on ? ' on' : ''}${sys ? ' sys' : ''}${cls ? ' ' + cls : ''}" data-cq="${ecoCEsc(ecoCourierNorm(ecoCourierHay(name)))}" aria-pressed="${on}" ${attrs}>`
    + `${cAvatar(name, 72)}<span class="nm">${ecoCEsc(ecoCourierLabel(name))}</span>${ecoInactiveTagHTML(name)}`
    + `${sub ? `<span class="sub">${sub}</span>` : ''}${tag ? `<span class="tg">${tag}</span>` : ''}</button>`;
}
// «بدون مندوب» — مش مندوب، فمالهوش صورة
function ecoCourierNoneTileHTML(label, { attrs = '', sub = '', tag = '', disabled = false } = {}) {
  const inner = '<span class="none-ico" aria-hidden="true"><svg viewBox="0 0 24 24" width="34" height="34" fill="none" stroke="currentColor" stroke-width="2.4"><circle cx="12" cy="12" r="9"/><path d="M5.6 5.6l12.8 12.8"/></svg></span>'
    + `<span class="nm">${ecoCEsc(label)}</span>${sub ? `<span class="sub">${sub}</span>` : ''}${tag ? `<span class="tg">${tag}</span>` : ''}`;
  return disabled ? `<div class="eco-ctile none off" aria-disabled="true">${inner}</div>`
    : `<button type="button" class="eco-ctile none" ${attrs}>${inner}</button>`;
}
// محتوى بطاقة المندوب المؤكَّد — الحاوية `.eco-cconf` وأزرارها من الأداة
function ecoCourierConfInner(name, extra = '') {
  return `${cAvatar(name, 104)}<span class="who"><span class="lbl">المندوب المؤكَّد</span><span class="nm">${ecoCEsc(ecoCourierLabel(name))}${extra}${ecoInactiveTagHTML(name)}</span></span><span class="sp"></span>`;
}

// البحث: بيخفي البلاطات جوّه أقرب `[data-eco-cscope]` من غير إعادة رسم (التركيز بيفضل).
const ecoCourierQuery = {};
function ecoCourierSearchHTML(key) {
  return `<label class="eco-csearch">بحث بالاسم<input type="text" data-eco-csearch="${key}" value="${ecoCEsc(ecoCourierQuery[key] || '')}" autocomplete="off" spellcheck="false"></label>`;
}
function ecoCourierFilter(scope) {
  if (!scope) return;
  const input = scope.querySelector('[data-eco-csearch]');
  const q = input ? ecoCourierNorm(input.value) : '';
  let shown = 0;
  scope.querySelectorAll('.eco-ctile[data-cq]').forEach(el => { el.hidden = !!q && !el.dataset.cq.includes(q); if (!el.hidden) shown++; });
  const none = scope.querySelector('.eco-cnone');
  if (none) none.hidden = !q || shown > 0;
}
function ecoCourierSearchReset(key) {
  ecoCourierQuery[key] = '';
  document.querySelectorAll(`[data-eco-csearch="${key}"]`).forEach(i => { i.value = ''; });
}
document.addEventListener('input', (e) => {
  const i = e.target.closest && e.target.closest('[data-eco-csearch]');
  if (!i) return;
  ecoCourierQuery[i.dataset.ecoCsearch] = i.value;
  ecoCourierFilter(i.closest('[data-eco-cscope]'));
});
