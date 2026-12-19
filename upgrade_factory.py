import os, json, datetime

BASE = os.path.expanduser("~/my-factory")
PUB = os.path.join(BASE, "public")
TOOLS = os.path.join(PUB, "tools")
DATA = os.path.join(PUB, "data.json")

os.makedirs(TOOLS, exist_ok=True)

COMMON_CSS = """
:root{--bg:#0b1120;--card:#111827;--card2:#1e293b;--border:#334155;--text:#e2e8f0;--muted:#94a3b8;--accent:#38bdf8;--ok:#22c55e}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;background:var(--bg);color:var(--text);line-height:1.55}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:900px;margin:0 auto;padding:20px 16px 60px}
header.top{display:flex;justify-content:space-between;align-items:center;padding:14px 0;border-bottom:1px solid var(--border);margin-bottom:24px}
.brand{font-weight:800;font-size:1.15rem;letter-spacing:.3px}
.nav a{margin-left:14px;font-size:.95rem}
h1{font-size:1.8rem;margin:8px 0 10px}
p.lead{color:var(--muted);margin:0 0 20px}
.card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:20px;margin-bottom:18px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
.tool-card{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:18px;display:flex;flex-direction:column;justify-content:space-between;transition:border-color .2s}
.tool-card:hover{border-color:var(--accent)}
.tool-card h3{margin:0 0 8px;font-size:1.15rem}
.tool-card p{margin:0 0 14px;color:var(--muted);font-size:.95rem}
.btn,.tool-card .btn{display:inline-block;background:#2563eb;color:#fff;border:none;padding:10px 16px;border-radius:10px;font-weight:600;cursor:pointer;font-size:.95rem;text-align:center}
.btn:hover{background:#1d4ed8;text-decoration:none}
.btn.secondary{background:#334155}.btn.secondary:hover{background:#475569}
label{display:block;font-size:.9rem;color:var(--muted);margin:10px 0 4px}
input,textarea,select{width:100%;background:var(--card2);color:#fff;border:1px solid var(--border);border-radius:10px;padding:10px 12px;font-size:.95rem;font-family:inherit}
textarea{min-height:130px;resize:vertical;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.88rem}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.result{background:#0f172a;border:1px solid var(--border);border-radius:10px;padding:12px;margin-top:14px;white-space:pre-wrap;font-family:ui-monospace,monospace;font-size:.88rem;max-height:300px;overflow:auto}
.stat{font-size:1.7rem;font-weight:800;color:var(--ok)}
.ad-slot{margin-top:28px;padding:14px;border:1px dashed var(--border);border-radius:12px;text-align:center;color:#64748b;font-size:.85rem}
footer{margin-top:36px;padding-top:18px;border-top:1px solid var(--border);font-size:.85rem;color:var(--muted);display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
canvas{max-width:100%;background:#0f172a;border:1px solid var(--border);border-radius:10px;margin-top:12px}
@media(max-width:600px){.row{grid-template-columns:1fr}}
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
  <div class="ad-slot">Рекламне місце (AdSense / партнерські посилання — додамо після запуску трафіку)</div>
  <footer>
    <span>© {datetime.date.today().year} MyFactory Tools</span>
    <span><a href="{nav_prefix}privacy.html">Конфіденційність</a> · <a href="{nav_prefix}about.html">Про сайт</a></span>
  </footer>
</div>
</body>
</html>"""

# --- 1. CSV -> JSON ---
CSV_HTML = """<h1>Конвертер CSV у JSON</h1>
<p class="lead">Завантаж CSV-файл або встав текст. Обробка відбувається локально у твоєму браузері.</p>
<div class="card">
  <label>Файл .csv</label>
  <input type="file" id="file" accept=".csv,text/csv">
  <label>Або встав CSV сюди</label>
  <textarea id="input" placeholder="name,age&#10;Alice,30&#10;Bob,25"></textarea>
  <div style="margin-top:12px;display:flex;gap:10px;flex-wrap:wrap">
    <button class="btn" onclick="convert()">Конвертувати в JSON</button>
    <button class="btn secondary" onclick="copyOut()">Копіювати</button>
    <button class="btn secondary" onclick="downloadOut()">Завантажити .json</button>
  </div>
  <label>Результат JSON</label>
  <pre class="result" id="out">Тут з’явиться JSON…</pre>
</div>
<div class="card">
  <h3>Як користуватися</h3>
  <p style="color:var(--muted)">Перший рядок CSV використовується як назви полів (ключів). Лапки та коми всередині значень обробляються коректно.</p>
</div>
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
    headers.forEach((h,i)=>obj[h]= (r[i]??'').trim());
    return obj;
  });
  document.getElementById('out').textContent=JSON.stringify(data,null,2);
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

# --- 2. SRT Cleaner ---
SRT_HTML = """<h1>Очищувач субтитрів SRT</h1>
<p class="lead">Видаляє HTML-теги, зайві пробіли та порожні блоки з файлу субтитрів .srt.</p>
<div class="card">
  <label>Файл .srt</label>
  <input type="file" id="file" accept=".srt,text/plain">
  <label>Або встав текст SRT</label>
  <textarea id="input" placeholder="1&#10;00:00:01,000 --> 00:00:03,000&#10;<i>Привіт, світ!</i>"></textarea>
  <div style="margin-top:12px;display:flex;gap:10px;flex-wrap:wrap">
    <button class="btn" onclick="clean()">Очистити</button>
    <button class="btn secondary" onclick="copyOut()">Копіювати</button>
    <button class="btn secondary" onclick="downloadOut()">Завантажити .srt</button>
  </div>
  <label>Очищений результат</label>
  <pre class="result" id="out">Тут з’явиться чистий SRT…</pre>
