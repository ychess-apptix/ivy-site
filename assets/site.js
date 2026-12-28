// Phone menu and contact form. The 3D scene of the top page is in top.js.
(() => {
  const $ = s => document.querySelector(s), root = document.documentElement;

  /* Phone menu */
  const b = $('[data-menu]'), n = $('#nav');
  const set = o => { b.setAttribute('aria-expanded', o); n.classList.toggle('open', o); root.classList.toggle('menu-open', o); b.querySelector('span').textContent = o ? '閉じる' : 'メニュー'; };
  b.addEventListener('click', () => set(b.getAttribute('aria-expanded') !== 'true'));
  n.addEventListener('click', e => { if (e.target.closest('a')) set(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && n.classList.contains('open')) { set(false); b.focus(); } });
  matchMedia('(min-width:1001px)').addEventListener('change', e => { if (e.matches) set(false); });

  /* One green button per screen: the menu button goes quiet beside the contact section */
  const c = $('#contact .btn');
  if (c) new IntersectionObserver(e => document.body.classList.toggle('at-contact', e.at(-1).isIntersecting)).observe(c);

  /* Contact form: check, review, send */
  const form = $('#form');
  if (!form) return;
  const say = { name: 'お名前を入力してください。', tel: '電話番号を入力してください(例:03-1234-5678)。', email: 'メールアドレスを正しい形式で入力してください(例:name@example.com)。', agree: 'プライバシーポリシーへの同意が必要です。' };
  const val = k => form.elements[k].value.trim();
  const ok = { name: () => val('name'), tel: () => /^[+0-90-9()()\-ー-\s]{9,}$/.test(val('tel')), email: () => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val('email')), agree: () => form.elements.agree.checked };
  const bad = new Set();
  const mark = k => { const good = !!ok[k](), el = form.elements[k]; good ? bad.delete(k) : bad.add(k); $('#e-' + k).textContent = good ? '' : say[k]; good ? el.removeAttribute('aria-invalid') : el.setAttribute('aria-invalid', 'true'); return good; };
  form.addEventListener('input', e => { if (bad.has(e.target.name)) mark(e.target.name); });

  const q = new URLSearchParams(location.search), pre = [...form.querySelectorAll('[data-s]')].find(x => x.dataset.s === q.get('s'));
  if (pre) pre.checked = true;
  if (q.get('type') === 'recruit') form.querySelector('[value="求人応募"]').checked = true;

  const list = () => {
    const dl = $('#rv'); dl.replaceChildren();
    const add = (k, v) => { const d = document.createElement('div'), t = document.createElement('dt'), x = document.createElement('dd'); t.textContent = k; x.textContent = v || '(未入力)'; x.style.whiteSpace = 'pre-line'; d.append(t, x); dl.append(d); };
    add('お問い合わせ種類', val('type'));
    for (const k of ['name', 'company', 'role', 'tel', 'email']) add($(`[for=f-${k}] span`).textContent, val(k));
    add('お問い合わせ種別', [...form.querySelectorAll('[name=service]:checked')].map(x => x.value).join('、'));
    add('お問い合わせ内容', val('body'));
  };
  const show = rv => { form.hidden = rv; $('#review').hidden = !rv; const t = rv ? $('#review h2') : form.elements.name; t.focus({ preventScroll: true }); t.scrollIntoView({ block: 'center' }); };
  form.addEventListener('submit', e => { e.preventDefault(); const f = Object.keys(ok).filter(k => !mark(k)); if (f.length) return form.elements[f[0]].focus(); list(); show(true); });
  $('#back').addEventListener('click', () => show(false));
  $('#send').addEventListener('click', async () => {
    const s = $('#send'), err = $('#e-send'); err.textContent = '';
    if (form.dataset.live) {
      s.disabled = true;
      try { const r = await fetch(form.action, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } }); if (!r.ok) throw 0; }
      catch (x) { s.disabled = false; err.textContent = '送信できませんでした。通信状況を確認して、もう一度「送信する」を押してください。'; return; }
    }
    location.href = 'thanks/';
  });
})();
