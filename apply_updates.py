import os, json, datetime

BASE = os.path.expanduser("~/my-factory")
PUB = os.path.join(BASE, "public")
TOOLS = os.path.join(PUB, "tools")
DATA = os.path.join(PUB, "data.json")
SITE_NAME = "MyFactory · Інструменти"
BASE_URL = "https://kolumb369.github.io/my-factory"

os.makedirs(TOOLS, exist_ok=True)

COMMON_CSS = r"""
:root{
  --bg:#0b1120;--card:#111827;--card2:#1e293b;--border:#2b3a52;
  --text:#e6edf7;--muted:#a3b3c9;--accent:#38bdf8;--accent2:#2563eb;
  --ok:#22c55e;--warn:#f59e0b;--bad:#ef4444;--radius:16px;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;background:radial-gradient(1000px 500px at 80% -10%,#16233b 0%,var(--bg) 55%);color:var(--text);line-height:1.55;-webkit-font-smoothing:antialiased}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:960px;margin:0 auto;padding:18px 16px 64px}
header.top{display:flex;justify-content:space-between;align-items:center;padding:14px 0 16px;border-bottom:1px solid var(--border);margin-bottom:26px;gap:12px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:1.12rem;letter-spacing:.2px;color:#fff}
.brand:hover{text-decoration:none}
.brand svg{width:26px;height:26px;flex:0 0 auto}
.nav{display:flex;gap:14px;align-items:center}
.nav a{font-size:.95rem;color:var(--accent);font-weight:500}
h1{font-size:1.85rem;line-height:1.22;margin:6px 0 10px;letter-spacing:-.3px}
h2{font-size:1.25rem;margin:22px 0 10px}
h3{margin:0 0 8px;font-size:1.08rem}
p.lead{color:var(--muted);margin:0 0 20px;font-size:1.02rem}
.card{background:linear-gradient(180deg,#131c2e 0%,#101827 100%);border:1px solid var(--border);border-radius:var(--radius);padding:20px;margin-bottom:18px;box-shadow:0 10px 26px -10px rgba(0,0,0,.55)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(265px,1fr));gap:14px}
.tool-card{background:linear-gradient(180deg,#131c2e 0%,#101827 100%);border:1px solid var(--border);border-radius:14px;padding:18px;display:flex;flex-direction:column;justify-content:space-between;transition:border-color .18s,transform .18s,box-shadow .18s;box-shadow:0 8px 22px -12px rgba(0,0,0,.6)}
.tool-card:hover{border-color:var(--accent);transform:translateY(-2px);box-shadow:0 12px 26px -12px rgba(56,189,248,.28)}
.tool-card p{margin:0 0 14px;color:var(--muted);font-size:.94rem}
.btn{display:inline-block;background:var(--accent2);color:#fff;border:none;padding:10px 16px;border-radius:10px;font-weight:650;cursor:pointer;font-size:.94rem;text-align:center;transition:background .15s,transform .1s}
.btn:hover{background:#1d4ed8;text-decoration:none;color:#fff}
.btn:active{transform:translateY(1px)}
.btn.secondary{background:#263449;color:#dbe7f7}
.btn.secondary:hover{background:#33455f}
.btn-group{display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}
label{display:block;font-size:.88rem;color:var(--muted);margin:10px 0 4px;font-weight:500}
input,textarea,select{width:100%;background:#0f172a;color:#fff;border:1px solid var(--border);border-radius:10px;padding:10px 12px;font-size:.95rem;font-family:inherit;outline:none}
input:focus,textarea:focus,select:focus{border-color:var(--accent);box-shadow:0 0 0 3px rgba(56,189,248,.16)}
input[type=file]{padding:8px;font-size:.88rem;color:var(--muted)}
textarea{min-height:130px;resize:vertical;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.87rem}
.row{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.row3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.result{background:#0b1322;border:1px solid var(--border);border-left:3px solid var(--accent);border-radius:10px;padding:12px 14px;margin-top:14px;white-space:pre-wrap;font-family:ui-monospace,monospace;font-size:.87rem;max-height:340px;overflow:auto}
.stat{font-size:1.8rem;font-weight:800;color:var(--ok);line-height:1.2;margin-top:4px}
.badges{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0 22px}
.badge-pill{display:inline-flex;align-items:center;gap:6px;background:#132238;border:1px solid #27405f;color:#bae6fd;padding:6px 12px;border-radius:999px;font-size:.83rem;font-weight:600}
.section-title{display:flex;align-items:center;gap:10px;margin:26px 0 12px;font-size:1.2rem;font-weight:750}
.search-wrap{margin:0 0 18px}
.search-wrap input{max-width:420px}
.faq{margin-top:10px}
.faq details{background:#0f172a;border:1px solid var(--border);border-radius:12px;padding:12px 14px;margin-bottom:10px}
.faq summary{cursor:pointer;font-weight:650;color:#e6edf7}
.faq p{color:var(--muted);margin:8px 0 0;font-size:.94rem}
.ad-slot{margin:22px 0;text-align:center;min-height:0}
.ad-slot:empty{display:none}
.ad-slot ins,.ad-slot img,.ad-slot iframe{max-width:100%}
footer{margin-top:38px;padding-top:18px;border-top:1px solid var(--border);font-size:.85rem;color:var(--muted);display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px}
table{width:100%;border-collapse:collapse;margin-top:12px;font-size:.89rem}
th,td{border:1px solid var(--border);padding:8px 10px;text-align:left;vertical-align:top}
th{background:#162235;color:#cbd5e1}
.badge{display:inline-block;padding:2px 8px;border-radius:999px;font-size:.78rem;font-weight:700}
.b-ok{background:#14532d;color:#86efac}
.b-bad{background:#7f1d1d;color:#fca5a5}
.b-warn{background:#78350f;color:#fcd34d}
.note{font-size:.85rem;color:var(--muted);margin-top:10px}
code{background:#0f172a;border:1px solid var(--border);padding:1px 6px;border-radius:6px;font-size:.86em}
@media(max-width:620px){
  .row,.row3{grid-template-columns:1fr}
  h1{font-size:1.55rem}
  .btn-group .btn{flex:1 1 100%}
  .wrap{padding:14px 14px 56px}
}
"""

