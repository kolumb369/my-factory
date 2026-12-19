import os, json, datetime

BASE = os.path.expanduser("~/my-factory")
PUB = os.path.join(BASE, "public")
TOOLS = os.path.join(PUB, "tools")
DATA = os.path.join(PUB, "data.json")
os.makedirs(TOOLS, exist_ok=True)

COMMON_CSS = r"""
:root{--bg:#0b1120;--card:#111827;--card2:#1e293b;--border:#334155;--text:#e2e8f0;--muted:#94a3b8;--accent:#38bdf8;--ok:#22c55e;--warn:#f59e0b;--bad:#ef4444}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;background:var(--bg);color:var(--text);line-height:1.55}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:960px;margin:0 auto;padding:20px 16px 60px}
header.top{display:flex;justify-content:space-between;align-items:center;padding:14px 0;border-bottom:1px solid var(--border);margin-bottom:24px}
.brand{font-weight:800;font-size:1.15rem;letter-spacing:.3px}
.nav a{margin-left:14px;font-size:.95rem}
h1{font-size:1.8rem;margin:8px 0 10px}
h2{font-size:1.3rem;margin:18px 0 10px}
h3{margin:0 0 8px;font-size:1.1rem}
p.lead{color:var(--muted);margin:0 0 20px}
.card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:20px;margin-bottom:18px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
.tool-card{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:18px;display:flex;flex-direction:column;justify-content:space-between;transition:border-color .2s}
.tool-card:hover{border-color:var(--accent)}
.tool-card p{margin:0 0 14px;color:var(--muted);font-size:.95rem}
.btn{display:inline-block;background:#2563eb;color:#fff;border:none;padding:10px 16px;border-radius:10px;font-weight:600;cursor:pointer;font-size:.95rem;text-align:center}
.btn:hover{background:#1d4ed8;text-decoration:none}
.btn.secondary{background:#334155}.btn.secondary:hover{background:#475569}
label{display:block;font-size:.9rem;color:var(--muted);margin:10px 0 4px}
input,textarea,select{width:100%;background:var(--card2);color:#fff;border:1px solid var(--border);border-radius:10px;padding:10px 12px;font-size:.95rem;font-family:inherit}
textarea{min-height:130px;resize:vertical;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.88rem}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.row3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.result{background:#0f172a;border:1px solid var(--border);border-radius:10px;padding:12px;margin-top:14px;white-space:pre-wrap;font-family:ui-monospace,monospace;font-size:.88rem;max-height:320px;overflow:auto}
.stat{font-size:1.7rem;font-weight:800;color:var(--ok)}
.ad-slot{margin-top:28px;padding:14px;border:1px dashed var(--border);border-radius:12px;text-align:center;color:#64748b;font-size:.85rem}
footer{margin-top:36px;padding-top:18px;border-top:1px solid var(--border);font-size:.85rem;color:var(--muted);display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
table{width:100%;border-collapse:collapse;margin-top:12px;font-size:.9rem}
th,td{border:1px solid var(--border);padding:8px 10px;text-align:left;vertical-align:top}
th{background:#1e293b;color:#cbd5e1}
.badge{display:inline-block;padding:2px 8px;border-radius:999px;font-size:.78rem;font-weight:700}
.b-ok{background:#14532d;color:#86efac}
.b-bad{background:#7f1d1d;color:#fca5a5}
.b-warn{background:#78350f;color:#fcd34d}
.note{font-size:.85rem;color:var(--muted);margin-top:10px}
@media(max-width:600px){.row,.row3{grid-template-columns:1fr}}
"""

def page_shell(title, desc, body, is_tool=False):
    nav_prefix = "../../" if is_tool else ""
    return f"""<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — MyFactory Tools</title>
<meta name="description" content="{desc}">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebApplication","name":"{title}","applicationCategory":"BusinessApplication","operatingSystem":"Any","offers":{{"@type":"Offer","price":"0","priceCurrency":"UAH"}}}}</script>
<style>{COMMON_CSS}</style>
</head>
<body>
<div class="wrap">
  <header class="top">
    <a class="brand" href="{nav_prefix}index.html">♟ MyFactory Tools</a>
    <nav class="nav">
      <a href="{nav_prefix}index.html">Головна</a>
      <a href="{nav_prefix}dashboard.html">Панель</a>
    </nav>
  </header>
  {body}
  <div class="ad-slot">Рекламне місце (AdSense / партнерські посилання)</div>
  <footer>
    <span>© {datetime.date.today().year} MyFactory Tools</span>
    <span><a href="{nav_prefix}privacy.html">Конфіденційність</a> · <a href="{nav_prefix}about.html">Про сайт</a></span>
  </footer>
</div>
</body>
</html>"""

