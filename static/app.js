(function(){
  const ALIASES = {
    10:['تك','التكوين','سفر التكوين','تكوين'],20:['خر','الخروج','سفر الخروج'],30:['لا','اللاويين','سفر اللاويين','لاويين'],40:['عد','العدد','سفر العدد'],50:['تث','التثنية','سفر التثنية','تثنية'],60:['يش','يهو','يشوع','يهوشوع','سفر يشوع','سفر يهوشوع'],70:['قض','القضاة','سفر القضاة'],80:['را','راعوث','سفر راعوث'],90:['1صم','١صم','1 صم','١ صم','صموئيل الاول','صموئيل الأول','صموئيل الأولى','سفر صموئيل الاول'],100:['2صم','٢صم','2 صم','٢ صم','صموئيل الثاني','صموئيل الثانى','صموئيل الثانية','سفر صموئيل الثاني'],110:['1مل','١مل','1 مل','١ مل','الملوك الاول','الملوك الأول','سفر الملوك الاول'],120:['2مل','٢مل','2 مل','٢ مل','الملوك الثاني','الملوك الثانى','سفر الملوك الثاني'],130:['1اخ','١اخ','1 أخ','١ أخ','1أخ','١أخ','اخبار الايام الاول','أخبار الأيام الأول','اخبار الاول','أخبار الأول'],140:['2اخ','٢اخ','2 أخ','٢ أخ','2أخ','٢أخ','اخبار الايام الثاني','أخبار الأيام الثاني','اخبار الثاني','أخبار الثاني'],150:['عز','عزرا'],160:['نح','نحميا'],190:['اس','إس','استير','أستير'],220:['اي','أي','ايوب','أيوب'],230:['مز','مزمور','مزامير','المزامير'],240:['ام','أم','امثال','أمثال'],250:['جا','الجامعة'],260:['نش','نشيد الانشاد','نشيد الأنشاد','نشيد'],290:['اش','إش','اشعياء','إشعياء'],300:['ار','إر','ارميا','إرميا'],310:['مرا','مراثي','مراثي ارميا','مراثي إرميا'],330:['حز','حزقيال'],340:['دا','دانيال','دانيآل'],350:['هو','هوشع'],360:['يوء','يؤ','يوئيل'],370:['عا','عاموس'],380:['عو','عوبديا'],390:['يون','يونان'],400:['مي','ميخا'],410:['نا','ناحوم'],420:['حب','حبقوق'],430:['صف','صفنيا'],440:['حج','حجي'],450:['زك','زكريا'],460:['ملا','ملاخي'],470:['مت','متى'],480:['مر','مرقس'],490:['لو','لوقا'],500:['يو','يوحنا'],510:['اع','أع','اعمال','أعمال','اعمال الرسل','أعمال الرسل'],520:['رو','رومية','روميه'],530:['1كور','١كور','1 كور','١ كور','كورنثوس الاولى','كورنثوس الأولى'],540:['2كور','٢كور','2 كور','٢ كور','كورنثوس الثانية'],550:['غل','غلاطية','غلاطيه'],560:['اف','أف','افسس','أفسس'],570:['في','فيلبي'],580:['كو','كولوسي'],590:['1تس','١تس','1 تس','١ تس','تسالونيكي الاولى','تسالونيكي الأولى'],600:['2تس','٢تس','2 تس','٢ تس','تسالونيكي الثانية'],610:['1تم','١تم','1 تم','١ تم','تيموثاوس الاولى','تيموثاوس الأولى'],620:['2تم','٢تم','2 تم','٢ تم','تيموثاوس الثانية'],630:['تي','تيطس'],640:['فل','فليمون'],650:['عب','العبرانيين'],660:['يع','يعقوب'],670:['1بط','١بط','1 بط','١ بط','بطرس الاولى','بطرس الأولى'],680:['2بط','٢بط','2 بط','٢ بط','بطرس الثانية'],690:['1يو','١يو','1 يو','١ يو','يوحنا الاولى','يوحنا الأولى'],700:['2يو','٢يو','2 يو','٢ يو','يوحنا الثانية'],710:['3يو','٣يو','3 يو','٣ يو','يوحنا الثالثة'],720:['يه','يهوذا'],730:['رؤ','رؤيا','الرؤيا','رؤيا يوحنا']
  };

  function normalizeArabic(text){
    return String(text || '')
      .replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d))
      .replace(/[\u064B-\u0652\u0670\u0640]/g, '')
      .replace(/[أإآٱ]/g, 'ا')
      .replace(/ى|ئ/g, 'ي')
      .replace(/ؤ/g, 'و')
      .replace(/ة/g, 'ه')
      .replace(/[\u200f\u200e]/g, ' ')
      .replace(/[()\[\]{}،,:؛.!؟/\-_]/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();
  }

  function compact(text){ return normalizeArabic(text).replace(/\s+/g, ''); }
  function getAliasMap(){
    if(getAliasMap.cache) return getAliasMap.cache;
    const map = new Map();
    Object.entries(ALIASES).forEach(([book, names]) => names.forEach(name => map.set(compact(name), book)));
    getAliasMap.cache = map;
    return map;
  }
  function parseReference(value){
    const normalized = normalizeArabic(value);
    if(!normalized) return null;
    const match = normalized.match(/^(.+?)\s+(\d+)(?:\s+(\d+))?$/);
    if(!match) return null;
    const book = getAliasMap().get(compact(match[1]));
    if(!book) return null;
    return {book, chapter: match[2], verse: match[3] || ''};
  }
  function maybeGoToReference(value){
    const ref = parseReference(value);
    if(!ref) return false;
    const path = ref.verse ? `/verse/${ref.book}/${ref.chapter}/${ref.verse}` : `/read/${ref.book}/${ref.chapter}`;
    window.location.href = path;
    return true;
  }

  function saveLastReading(){
    const path = window.location.pathname;
    const match = path.match(/^\/(read|verse)\/(\d+)\/(\d+)(?:\/(\d+))?/);
    if(!match) return;
    try { localStorage.setItem('lastReading', JSON.stringify({url: path + window.location.hash})); } catch (_e) {}
  }
  function bindContinueReading(){
    const link = document.getElementById('continueReadingLink');
    if(!link) return;
    try {
      const saved = JSON.parse(localStorage.getItem('lastReading') || 'null');
      if(saved && saved.url){ link.href = saved.url; link.hidden = false; }
    } catch (_e) {}
  }
  function bindReferenceSearch(){
    document.querySelectorAll('form[data-reference-search="true"]').forEach(form => {
      const input = form.querySelector('input[name="q"]');
      if(!input) return;
      form.addEventListener('submit', function(event){
        const value = input.value.trim();
        if(!value) return;
        if(maybeGoToReference(value)) event.preventDefault();
      });
    });
  }
  function bindSearchScope(){
    const form = document.getElementById('searchForm');
    if(!form) return;
    const field = document.getElementById('bookField');
    const select = document.getElementById('bookSelect');
    const radios = Array.from(form.querySelectorAll('input[name="scope"]'));
    function sync(){
      const checked = radios.find(r => r.checked);
      const active = checked && checked.value === 'book';
      if(field) field.hidden = !active;
      if(select){ select.disabled = !active; if(!active) select.value = ''; select.required = !!active; }
    }
    radios.forEach(r => r.addEventListener('change', sync));
    sync();
  }
  function bindQuickTags(){
    document.querySelectorAll('.quick-tag').forEach(btn => {
      btn.addEventListener('click', function(){
        const form = btn.closest('form') || document.querySelector('form[data-reference-search="true"]');
        if(!form) return;
        const input = form.querySelector('input[name="q"]');
        if(!input) return;
        input.value = btn.dataset.term || '';
        input.focus();
        if(typeof form.requestSubmit === 'function') form.requestSubmit(); else form.submit();
      });
    });
  }

  function toEasternDigits(value){
    return String(value).replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[Number(d)]);
  }
  function escapeHtml(text){
    return String(text || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }
  function withRtlMarks(text){
    return String(text || '').split('\n').map(line => line ? `\u200F${line}` : '').join('\n');
  }
  function buildVerseRangeLabel(numbers){
    if(!numbers.length) return '';
    const sorted = [...numbers].sort((a,b) => a-b);
    const ranges = [];
    let start = sorted[0], prev = sorted[0];
    for(let i=1;i<sorted.length;i++){
      const current = sorted[i];
      if(current === prev + 1){ prev = current; continue; }
      ranges.push(start === prev ? `${toEasternDigits(start)}` : `${toEasternDigits(start)}-${toEasternDigits(prev)}`);
      start = prev = current;
    }
    ranges.push(start === prev ? `${toEasternDigits(start)}` : `${toEasternDigits(start)}-${toEasternDigits(prev)}`);
    return ranges.join('،');
  }
  function buildClipboardPayload(reference, items){
    const normalizedItems = (items || []).map(item => ({
      verse: String(item.verse || '').replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d)),
      verseEastern: toEasternDigits(String(item.verse || '').replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d))),
      text: String(item.text || '').trim(),
    }));
    const plainLines = [reference].concat(normalizedItems.map(item => `﴿${item.verseEastern}﴾ ${item.text}`));
    const plain = withRtlMarks(plainLines.join('\n').trim());
    const htmlLines = normalizedItems.map(item => `<p style="margin:0 0 12px;font-family:'Amiri','Noto Naskh Arabic','Scheherazade New',serif;font-size:26px;line-height:2.05;color:#241d14;"><span style="display:inline-block;margin-left:8px;padding:2px 10px;border-radius:999px;background:#f0e5cf;color:#7a5921;font-family:'Cairo',system-ui,sans-serif;font-size:16px;font-weight:800;">${escapeHtml(item.verseEastern)}</span>${escapeHtml(item.text)}</p>`).join('');
    const rich = `<div dir="rtl" style="direction:rtl;text-align:right;background:#fffdf8;color:#241d14;padding:12px 0;font-family:'Cairo',system-ui,sans-serif;"><p style="margin:0 0 14px;font-family:'Cairo',system-ui,sans-serif;font-size:18px;font-weight:800;color:#7a5921;">${escapeHtml(reference)}</p>${htmlLines}</div>`;
    return { plain, html: rich };
  }
  function buildSingleVersePayload(card){
    return buildClipboardPayload(card.dataset.reference || '', [{ verse: card.dataset.verseNumber || '', text: card.dataset.verseText || '' }]);
  }
  async function copyPayload(payload){
    const plain = typeof payload === 'string' ? payload : payload.plain;
    const html = payload && typeof payload === 'object' ? payload.html : null;
    if(navigator.clipboard && window.ClipboardItem && navigator.clipboard.write && html){
      const item = new ClipboardItem({
        'text/plain': new Blob([plain], {type: 'text/plain'}),
        'text/html': new Blob([html], {type: 'text/html'})
      });
      await navigator.clipboard.write([item]);
      return true;
    }
    if(navigator.clipboard && navigator.clipboard.writeText){
      await navigator.clipboard.writeText(plain);
      return true;
    }
    const area = document.createElement('textarea');
    area.value = plain;
    document.body.appendChild(area);
    area.select();
    const ok = document.execCommand('copy');
    area.remove();
    if(!ok) throw new Error('copy failed');
    return true;
  }
  async function shareText(text){
    if(navigator.share){
      await navigator.share({text});
      return true;
    }
    await copyPayload(text);
    return false;
  }

  function bindVerseSelection(){
    const collection = document.querySelector('.verse-collection');
    if(!collection) return;
    const rows = Array.from(collection.querySelectorAll('[data-verse-row]'));
    const summary = document.getElementById('selectionSummary');
    const selectAllBtn = document.getElementById('selectAllVerses');
    const clearBtn = document.getElementById('clearSelectedVerses');
    const copyBtn = document.getElementById('copySelectedVerses');
    const shareBtn = document.getElementById('shareSelectedVerses');
    const chapterRef = collection.dataset.chapterReference || '';

    function selectedRows(){ return rows.filter(row => row.classList.contains('is-selected')); }
    function setSelected(row, selected){
      row.classList.toggle('is-selected', selected);
      const btn = row.querySelector('[data-verse-select]');
      if(btn) btn.setAttribute('aria-pressed', selected ? 'true' : 'false');
    }
    function selectedPayload(){
      const picked = selectedRows().map(row => ({
        verse: Number(String(row.dataset.verse || '').replace(/[٠-٩]/g, d => '٠١٢٣٤٥٦٧٨٩'.indexOf(d))),
        text: row.dataset.text || '',
      })).sort((a,b) => a.verse - b.verse);
      if(!picked.length) return null;
      const reference = `${chapterRef}:${buildVerseRangeLabel(picked.map(item => item.verse))}`;
      const clipboard = buildClipboardPayload(reference, picked);
      return {count: picked.length, plain: clipboard.plain, html: clipboard.html, reference};
    }
    function refresh(){
      const payload = selectedPayload();
      const active = !!payload;
      clearBtn.disabled = !active;
      copyBtn.disabled = !active;
      shareBtn.disabled = !active;
      if(!active){
        summary.textContent = 'لم يتم تحديد أي آية بعد.';
      } else if(payload.count === 1){
        summary.textContent = 'تم تحديد آية واحدة. يمكنك نسخها أو مشاركتها مع المرجع.';
      } else {
        summary.textContent = `تم تحديد ${toEasternDigits(payload.count)} آيات. ستُنسخ أو تُشارك مع المرجع.`;
      }
    }

    rows.forEach(row => {
      const toggle = row.querySelector('[data-verse-select]');
      if(toggle){
        toggle.addEventListener('click', function(){
          setSelected(row, !row.classList.contains('is-selected'));
          refresh();
        });
      }
    });

    selectAllBtn && selectAllBtn.addEventListener('click', function(){ rows.forEach(row => setSelected(row, true)); refresh(); });
    clearBtn && clearBtn.addEventListener('click', function(){ rows.forEach(row => setSelected(row, false)); refresh(); });
    copyBtn && copyBtn.addEventListener('click', async function(){
      const payload = selectedPayload();
      if(!payload) return;
      try { await copyPayload(payload); summary.textContent = 'تم نسخ الآيات المحددة مع المرجع.'; }
      catch(_e){ summary.textContent = 'تعذّر النسخ حاليًا.'; }
    });
    shareBtn && shareBtn.addEventListener('click', async function(){
      const payload = selectedPayload();
      if(!payload) return;
      try {
        const usedNative = await shareText(payload.plain);
        summary.textContent = usedNative ? 'تم فتح نافذة المشاركة.' : 'تم النسخ لأن المشاركة غير متاحة هنا.';
      } catch(_e){ summary.textContent = 'تعذّرت المشاركة حاليًا.'; }
    });
    refresh();
  }

  function bindCopyShareButtons(){
    document.querySelectorAll('[data-copy-single-verse]').forEach(btn => {
      btn.addEventListener('click', async function(){
        const card = btn.closest('.single-verse-card');
        const status = card && card.querySelector('.copy-status');
        if(!card) return;
        try { await copyPayload(buildSingleVersePayload(card)); if(status) status.textContent = 'تم نسخ الآية مع المرجع.'; }
        catch(_e){ if(status) status.textContent = 'تعذّر النسخ.'; }
      });
    });
    document.querySelectorAll('[data-copy-text]:not([data-copy-single-verse])').forEach(btn => {
      btn.addEventListener('click', async function(){
        const text = btn.getAttribute('data-copy-text') || '';
        const status = btn.closest('.panel, .single-verse-card, body').querySelector('.copy-status');
        try { await copyPayload(text); if(status) status.textContent = 'تم النسخ.'; }
        catch(_e){ if(status) status.textContent = 'تعذّر النسخ.'; }
      });
    });
    document.querySelectorAll('button[data-share-text],a[data-share-text]').forEach(btn => {
      btn.addEventListener('click', async function(){
        const text = btn.getAttribute('data-share-text') || '';
        const status = btn.closest('.panel, .single-verse-card, body').querySelector('.copy-status');
        try {
          const usedNative = await shareText(text);
          if(status) status.textContent = usedNative ? 'تم فتح نافذة المشاركة.' : 'تم النسخ لأن المشاركة غير متاحة هنا.';
        } catch(_e){ if(status) status.textContent = 'تعذّرت المشاركة.'; }
      });
    });
  }

  document.addEventListener('DOMContentLoaded', function(){
    saveLastReading();
    bindContinueReading();
    bindReferenceSearch();
    bindSearchScope();
    bindQuickTags();
    bindVerseSelection();
    bindCopyShareButtons();
  });
})();