LOGO_SVG = """<svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
<rect x="2" y="3" width="28" height="26" rx="6" fill="#1e293b" stroke="#38bdf8" stroke-width="2"/>
<path d="M9 10h14M9 16h14M9 22h8" stroke="#38bdf8" stroke-width="2.2" stroke-linecap="round"/>
<circle cx="22.5" cy="22" r="2.2" fill="#22c55e"/>
</svg>"""

def page_shell(title, desc, body, is_tool=False, faq_schema=None):
    nav_prefix = "../../" if is_tool else ""
    faq_script = ""
    if faq_schema:
        faq_script = f'<script type="application/ld+json">{json.dumps(faq_schema, ensure_ascii=False)}</script>'
    year = datetime.date.today().year
    return f"""<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — {SITE_NAME}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="index,follow">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebApplication","name":"{title}","applicationCategory":"BusinessApplication","operatingSystem":"Any","offers":{{"@type":"Offer","price":"0","priceCurrency":"UAH"}}}}</script>
{faq_script}
<style>{COMMON_CSS}</style>
</head>
<body>
<div class="wrap">
  <header class="top">
    <a class="brand" href="{nav_prefix}index.html">{LOGO_SVG}<span>{SITE_NAME}</span></a>
    <nav class="nav">
      <a href="{nav_prefix}index.html">Головна</a>
      <a href="{nav_prefix}dashboard.html">Панель</a>
    </nav>
  </header>

  <!-- AD_SLOT: top (з'явиться лише коли увімкнено в ad_config.js) -->
  <div class="ad-slot" data-ad-slot="top"></div>

  {body}

  <!-- AD_SLOT: bottom (з'явиться лише коли увімкнено в ad_config.js) -->
  <div class="ad-slot" data-ad-slot="bottom"></div>

  <footer>
    <span>© {year} {SITE_NAME}</span>
    <span><a href="{nav_prefix}privacy.html">Конфіденційність</a> · <a href="{nav_prefix}about.html">Про сайт</a></span>
  </footer>
</div>
<script src="{nav_prefix}ad_config.js"></script>
</body>
</html>"""

def faq_block(items):
    rows = "".join(
        f"<details><summary>{q}</summary><p>{a}</p></details>"
        for q, a in items
    )
    return f'<div class="card faq"><h2>Часті питання та як користуватися</h2>{rows}</div>'

def faq_schema(items):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in items
        ]
    }