# 1. VAT Reconciliation
VAT_HTML = r"""<h1>Звірка ПН/РК та квитанцій</h1>
<p class="lead">Встав два списки: реєстр податкових накладних (А) та квитанції/статуси (Б). Інструмент знайде ПН без квитанцій, заблоковані та дублікати. Дані не покидають браузер.</p>
<div class="card">
  <div class="row">
    <div>
      <label>Список А — ПН/РК (формат: номер; сума)</label>
      <textarea id="listA" placeholder="ПН001; 12000&#10;ПН002; 8500&#10;ПН003; 4300"></textarea>
      <input type="file" id="fileA" accept=".csv,.txt" style="margin-top:8px">
    </div>
    <div>
      <label>Список Б — квитанції / статуси (формат: номер; статус)</label>
      <textarea id="listB" placeholder="ПН001; Квитанція 1&#10;ПН002; Заблоковано"></textarea>
      <input type="file" id="fileB" accept=".csv,.txt" style="margin-top:8px">
    </div>
  </div>
  <div style="margin-top:12px;display:flex;gap:10px;flex-wrap:wrap">
    <button class="btn" onclick="checkReconciliation()">Перевірити</button>
    <button class="btn secondary" onclick="downloadVatCsv()">Завантажити CSV</button>
  </div>
  <div id="summary" class="result" style="display:none"></div>
  <div id="tableWrap" style="overflow:auto"></div>
  <p class="note">Формат рядка: <code>номер; сума</code> для А і <code>номер; статус</code> для Б. Підтримуються також кома або табуляція як роздільник.</p>
</div>
<script>
let vatRows = [];
function parseLines(txt){
  return txt.split(/\r?\n/).map(l=>l.trim()).filter(l=>l).map(l=>{
    const parts = l.split(/[;\t,]+/).map(x=>x.trim());
    const num = (parts[0]||'').toUpperCase().replace(/\s+/g,'');
    const rest = parts.slice(1).join(' ');
    return {num, rest};
  }).filter(x=>x.num);
}
function checkReconciliation(){
  const A = parseLines(document.getElementById('listA').value);
  const B = parseLines(document.getElementById('listB').value);
  const mapA = {};
  A.forEach(x=>{ if(!mapA[x.num]) mapA[x.num]=[]; mapA[x.num].push(x); });
  const mapB = {};
  B.forEach(x=>{ mapB[x.num] = x.rest || 'Є квитанція'; });

  vatRows = [];
  Object.keys(mapA).forEach(num=>{
    const items = mapA[num];
    const statusB = mapB[num] || '';
    const low = statusB.toLowerCase();
    let status = 'OK', badge = 'b-ok', rec = 'Усе гаразд';
    if(items.length > 1){ status='Дублікат у А'; badge='b-warn'; rec='Перевірте повторне реєстрування ПН'; }
    else if(!mapB[num]){ status='Немає квитанції'; badge='b-bad'; rec='Подати пояснення / перевірити Електронний кабінет'; }
    else if(low.includes('блок') || low.includes('відмов') || low.includes('помилк')){ status='Заблоковано / відмова'; badge='b-bad'; rec='Готувати пакет документів на розблокування'; }
    vatRows.push({num, amount: items[0].rest || '—', qty: items.length, status, badge, rec});
  });

  const total = vatRows.length;
  const noReceipt = vatRows.filter(r=>r.status==='Немає квитанції').length;
  const blocked = vatRows.filter(r=>r.status.includes('Блок')).length;
  const dup = vatRows.filter(r=>r.status.includes('Дублікат')).length;

  const sum = document.getElementById('summary');
  sum.style.display='block';
  sum.innerHTML = `Всього ПН у списку А: ${total}\nБез квитанції: ${noReceipt}\nЗаблоковано/відмова: ${blocked}\nДублікатів: ${dup}`;

  const html = `<table><thead><tr><th>ПН/РК</th><th>Сума / дані</th><th>К-сть</th><th>Статус</th><th>Рекомендація</th></tr></thead><tbody>${
    vatRows.map(r=>`<tr><td>${r.num}</td><td>${r.amount}</td><td>${r.qty}</td><td><span class="badge ${r.badge}">${r.status}</span></td><td>${r.rec}</td></tr>`).join('')
  }</tbody></table>`;
  document.getElementById('tableWrap').innerHTML = html;
}
function downloadVatCsv(){
  if(!vatRows.length){ alert('Спочатку натисніть Перевірити'); return; }
  const lines = ['Номер;Сума;К-сть;Статус;Рекомендація', ...vatRows.map(r=>`${r.num};${r.amount};${r.qty};${r.status};${r.rec}`)];
  const blob = new Blob([lines.join('\n')], {type:'text/csv;charset=utf-8'});
  const a = document.createElement('a'); a.href=URL.createObjectURL(blob); a.download='vat_reconciliation.csv'; a.click();
}
function loadFile(inputId, targetId){
  const f=document.getElementById(inputId).files[0]; if(!f) return;
  const r=new FileReader(); r.onload=()=>{ document.getElementById(targetId).value=r.result; }; r.readAsText(f,'utf-8');
}
document.getElementById('fileA').addEventListener('change', ()=>loadFile('fileA','listA'));
document.getElementById('fileB').addEventListener('change', ()=>loadFile('fileB','listB'));
</script>"""

