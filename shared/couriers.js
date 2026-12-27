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