# ================= 1. CSV -> JSON =================
csv_faq = [
    ("Як конвертувати CSV у JSON?", "Вставте CSV-текст або виберіть файл .csv, натисніть «Конвертувати в JSON» і за потреби завантажте результат кнопкою «Завантажити .json»."),
    ("Чи передаються дані на сервер?", "Ні. Уся обробка відбувається локально у вашому браузері через JavaScript."),
    ("Як обробляються лапки та коми всередині значень?", "Парсер підтримує стандартні CSV-лапки: поля в подвійних лапках можуть містити коми та екрановані лапки."),
]
CSV_HTML = """<h1>Конвертер CSV у JSON</h1>
<p class="lead">Завантаж CSV-файл або встав текст. Обробка відбувається локально у твоєму браузері.</p>
<div class="card">
  <label>Файл .csv</label>
  <input type="file" id="file" accept=".csv,text/csv">
  <label>Або встав CSV сюди</label>
  <textarea id="input" placeholder="name,role,salary&#10;Олена,бухгалтер,28000&#10;Ігор,менеджер,22000"></textarea>
  <div class="btn-group">
    <button class="btn" onclick="convert()">Конвертувати в JSON</button>
    <button class="btn secondary" onclick="fillExample()">Заповнити прикладом</button>
    <button class="btn secondary" onclick="copyOut()">Копіювати</button>
    <button class="btn secondary" onclick="downloadOut()">Завантажити .json</button>
  </div>
  <label>Результат JSON</label>
  <pre class="result" id="out">Тут з’явиться JSON…</pre>
</div>
<div class="ad-slot" data-ad-slot="inArticle"></div>
""" + faq_block(csv_faq) + """
<script>
function parseCSV(text){
  const rows=[]; let row=[], cur='', inQ=false;
  for(let i=0;i<text.length;i++){
    const c=text[i], n=text[i+1];
    if(inQ){
      if(c==='"' && n==='"'){cur+='"';i++;}
      else if(c==='"'){inQ=false;}
      else cur+=c;
    } else {
      if(c==='"') inQ=true;
      else if(c===','){row.push(cur);cur='';}
      else if(c==='\\n' || c==='\\r'){
        if(c==='\\r' && n==='\\n') i++;
        row.push(cur); cur='';
        if(row.some(x=>x.trim()!=='')) rows.push(row);
        row=[];
      } else cur+=c;
    }
  }
  row.push(cur);
  if(row.some(x=>x.trim()!=='')) rows.push(row);
  return rows;
}
function convert(){
  const txt=document.getElementById('input').value.trim();
  if(!txt){document.getElementById('out').textContent='Порожній ввід';return;}
  const rows=parseCSV(txt);
  if(rows.length<2){document.getElementById('out').textContent='Потрібно мінімум 2 рядки (заголовок + дані)';return;}
  const headers=rows[0].map(h=>h.trim());
  const data=rows.slice(1).map(r=>{
    const obj={};
    headers.forEach((h,i)=>obj[h]=(r[i]??'').trim());
    return obj;
  });
  document.getElementById('out').textContent=JSON.stringify(data,null,2);
}
function fillExample(){
  document.getElementById('input').value='name,role,salary\\nОлена,бухгалтер,28000\\nІгор,менеджер,22000\\nМарія,бухгалтер,26000';
  convert();
}
document.getElementById('file').addEventListener('change',e=>{
  const f=e.target.files[0]; if(!f)return;
  const r=new FileReader();
  r.onload=()=>{document.getElementById('input').value=r.result; convert();};
  r.readAsText(f,'utf-8');
});
function copyOut(){
  navigator.clipboard?.writeText(document.getElementById('out').textContent);
  alert('Скопійовано!');
}
function downloadOut(){
  const blob=new Blob([document.getElementById('out').textContent],{type:'application/json'});
  const a=document.createElement('a');
  a.href=URL.createObjectURL(blob); a.download='data.json'; a.click();
}
</script>"""

# ================= 2. SRT Cleaner =================
srt_faq = [
    ("Що робить очищувач субтитрів?", "Видаляє HTML-теги (<i>, <b>, <font> тощо), службові теги ASS/SSA у фігурних дужках, зайві пробіли та порожні блоки."),
    ("Чи можна вставити текст без файлу?", "Так, просто вставте вміст .srt у текстове поле і натисніть «Очистити»."),
    ("Чи зберігається оригінальний файл?", "Так, інструмент створює новий файл cleaned.srt для завантаження і не змінює ваш оригінал."),
]
SRT_HTML = """<h1>Очищувач субтитрів SRT</h1>
<p class="lead">Видаляє HTML-теги, зайві пробіли та порожні блоки з файлу субтитрів .srt.</p>
<div class="card">
  <label>Файл .srt</label>
  <input type="file" id="file" accept=".srt,text/plain">
  <label>Або встав текст SRT</label>
  <textarea id="input" placeholder="1&#10;00:00:01,000 --> 00:00:03,000&#10;<i>Привіт, світ!</i>"></textarea>
  <div class="btn-group">
    <button class="btn" onclick="clean()">Очистити</button>
    <button class="btn secondary" onclick="fillExample()">Заповнити прикладом</button>
    <button class="btn secondary" onclick="copyOut()">Копіювати</button>
    <button class="btn secondary" onclick="downloadOut()">Завантажити .srt</button>
  </div>
  <label>Очищений результат</label>
  <pre class="result" id="out">Тут з’явиться чистий SRT…</pre>
</div>
<div class="ad-slot" data-ad-slot="inArticle"></div>
""" + faq_block(srt_faq) + """
<script>
function clean(){
  let t=document.getElementById('input').value;
  if(!t.trim()){document.getElementById('out').textContent='Порожній ввід';return;}
  t=t.replace(/<[^>]+>/g,'');
  t=t.replace(/\\{\\\\[^}]+\\\\}/g,'');
  const blocks=t.split(/\\r?\\n\\s*\\r?\\n+/).map(b=>{
    const lines=b.split(/\\r?\\n/).map(l=>l.replace(/\\s+/g,' ').trim());
    return lines.join('\\n').trim();
  }).filter(b=>b.length>0);
  document.getElementById('out').textContent=blocks.join('\\n\\n')+'\\n';
}
function fillExample(){
  document.getElementById('input').value='1\\n00:00:01,000 --> 00:00:03,500\\n<i>Привіт,   це тестовий   субтитр!</i>\\n\\n2\\n00:00:04,000 --> 00:00:06,000\\n<font color="#ffffff">Другий рядок</font>\\n\\n\\n';
  clean();
}
document.getElementById('file').addEventListener('change',e=>{
  const f=e.target.files[0]; if(!f)return;
  const r=new FileReader();
  r.onload=()=>{document.getElementById('input').value=r.result; clean();};
  r.readAsText(f,'utf-8');
});
function copyOut(){navigator.clipboard?.writeText(document.getElementById('out').textContent);alert('Скопійовано!');}
function downloadOut(){
  const blob=new Blob([document.getElementById('out').textContent],{type:'text/plain;charset=utf-8'});
  const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download='cleaned.srt'; a.click();
}
</script>"""