# 2. Vacation / ESV
VAC_HTML = r"""<h1>Калькулятор перехідних відпускних, ЄСВ та МЗП</h1>
<p class="lead">Розподіл відпускних між двома місяцями, розрахунок ЄСВ і доплати до мінімальної зарплати.</p>
<div class="card">
  <div class="row">
    <div>
      <h3>Місяць 1</h3>
      <label>Назва</label><input id="m1name" value="Грудень 2026">
      <label>Зарплата / інші доходи (грн)</label><input id="m1sal" type="number" value="0">
      <label>Відпускні за цей місяць (грн)</label><input id="m1vac" type="number" value="0">
      <label>МЗП (грн)</label><input id="m1mzp" type="number" value="8000">
    </div>
    <div>
      <h3>Місяць 2</h3>
      <label>Назва</label><input id="m2name" value="Січень 2027">
      <label>Зарплата / інші доходи (грн)</label><input id="m2sal" type="number" value="0">
      <label>Відпускні за цей місяць (грн)</label><input id="m2vac" type="number" value="0">
      <label>МЗП (грн)</label><input id="m2mzp" type="number" value="8647">
    </div>
  </div>
  <label>Ставка ЄСВ (%)</label><input id="esvRate" type="number" value="22" step="0.1">
  <div style="margin-top:12px"><button class="btn" onclick="calcVac()">Розрахувати</button></div>
  <div id="vacOut" class="result">Тут з’явиться розрахунок…</div>
</div>
<script>
function calcMonth(name, sal, vac, mzp, rate){
  const base = sal + vac;
  const minBase = mzp;
  const topUp = Math.max(0, minBase - base);
  const esvBase = Math.max(base, minBase);
  const esv = esvBase * (rate/100);
  return {name, sal, vac, base, mzp, topUp, esvBase, esv};
}
function calcVac(){
  const rate = +document.getElementById('esvRate').value || 22;
  const rows = [
    calcMonth(document.getElementById('m1name').value, +document.getElementById('m1sal').value||0, +document.getElementById('m1vac').value||0, +document.getElementById('m1mzp').value||0, rate),
    calcMonth(document.getElementById('m2name').value, +document.getElementById('m2sal').value||0, +document.getElementById('m2vac').value||0, +document.getElementById('m2mzp').value||0, rate)
  ];
  let txt = 'Місяць | База (зп+відп.) | МЗП | Доплата до МЗП | База ЄСВ | ЄСВ\n';
  txt += '------------------------------------------------------------\n';
  rows.forEach(r=>{
    txt += `${r.name} | ${r.base.toFixed(2)} | ${r.mzp.toFixed(2)} | ${r.topUp.toFixed(2)} | ${r.esvBase.toFixed(2)} | ${r.esv.toFixed(2)}\n`;
  });
  const totalEsv = rows.reduce((a,r)=>a+r.esv,0);
  txt += '\nВсього ЄСВ до сплати: ' + totalEsv.toFixed(2) + ' грн';
  document.getElementById('vacOut').textContent = txt;
}
</script>"""