</div>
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

# --- 3. Plywood Cut ---
PLY_HTML = """<h1>Калькулятор розкрою фанери / плит</h1>
<p class="lead">Вкажи розмір листа та список деталей — отримай кількість листів і схему розкладки.</p>
<div class="card">
  <div class="row">
    <div><label>Ширина листа (мм)</label><input id="sw" type="number" value="2440"></div>
    <div><label>Висота листа (мм)</label><input id="sh" type="number" value="1220"></div>
  </div>
  <label>Деталі (формат: ширина x висота x кількість, кожна з нового рядка)</label>
  <textarea id="parts">600x400x4
400x300x6
800x500x2</textarea>
  <div style="margin-top:12px"><button class="btn" onclick="calc()">Розрахувати</button></div>
  <div class="result" id="summary"></div>
  <canvas id="cv" width="800" height="420" style="display:none"></canvas>
</div>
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
      // проста полична укладка (shelf)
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
    ctx.fillStyle='#94a3b8'; ctx.font='12px sans-serif'; ctx.fillText('Лист '+(idx+1), ox+4, oy-5);
    const colsArr=['#38bdf8','#22c55e','#f59e0b','#a855f7','#ef4444'];
    let ci=0;
    s.shelves.forEach(sh=>{
      sh.items.forEach(it=>{
        ctx.fillStyle=colsArr[ci++%colsArr.length]+'55';
        ctx.strokeStyle=colsArr[ci%colsArr.length];
        ctx.fillRect(ox+it.x*sx, oy+it.y*sy, it.w*sx, it.h*sy);
        ctx.strokeRect(ox+it.x*sx, oy+it.y*sy, it.w*sx, it.h*sy);
        ctx.fillStyle='#e2e8f0'; ctx.font='11px sans-serif';
        ctx.fillText(`${it.w}×${it.h}`, ox+it.x*sx+4, oy+it.y*sy+15);
      });
    });
  });
}
</script>"""

# Записуємо 3 інструменти
tools_def = [
    ("csv-to-json", "Конвертер CSV у JSON", "Завантаж CSV — отримай JSON із коректним парсингом лапок і ком. Працює офлайн у браузері.", CSV_HTML),
    ("srt-cleaner", "Очищувач субтитрів SRT", "Прибирає HTML-теги та порожні блоки з файлів .srt прямо у браузері. Файли не завантажуються на сервер.", SRT_HTML),
    ("plywood-cut", "Калькулятор розкрою фанери", "Введи розмір листа та деталі — отримай потрібну кількість листів і просту схему розкладки.", PLY_HTML),
]

tools_meta = []
for slug, title, desc, body in tools_def:
    d = os.path.join(TOOLS, slug)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page_shell(title, desc, body, is_tool=True))
    meta = {"slug": slug, "title": title, "desc": desc, "date": datetime.date.today().isoformat(), "status": "ok"}
    json.dump(meta, open(os.path.join(d, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    tools_meta.append(meta)

# Головна сторінка — красива сітка карток
cards = "".join(
    f'''<div class="tool-card">
      <div><h3>{t["title"]}</h3><p>{t["desc"]}</p></div>
      <a class="btn" href="tools/{t["slug"]}/index.html">Відкрити інструмент →</a>
    </div>'''
    for t in tools_meta
)
home_body = f"""
<h1>Корисні онлайн-інструменти</h1>
<p class="lead">Безкоштовні інструменти, які працюють прямо у твоєму браузері без реєстрації та відправки файлів на сервер.</p>
<div class="grid">{cards}</div>
"""
open(os.path.join(PUB, "index.html"), "w", encoding="utf-8").write(page_shell("Головна", "Безкоштовні онлайн-інструменти для роботи з файлами та розрахунків.", home_body))

# Панель власника — красива
dash_body = """
<h1>Панель власника</h1>
<p class="lead">Контроль згенерованих інструментів та доходу.</p>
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
  <h2>Фінанси</h2>
  <p id="finNote" style="color:var(--muted)"></p>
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
open(os.path.join(PUB, "dashboard.html"), "w", encoding="utf-8").write(page_shell("Панель власника", "Внутрішня панель контролю.", dash_body))

# Privacy & About
open(os.path.join(PUB, "privacy.html"), "w", encoding="utf-8").write(page_shell("Політика конфіденційності", "Privacy", "<h1>Політика конфіденційності</h1><div class='card'><p>Усі інструменти працюють локально у браузері. Персональні дані не збираються. Сторонні рекламні мережі можуть використовувати cookies.</p></div>"))
open(os.path.join(PUB, "about.html"), "w", encoding="utf-8").write(page_shell("Про сайт", "About", "<h1>Про сайт</h1><div class='card'><p>MyFactory Tools — колекція безкоштовних браузерних інструментів для швидкої роботи з файлами та розрахунків.</p></div>"))

# data.json
data = {
    "updated": datetime.datetime.now().isoformat(timespec="seconds"),
    "total_tools": len(tools_meta),
    "tools": tools_meta,
    "earnings": {"adsense_usd": 0.0, "affiliate_usd": 0.0, "total_usd": 0.0, "note": "Оновлюй вручну або через API пізніше"}
}
json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# Оновлюємо sitemap
BASE_URL = "https://kolumb369.github.io/my-factory"
urls = [f"<url><loc>{BASE_URL}/</loc></url>"] + [f"<url><loc>{BASE_URL}/tools/{t['slug']}/</loc></url>" for t in tools_meta]
open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8").write(
    '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(urls) + "</urlset>"
)
print("OK: оновлено дизайн і робочі інструменти")