# ================= 3. Plywood Cut =================
ply_faq = [
    ("Як вказати деталі для розкрою?", "Кожна деталь з нового рядка у форматі ширина x висота x кількість, наприклад 600x400x4."),
    ("Який алгоритм розкладки використовується?", "Проста полична (shelf) укладка з сортуванням деталей за висотою та шириною — швидка оцінка кількості листів і візуальна схема."),
    ("Чи можна врахувати пропил?", "Наразі розрахунок орієнтовний без запасу на пропил; для точного розкрою додайте 3–5 мм до кожної деталі."),
]
PLY_HTML = """<h1>Калькулятор розкрою фанери / плит</h1>
<p class="lead">Вкажи розмір листа та список деталей — отримай кількість листів і схему розкладки.</p>
<div class="card">
  <div class="row">
    <div><label>Ширина листа (мм)</label><input id="sw" type="number" value="2440"></div>
    <div><label>Висота листа (мм)</label><input id="sh" type="number" value="1220"></div>
  </div>
  <label>Деталі (ширина x висота x кількість, кожна з нового рядка)</label>
  <textarea id="parts">600x400x4
400x300x6
800x500x2</textarea>
  <div class="btn-group">
    <button class="btn" onclick="calc()">Розрахувати</button>
    <button class="btn secondary" onclick="fillExample()">Заповнити прикладом</button>
  </div>
  <div class="result" id="summary"></div>
  <canvas id="cv" width="800" height="420" style="display:none;width:100%;height:auto;margin-top:14px;border:1px solid var(--border);border-radius:10px;background:#0b1322"></canvas>
</div>
<div class="ad-slot" data-ad-slot="inArticle"></div>
""" + faq_block(ply_faq) + """
<script>
function calc(){
  const SW=+document.getElementById('sw').value, SH=+document.getElementById('sh').value;
  const raw=document.getElementById('parts').value.trim();
  if(!SW||!SH||!raw){alert('Заповніть розміри та деталі');return;}
  let parts=[];
  raw.split(/\\n/).forEach(l=>{
    const m=l.trim().match(/^(\\d+)\\s*[xх*]\\s*(\\d+)\\s*[xх*]\\s*(\\d+)$/i);
    if(m){
      const w=+m[1], h=+m[2], q=+m[3];
      for(let i=0;i<q;i++) parts.push({w,h});
    }
  });
  if(!parts.length){document.getElementById('summary').textContent='Не вдалося розпізнати деталі. Формат: 600x400x4';return;}
  parts.sort((a,b)=>(b.h-a.h)||(b.w-a.w));
  const sheets=[];
  parts.forEach(p=>{
    let placed=false;
    for(const s of sheets){
      for(const sh of s.shelves){
        if(p.h<=sh.h && sh.used+p.w<=SW){
          sh.items.push({w:p.w,h:p.h,x:sh.used,y:sh.y});
          sh.used+=p.w; placed=true; break;
        }
      }
      if(!placed && s.top+p.h<=SH){
        const sh={y:s.top,h:p.h,used:p.w,items:[{w:p.w,h:p.h,x:0,y:s.top}]};
        s.shelves.push(sh); s.top+=p.h; placed=true;
      }
      if(placed) break;
    }
    if(!placed){
      const sh={y:0,h:p.h,used:p.w,items:[{w:p.w,h:p.h,x:0,y:0}]};
      sheets.push({shelves:[sh],top:p.h});
    }
  });
  const totalArea=parts.reduce((a,p)=>a+p.w*p.h,0);
  const usedArea=sheets.length*SW*SH;
  const util=((totalArea/usedArea)*100).toFixed(1);
  document.getElementById('summary').textContent=
    `Деталей: ${parts.length}\\nПотрібно листів: ${sheets.length}\\nВикористання матеріалу: ${util}%`;
  draw(sheets, SW, SH);
}
function fillExample(){
  document.getElementById('sw').value=2440;
  document.getElementById('sh').value=1220;
  document.getElementById('parts').value='600x400x4\\n400x300x6\\n800x500x2';
  calc();
}
function draw(sheets, SW, SH){
  const cv=document.getElementById('cv'); cv.style.display='block';
  const ctx=cv.getContext('2d');
  const cols=Math.min(sheets.length,2), rows=Math.ceil(sheets.length/cols);
  const pad=20, cw=Math.floor((cv.width-pad*(cols+1))/cols), ch=Math.floor((cv.height-pad*(rows+1))/rows);
  ctx.clearRect(0,0,cv.width,cv.height);
  const sx=cw/SW, sy=ch/SH;
  sheets.forEach((s,idx)=>{
    const ox=pad+(idx%cols)*(cw+pad), oy=pad+Math.floor(idx/cols)*(ch+pad);
    ctx.strokeStyle='#475569'; ctx.lineWidth=2; ctx.strokeRect(ox,oy,cw,ch);
    ctx.fillStyle='#94a3b8'; ctx.font='12px sans-serif'; ctx.fillText('Лист '+(idx+1), ox+4, oy-6);
    const colsArr=['#38bdf8','#22c55e','#f59e0b','#a855f7','#ef4444'];
    let ci=0;
    s.shelves.forEach(sh=>{
      sh.items.forEach(it=>{
        const col=colsArr[ci++%colsArr.length];
        ctx.fillStyle=col+'44';
        ctx.strokeStyle=col;
        ctx.fillRect(ox+it.x*sx, oy+it.y*sy, it.w*sx, it.h*sy);
        ctx.strokeRect(ox+it.x*sx, oy+it.y*sy, it.w*sx, it.h*sy);
        ctx.fillStyle='#e2e8f0'; ctx.font='11px sans-serif';
        ctx.fillText(`${it.w}×${it.h}`, ox+it.x*sx+4, oy+it.y*sy+15);
      });
    });
  });
}
</script>"""