# 3. Sick leave
SICK_HTML = r"""<h1>Калькулятор лікарняних і дедлайнів ПФУ</h1>
<p class="lead">Розрахунок оплати лікарняного за стажем, поділ на оплату роботодавцем (перші 5 днів) та ПФУ, орієнтовний дедлайн подання заяви-розрахунку.</p>
<div class="card">
  <div class="row3">
    <div><label>Дата початку</label><input id="start" type="date"></div>
    <div><label>Дата кінця</label><input id="end" type="date"></div>
    <div><label>Середньоденна (грн)</label><input id="avg" type="number" value="0"></div>
  </div>
  <label>Страховий стаж</label>
  <select id="exp">
    <option value="0.5">До 3 років — 50%</option>
    <option value="0.6">3–5 років — 60%</option>
    <option value="0.7">5–8 років — 70%</option>
    <option value="1">Понад 8 років — 100%</option>
  </select>
  <label style="display:flex;align-items:center;gap:8px;margin-top:12px">
    <input type="checkbox" id="worked" style="width:auto"> Працював(ла) під час хвороби
  </label>
  <div style="margin-top:12px"><button class="btn" onclick="calcSick()">Розрахувати</button></div>
  <div id="sickOut" class="result">Тут з’явиться розрахунок…</div>
</div>
<script>
function calcSick(){
  const s = document.getElementById('start').value;
  const e = document.getElementById('end').value;
  const avg = +document.getElementById('avg').value || 0;
  const pct = +document.getElementById('exp').value || 1;
  const worked = document.getElementById('worked').checked;
  if(!s || !e || avg<=0){ document.getElementById('sickOut').textContent='Заповніть дати та середньоденну'; return; }
  const d1 = new Date(s), d2 = new Date(e);
  if(d2 < d1){ document.getElementById('sickOut').textContent='Дата кінця раніше за дату початку'; return; }
  const days = Math.round((d2-d1)/86400000) + 1;
  const daily = avg * pct;
  const employerDays = Math.min(5, days);
  const pfuDays = Math.max(0, days - employerDays);
  const employerPay = employerDays * daily;
  const pfuPay = pfuDays * daily;
  const total = employerPay + pfuPay;

  const monthEnd = new Date(d2.getFullYear(), d2.getMonth()+1, 0);
  const deadline = new Date(monthEnd.getTime() + 10*86400000);

  let txt = `Кількість календарних днів: ${days}\n`;
  txt += `Оплата за стажем: ${(pct*100).toFixed(0)}%, денна ставка: ${daily.toFixed(2)} грн\n`;
  txt += `Роботодавець (${employerDays} дн.): ${employerPay.toFixed(2)} грн\n`;
  txt += `ПФУ (${pfuDays} дн.): ${pfuPay.toFixed(2)} грн\n`;
  txt += `Разом: ${total.toFixed(2)} грн\n`;
  txt += `Орієнтовний дедлайн подання заяви-розрахунку: до ${deadline.toLocaleDateString('uk-UA')} (10 кал. днів після місяця закриття)\n`;
  if(worked) txt += '\nУвага: якщо працівник працював під час хвороби, ці дні не оплачуються (потрібно виключити згідно з табелем).';
  document.getElementById('sickOut').textContent = txt;
}
</script>"""

new_tools = [
    ("vat-reconciliation", "Звірка ПН/РК та квитанцій", "Пошук податкових накладних без квитанцій, заблокованих та дублікатів у реєстрі. Обробка файлів локально у браузері.", VAT_HTML),
    ("vacation-esv-calc", "Калькулятор перехідних відпускних та ЄСВ", "Розподіл відпускних між місяцями, перевірка бази ЄСВ та доплати до МЗП.", VAC_HTML),
    ("sick-leave-calc", "Калькулятор лікарняних і дедлайнів ПФУ", "Розрахунок виплати за стажем, перші 5 днів роботодавцем, решта ПФУ, орієнтовний дедлайн заяви-розрахунку.", SICK_HTML),
]

for slug, title, desc, body in new_tools:
    d = os.path.join(TOOLS, slug)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page_shell(title, desc, body, is_tool=True))
    json.dump({"slug": slug, "title": title, "desc": desc, "date": datetime.date.today().isoformat(), "status": "ok"},
              open(os.path.join(d, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

all_meta = []
for slug in sorted(os.listdir(TOOLS)):
    mp = os.path.join(TOOLS, slug, "meta.json")
    if os.path.exists(mp):
        all_meta.append(json.load(open(mp, encoding="utf-8")))

cards = "".join(
    f'''<div class="tool-card"><div><h3>{t["title"]}</h3><p>{t["desc"]}</p></div><a class="btn" href="tools/{t["slug"]}/index.html">Відкрити →</a></div>'''
    for t in all_meta
)
home_body = f"""<h1>Корисні онлайн-інструменти</h1>
<p class="lead">Безкоштовні браузерні інструменти для бухгалтерів, підприємців і не тільки. Файли не завантажуються на сервер.</p>
<div class="grid">{cards}</div>"""
open(os.path.join(PUB, "index.html"), "w", encoding="utf-8").write(page_shell("Головна", "Безкоштовні онлайн-інструменти для роботи з файлами та бухгалтерських розрахунків.", home_body))

data = {
    "updated": datetime.datetime.now().isoformat(timespec="seconds"),
    "total_tools": len(all_meta),
    "tools": all_meta,
    "earnings": {"adsense_usd": 0.0, "affiliate_usd": 0.0, "total_usd": 0.0, "note": "Оновлюй вручну або через API пізніше"}
}
json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

BASE_URL = "https://kolumb369.github.io/my-factory"
urls = [f"<url><loc>{BASE_URL}/</loc></url>"] + [f"<url><loc>{BASE_URL}/tools/{t['slug']}/</loc></url>" for t in all_meta]
open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8").write(
    '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(urls) + "</urlset>"
)
print("OK: додано 3 бухгалтерські інструменти. Всього:", len(all_meta))