# ================= 4. VAT Reconciliation =================
vat_faq = [
    ("Що перевіряє звірка ПН/РК?", "Порівнює список податкових накладних (номер + сума) зі списком квитанцій/статусів і знаходить ПН без квитанції, заблоковані/відмовлені та дублікати."),
    ("Який формат рядків підтримується?", "Номер та значення через крапку з комою, кому або табуляцію. Наприклад: ПН001; 12000 або ПН001; Квитанція 1."),
    ("Чи безпечно завантажувати реєстр ПН?", "Так, файл читається виключно у вашому браузері й нікуди не надсилається."),
]
VAT_HTML = """<h1>Звірка ПН/РК та квитанцій</h1>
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
  <div class="btn-group">
    <button class="btn" onclick="checkReconciliation()">Перевірити</button>
    <button class="btn secondary" onclick="fillExample()">Заповнити прикладом</button>
    <button class="btn secondary" onclick="downloadVatCsv()">Завантажити CSV</button>
  </div>
  <div id="summary" class="result" style="display:none"></div>
  <div id="tableWrap" style="overflow:auto"></div>
  <p class="note">Формат рядка: <code>номер; сума</code> для А і <code>номер; статус</code> для Б. Підтримуються <code>;</code>, кома або табуляція.</p>
</div>
<div class="ad-slot" data-ad-slot="inArticle"></div>
""" + faq_block(vat_faq) + """
<script>
let vatRows = [];
function parseLines(txt){
  return txt.split(/\\r?\\n/).map(l=>l.trim()).filter(l=>l).map(l=>{
    const parts = l.split(/[;\\t,]+/).map(x=>x.trim());
    const num = (parts[0]||'').toUpperCase().replace(/\\s+/g,'');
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
  sum.textContent = `Всього ПН у списку А: ${total}\\nБез квитанції: ${noReceipt}\\nЗаблоковано/відмова: ${blocked}\\nДублікатів: ${dup}`;

  const html = `<table><thead><tr><th>ПН/РК</th><th>Сума / дані</th><th>К-сть</th><th>Статус</th><th>Рекомендація</th></tr></thead><tbody>${
    vatRows.map(r=>`<tr><td>${r.num}</td><td>${r.amount}</td><td>${r.qty}</td><td><span class="badge ${r.badge}">${r.status}</span></td><td>${r.rec}</td></tr>`).join('')
  }</tbody></table>`;
  document.getElementById('tableWrap').innerHTML = html;
}
function fillExample(){
  document.getElementById('listA').value='ПН001; 12000\\nПН002; 8500\\nПН003; 4300\\nПН004; 15000\\nПН004; 15000';
  document.getElementById('listB').value='ПН001; Квитанція 1\\nПН002; Заблоковано\\nПН003; Квитанція 1';
  checkReconciliation();
}
function downloadVatCsv(){
  if(!vatRows.length){ alert('Спочатку натисніть Перевірити'); return; }
  const lines = ['Номер;Сума;К-сть;Статус;Рекомендація', ...vatRows.map(r=>`${r.num};${r.amount};${r.qty};${r.status};${r.rec}`)];
  const blob = new Blob([lines.join('\\n')], {type:'text/csv;charset=utf-8'});
  const a = document.createElement('a'); a.href=URL.createObjectURL(blob); a.download='vat_reconciliation.csv'; a.click();
}
function loadFile(inputId, targetId){
  const f=document.getElementById(inputId).files[0]; if(!f) return;
  const r=new FileReader(); r.onload=()=>{ document.getElementById(targetId).value=r.result; }; r.readAsText(f,'utf-8');
}
document.getElementById('fileA').addEventListener('change', ()=>loadFile('fileA','listA'));
document.getElementById('fileB').addEventListener('change', ()=>loadFile('fileB','listB'));
</script>"""

# ================= 5. Vacation / ESV =================
vac_faq = [
    ("Як розподіляються перехідні відпускні?", "Сума відпускних ділиться пропорційно до календарних днів відпустки, що припадають на кожен місяць, і додається до зарплати відповідного місяця."),
    ("Як рахується доплата до МЗП та ЄСВ?", "Інструмент порівнює загальну базу місяця (зарплата + відпускні) з МЗП, показує потрібну доплату та нараховує ЄСВ на базу не меншу за МЗП."),
    ("Чи можна змінити ставку ЄСВ?", "Так, поле ставки доступне для редагування (стандартно 22%, для деяких випадків — 8.41% тощо)."),
]
VAC_HTML = """<h1>Калькулятор перехідних відпускних, ЄСВ та МЗП</h1>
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
  <div class="btn-group">
    <button class="btn" onclick="calcVac()">Розрахувати</button>
    <button class="btn secondary" onclick="fillExample()">Заповнити прикладом</button>
  </div>
  <div id="vacOut" class="result">Тут з’явиться розрахунок…</div>
</div>
<div class="ad-slot" data-ad-slot="inArticle"></div>
""" + faq_block(vac_faq) + """
<script>
function calcMonth(name, sal, vac, mzp, rate){
  const base = sal + vac;
  const topUp = Math.max(0, mzp - base);
  const esvBase = Math.max(base, mzp);
  const esv = esvBase * (rate/100);
  return {name, sal, vac, base, mzp, topUp, esvBase, esv};
}
function calcVac(){
  const rate = +document.getElementById('esvRate').value || 22;
  const rows = [
    calcMonth(document.getElementById('m1name').value, +document.getElementById('m1sal').value||0, +document.getElementById('m1vac').value||0, +document.getElementById('m1mzp').value||0, rate),
    calcMonth(document.getElementById('m2name').value, +document.getElementById('m2sal').value||0, +document.getElementById('m2vac').value||0, +document.getElementById('m2mzp').value||0, rate)
  ];
  let txt = 'Місяць | База (зп+відп.) | МЗП | Доплата до МЗП | База ЄСВ | ЄСВ\\n';
  txt += '------------------------------------------------------------\\n';
  rows.forEach(r=>{
    txt += `${r.name} | ${r.base.toFixed(2)} | ${r.mzp.toFixed(2)} | ${r.topUp.toFixed(2)} | ${r.esvBase.toFixed(2)} | ${r.esv.toFixed(2)}\\n`;
  });
  const totalEsv = rows.reduce((a,r)=>a+r.esv,0);
  txt += '\\nВсього ЄСВ до сплати: ' + totalEsv.toFixed(2) + ' грн';
  document.getElementById('vacOut').textContent = txt;
}
function fillExample(){
  document.getElementById('m1name').value='Грудень 2026';
  document.getElementById('m1sal').value=6000;
  document.getElementById('m1vac').value=4200;
  document.getElementById('m1mzp').value=8000;
  document.getElementById('m2name').value='Січень 2027';
  document.getElementById('m2sal').value=5000;
  document.getElementById('m2vac').value=2800;
  document.getElementById('m2mzp').value=8647;
  document.getElementById('esvRate').value=22;
  calcVac();
}
</script>"""

# ================= 6. Sick leave =================
sick_faq = [
    ("Як оплачуються перші дні лікарняного?", "Перші 5 календарних днів тимчасової непрацездатності оплачує роботодавець, решту днів — ПФУ (за умови наявності страхового стажу)."),
    ("Як враховується страховий стаж?", "Відсоток оплати залежить від стажу: до 3 років — 50%, 3–5 — 60%, 5–8 — 70%, понад 8 років — 100%."),
    ("Що робити, якщо працівник працював під час хвороби?", "Дні роботи під час лікарняного не оплачуються як лікарняні; потрібно врахувати це в табелі. Поставте відповідну галочку в калькуляторі для нагадування."),
]
SICK_HTML = """<h1>Калькулятор лікарняних і дедлайнів ПФУ</h1>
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
  <div class="btn-group">
    <button class="btn" onclick="calcSick()">Розрахувати</button>
    <button class="btn secondary" onclick="fillExample()">Заповнити прикладом</button>
  </div>
  <div id="sickOut" class="result">Тут з’явиться розрахунок…</div>
</div>
<div class="ad-slot" data-ad-slot="inArticle"></div>
""" + faq_block(sick_faq) + """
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

  let txt = `Кількість календарних днів: ${days}\\n`;
  txt += `Оплата за стажем: ${(pct*100).toFixed(0)}%, денна ставка: ${daily.toFixed(2)} грн\\n`;
  txt += `Роботодавець (${employerDays} дн.): ${employerPay.toFixed(2)} грн\\n`;
  txt += `ПФУ (${pfuDays} дн.): ${pfuPay.toFixed(2)} грн\\n`;
  txt += `Разом: ${total.toFixed(2)} грн\\n`;
  txt += `Орієнтовний дедлайн подання заяви-розрахунку: до ${deadline.toLocaleDateString('uk-UA')} (10 кал. днів після місяця закриття)\\n`;
  if(worked) txt += '\\nУвага: якщо працівник працював під час хвороби, ці дні не оплачуються (потрібно виключити згідно з табелем).';
  document.getElementById('sickOut').textContent = txt;
}
function fillExample(){
  document.getElementById('start').value='2026-12-10';
  document.getElementById('end').value='2026-12-18';
  document.getElementById('avg').value=650;
  document.getElementById('exp').value='0.7';
  document.getElementById('worked').checked=false;
  calcSick();
}
</script>"""

tool_defs = [
    {
        "slug": "vat-reconciliation",
        "title": "Звірка ПН/РК та квитанцій",
        "desc": "Пошук податкових накладних без квитанцій, заблокованих та дублікатів у реєстрі. Обробка файлів локально у браузері.",
        "category": "accounting",
        "html": VAT_HTML,
        "faq": vat_faq
    },
    {
        "slug": "vacation-esv-calc",
        "title": "Калькулятор перехідних відпускних та ЄСВ",
        "desc": "Розподіл відпускних між місяцями, перевірка бази ЄСВ та доплати до МЗП.",
        "category": "accounting",
        "html": VAC_HTML,
        "faq": vac_faq
    },
    {
        "slug": "sick-leave-calc",
        "title": "Калькулятор лікарняних і дедлайнів ПФУ",
        "desc": "Розрахунок виплати за стажем, перші 5 днів роботодавцем, решта ПФУ, орієнтовний дедлайн заяви-розрахунку.",
        "category": "accounting",
        "html": SICK_HTML,
        "faq": sick_faq
    },
    {
        "slug": "csv-to-json",
        "title": "Конвертер CSV у JSON",
        "desc": "Завантаж CSV — отримай JSON із коректним парсингом лапок і ком. Працює офлайн у браузері.",
        "category": "files",
        "html": CSV_HTML,
        "faq": csv_faq
    },
    {
        "slug": "srt-cleaner",
        "title": "Очищувач субтитрів SRT",
        "desc": "Прибирає HTML-теги та порожні блоки з файлів .srt прямо у браузері. Файли не завантажуються на сервер.",
        "category": "files",
        "html": SRT_HTML,
        "faq": srt_faq
    },
    {
        "slug": "plywood-cut",
        "title": "Калькулятор розкрою фанери",
        "desc": "Введи розмір листа та деталі — отримай потрібну кількість листів і просту схему розкладки.",
        "category": "files",
        "html": PLY_HTML,
        "faq": ply_faq
    },
]

all_meta = []
today = datetime.date.today().isoformat()

for t in tool_defs:
    d = os.path.join(TOOLS, t["slug"])
    os.makedirs(d, exist_ok=True)
    page = page_shell(
        t["title"], t["desc"], t["html"],
        is_tool=True,
        faq_schema=faq_schema(t["faq"])
    )
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page)
    meta = {
        "slug": t["slug"],
        "title": t["title"],
        "desc": t["desc"],
        "category": t["category"],
        "date": today,
        "status": "ok"
    }
    json.dump(meta, open(os.path.join(d, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    all_meta.append(meta)

# Головна сторінка з категоріями, бейджами довіри та пошуком
def render_cards(items):
    return "".join(
        f'''<div class="tool-card" data-search="{t['title'].lower()} {t['desc'].lower()}">
          <div><h3>{t['title']}</h3><p>{t['desc']}</p></div>
          <a class="btn" href="tools/{t['slug']}/index.html">Відкрити інструмент →</a>
        </div>'''
        for t in items
    )

acc_items = [t for t in all_meta if t["category"] == "accounting"]
file_items = [t for t in all_meta if t["category"] == "files"]

home_body = """
<h1>Корисні браузерні інструменти</h1>
<p class="lead">Безкоштовні інструменти для бухгалтерів, підприємців та роботи з файлами. Усе працює локально у вашому браузері.</p>
<div class="badges">
  <span class="badge-pill">✓ Безкоштовно</span>
  <span class="badge-pill">🔒 Дані не покидають пристрій</span>
  <span class="badge-pill">⚡ Без реєстрації</span>
</div>
<div class="search-wrap">
  <input id="search" type="search" placeholder="Пошук інструмента (напр. ПН, ЄСВ, CSV)…" oninput="filterCards(this.value)">
</div>
<div class="section-title">📊 Бухгалтерія та податки</div>
<div class="grid" id="grid-accounting">{render_cards(acc_items)}</div>
<div class="section-title">🗂 Файли, тексти та розрахунки</div>
<div class="grid" id="grid-files">{render_cards(file_items)}</div>
<script>
function filterCards(q){
  q=(q||'').trim().toLowerCase();
  document.querySelectorAll('.tool-card').forEach(el=>{
    const txt=el.getAttribute('data-search')||'';
    el.style.display = (!q || txt.includes(q)) ? '' : 'none';
  });
}
</script>
"""
.replace("{render_cards(acc_items)}", render_cards(acc_items)).replace("{render_cards(file_items)}", render_cards(file_items))
open(os.path.join(PUB, "index.html"), "w", encoding="utf-8").write(
    page_shell("Головна", "Безкоштовні онлайн-інструменти для бухгалтерів, підприємців та роботи з файлами.", home_body)
)

# Панель власника
dash_body = """
<h1>Панель власника</h1>
<p class="lead">Контроль згенерованих інструментів, оновлень та доходу.</p>
<div class="grid">
  <div class="card"><div>Всього інструментів</div><div class="stat" id="total">…</div></div>
  <div class="card"><div>Дохід (USD)</div><div class="stat" id="earned">…</div></div>
  <div class="card"><div>Оновлено</div><div id="updated" style="margin-top:8px;font-size:.95rem">…</div></div>
</div>
<div class="card">
  <h2>Згенеровані інструменти</h2>
  <div class="grid" id="tools"></div>
</div>
<div class="card">
  <h2>Фінанси та реклама</h2>
  <p id="finNote" style="color:var(--muted)"></p>
  <p class="note">Щоб увімкнути рекламу на сайті: відкрий файл <code>public/ad_config.js</code>, встав код банера (AdSense або партнерський) та постав <code>enabled: true</code>. Банери автоматично з’являться у дозволених місцях.</p>
</div>
<script>
fetch('data.json').then(r=>r.json()).then(d=>{
  document.getElementById('total').innerText = d.total_tools;
  document.getElementById('earned').innerText = '$' + (d.earnings?.total_usd ?? 0).toFixed(2);
  document.getElementById('updated').innerText = d.updated;
  document.getElementById('finNote').innerText = d.earnings?.note || '';
  document.getElementById('tools').innerHTML = (d.tools||[]).map(t =>
    `<div class="tool-card"><div><h3><a href="tools/${t.slug}/index.html">${t.title}</a></h3><p>${t.desc}</p></div><small style="color:var(--muted)">${t.date}</small></div>`
  ).join('');
});
</script>
"""
open(os.path.join(PUB, "dashboard.html"), "w", encoding="utf-8").write(
    page_shell("Панель власника", "Внутрішня панель контролю.", dash_body)
)

# Privacy & About
open(os.path.join(PUB, "privacy.html"), "w", encoding="utf-8").write(
    page_shell("Політика конфіденційності", "Privacy",
        "<h1>Політика конфіденційності</h1><div class='card'><p>Усі інструменти працюють локально у браузері. Персональні дані та завантажені файли не надсилаються на сервер. Сторонні рекламні мережі (після підключення) можуть використовувати cookies.</p></div>")
)
open(os.path.join(PUB, "about.html"), "w", encoding="utf-8").write(
    page_shell("Про сайт", "About",
        "<h1>Про сайт</h1><div class='card'><p>MyFactory · Інструменти — колекція безкоштовних браузерних інструментів для бухгалтерів, підприємців та швидкої роботи з файлами й розрахунками.</p></div>")
)

# ad_config.js — єдине місце для підключення реклами
ad_config = r"""/*
  КЕРУВАННЯ РЕКЛАМОЮ НА САЙТІ
  ---------------------------
  1. Коли отримаєте схвалення Google AdSense або партнерський банер:
     - Увімкніть рекламу: enabled: true
     - Якщо треба скрипт у <head> (наприклад, AdSense), вставте його в headAdScript.
     - Вставте HTML-код банера у потрібні поля: top, inArticle, bottom.
  2. Місця показу:
     - top: під шапкою на всіх сторінках (використовуйте рідко, щоб не дратувати)
     - inArticle: на сторінках інструментів після блоку з інструментом/перед FAQ
     - bottom: над футером на всіх сторінках
  3. Якщо enabled: false або поле порожнє — блок взагалі не показується.
*/
window.SITE_ADS = {
  enabled: false,
  headAdScript: "",
  top: "",
  inArticle: "",
  bottom: ""
};

(function(){
  var cfg = window.SITE_ADS || {};
  if (cfg.headAdScript) {
    var tmp = document.createElement('div');
    tmp.innerHTML = cfg.headAdScript;
    Array.from(tmp.childNodes).forEach(function(n){ document.head.appendChild(n); });
  }
  if (!cfg.enabled) return;
  document.querySelectorAll('.ad-slot').forEach(function(slot){
    var key = slot.getAttribute('data-ad-slot');
    if (key && cfg[key]) {
      slot.innerHTML = cfg[key];
      if (window.adsbygoogle) {
        try { (adsbygoogle = window.adsbygoogle || []).push({}); } catch(e){}
      }
    }
  });
})();
"""
open(os.path.join(PUB, "ad_config.js"), "w", encoding="utf-8").write(ad_config)

# robots.txt
open(os.path.join(PUB, "robots.txt"), "w", encoding="utf-8").write(
    f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n"
)

# data.json
data = {
    "updated": datetime.datetime.now().isoformat(timespec="seconds"),
    "total_tools": len(all_meta),
    "tools": all_meta,
    "earnings": {
        "adsense_usd": 0.0,
        "affiliate_usd": 0.0,
        "total_usd": 0.0,
        "note": "Оновлюй вручну в data.json або підключи API пізніше"
    }
}
json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# sitemap.xml
urls = [
    f"<url><loc>{BASE_URL}/</loc></url>",
    f"<url><loc>{BASE_URL}/dashboard.html</loc></url>",
] + [f"<url><loc>{BASE_URL}/tools/{t['slug']}/</loc></url>" for t in all_meta]
open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8").write(
    '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(urls) + "</urlset>"
)
print("OK: оновлено дизайн, категорії, приклади, FAQ, ad_config.js та sitemap. Інструментів:", len(all_meta))
