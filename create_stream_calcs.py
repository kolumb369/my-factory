import os, json, datetime

BASE = os.path.expanduser("~/my-factory")
PUB = os.path.join(BASE, "public")
TOOLS = os.path.join(PUB, "tools")
DATA = os.path.join(PUB, "data.json")
SITE_NAME = "MyFactory · Інструменти"
BASE_URL = "https://kolumb369.github.io/my-factory"
os.makedirs(TOOLS, exist_ok=True)

CSS = r"""
:root{--bg:#0b1120;--card:#111827;--card2:#1e293b;--border:#2b3a52;--text:#e6edf7;--muted:#a3b3c9;--accent:#38bdf8;--accent2:#2563eb;--ok:#22c55e;--warn:#f59e0b;--bad:#ef4444;--radius:16px}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;background:radial-gradient(1000px 500px at 80% -10%,#16233b 0%,var(--bg) 55%);color:var(--text);line-height:1.55}
a{color:var(--accent);text-decoration:none} a:hover{text-decoration:underline}
.wrap{max-width:980px;margin:0 auto;padding:18px 16px 64px}
header.top{display:flex;justify-content:space-between;align-items:center;padding:14px 0 16px;border-bottom:1px solid var(--border);margin-bottom:24px;gap:12px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:1.1rem;color:#fff}
.nav a{margin-left:14px;color:var(--accent);font-size:.95rem}
h1{font-size:1.8rem;margin:6px 0 10px} h2{font-size:1.25rem;margin:20px 0 10px} h3{margin:0 0 8px;font-size:1.08rem}
p.lead{color:var(--muted);margin:0 0 18px}
.card{background:linear-gradient(180deg,#131c2e 0%,#101827 100%);border:1px solid var(--border);border-radius:var(--radius);padding:20px;margin-bottom:18px;box-shadow:0 10px 26px -10px rgba(0,0,0,.55)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
.tool-card{background:linear-gradient(180deg,#131c2e 0%,#101827 100%);border:1px solid var(--border);border-radius:14px;padding:18px;display:flex;flex-direction:column;justify-content:space-between}
.btn{display:inline-block;background:var(--accent2);color:#fff;border:none;padding:10px 16px;border-radius:10px;font-weight:650;cursor:pointer;font-size:.94rem;text-align:center}
.btn:hover{background:#1d4ed8} .btn.secondary{background:#263449;color:#dbe7f7}
.btn-group{display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}
label{display:block;font-size:.88rem;color:var(--muted);margin:10px 0 4px}
input,textarea,select{width:100%;background:#0f172a;color:#fff;border:1px solid var(--border);border-radius:10px;padding:10px 12px;font-size:.95rem;outline:none}
input:focus,select:focus{border-color:var(--accent);box-shadow:0 0 0 3px rgba(56,189,248,.16)}
.row{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.row3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.faq details{background:#0f172a;border:1px solid var(--border);border-radius:12px;padding:12px 14px;margin-bottom:10px}
.faq summary{cursor:pointer;font-weight:650} .faq p{color:var(--muted);margin:8px 0 0;font-size:.93rem}
.ad-slot{margin:22px 0;text-align:center} .ad-slot:empty{display:none}
footer{margin-top:36px;padding-top:18px;border-top:1px solid var(--border);font-size:.85rem;color:var(--muted);display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
.note{font-size:.82rem;color:var(--muted);margin-top:10px}
.stream-btn{position:fixed;top:14px;right:14px;z-index:9999;background:linear-gradient(135deg,#ef4444,#f97316);color:#fff;border:none;padding:10px 16px;border-radius:999px;cursor:pointer;font-weight:800;font-size:.9rem;box-shadow:0 4px 20px rgba(239,68,68,.55)}
body.stream .stream-btn{background:linear-gradient(135deg,#22c55e,#16a34a)}
.result-card{background:linear-gradient(135deg,#1e3a8a 0%,#312e81 55%,#4c1d95 100%);border:2px solid #38bdf8;text-align:center;padding:28px 20px;box-shadow:0 0 50px -12px rgba(56,189,248,.65)}
.result-label{font-size:.88rem;color:#bae6fd;text-transform:uppercase;letter-spacing:2.5px;font-weight:700;margin-bottom:10px}
.result-total{font-size:3.2rem;font-weight:900;line-height:1.05;background:linear-gradient(180deg,#fff 0%,#38bdf8 100%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:#38bdf8;font-variant-numeric:tabular-nums;letter-spacing:-1px}
.result-total.flash{animation:flashPulse .45s ease-out}
@keyframes flashPulse{0%{transform:scale(1)}45%{transform:scale(1.07)}100%{transform:scale(1)}}
.result-sub{font-size:1rem;color:#cbd5e1;margin-top:8px;font-weight:600}
.breakdown{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px}
.bd-item{background:#0f172a;border:1px solid var(--border);border-radius:10px;padding:10px 12px}
.bd-label{font-size:.72rem;color:var(--muted);text-transform:uppercase;letter-spacing:.5px}
.bd-value{font-size:1.05rem;font-weight:800;color:#e6edf7;margin-top:3px;font-variant-numeric:tabular-nums}
body.stream .wrap{padding:8px;max-width:100%}
body.stream header.top,body.stream h1,body.stream .lead,body.stream .faq,body.stream footer,body.stream .ad-slot,body.stream .note{display:none !important}
body.stream .card{padding:10px;margin-bottom:8px;border-radius:12px}
body.stream .result-card{padding:22px 12px;border-width:2px}
body.stream .result-total{font-size:4.5rem;letter-spacing:-2px}
body.stream .result-sub{font-size:1rem}
body.stream input,body.stream select{padding:9px 10px;font-size:1.05rem;font-weight:600}
body.stream label{font-size:.72rem;margin:4px 0 2px}
body.stream .row,body.stream .row3{gap:6px}
body.stream .breakdown{grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:6px}
@media(max-width:640px){.row,.row3{grid-template-columns:1fr}.btn-group .btn{flex:1 1 100%}.result-total{font-size:2.6rem}}
"""

def shell(title, desc, body):
    return (
        '<!DOCTYPE html><html lang="uk"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>' + title + ' — ' + SITE_NAME + '</title><meta name="description" content="' + desc + '">'
        '<script src="https://telegram.org/js/telegram-web-app.js"></script>'
        '<style>' + CSS + '</style></head><body>'
        '<button class="stream-btn" onclick="toggleStream()">🎬 Стрім</button><div class="wrap">'
        '<header class="top"><a class="brand" href="../../index.html">♟ ' + SITE_NAME + '</a>'
        '<nav class="nav"><a href="../../index.html">Головна</a><a href="../../dashboard.html">Панель</a></nav></header>'
        '<div class="ad-slot" data-ad-slot="top"></div>' + body +
        '<div class="ad-slot" data-ad-slot="bottom"></div>'
        '<footer><span>© ' + str(datetime.date.today().year) + ' ' + SITE_NAME + '</span><span><a href="../../privacy.html">Конфіденційність</a> · <a href="../../about.html">Про сайт</a></span></footer>'
        '</div><script src="../../ad_config.js"></script>'
        '<script>'
        'function toggleStream(){document.body.classList.toggle("stream");'
        'var b=document.querySelector(".stream-btn");'
        'if(document.body.classList.contains("stream")){b.textContent="✖ Вийти";}else{b.textContent="🎬 Стрім";}}'
        'if(window.Telegram&&window.Telegram.WebApp){var tg=window.Telegram.WebApp;tg.ready();tg.expand();}'
        '</script></body></html>'
    )

def faq(items):
    return '<div class="card faq"><h2>Часті питання</h2>' + ''.join(
        '<details><summary>' + q + '</summary><p>' + a + '</p></details>' for q, a in items
    ) + '</div>'

CAR_FAQ = [
    ("Як рахується акциз у 2026?", "Бензин: 50 €/1000 см³ (до 3000 см³) або 100 € (понад 3000). Дизель: 75 €/1000 см³ (до 3500) або 150 € (понад 3500). Сума множиться на коефіцієнт віку: clamp(2026 − рік − 1, 1, 15)."),
    ("Чи є пільги для електро у 2026?", "Мито 0%, пенсійний збір 0%. Але з 1 січня 2026 року ПДВ-пільгу скасовано: електро сплачує ПДВ 20% на (митна вартість + акциз). Акциз — 1 € за 1 кВт·год."),
    ("Пенсійний збір?", "База = митна вартість + мито + акциз. 3% до 549 120 грн, 4% до 965 120 грн, 5% понад. ПМ 2026 = 3 328 грн.")
]

CAR_HTML = r"""
<h1>🚗 Калькулятор розмитнення авто 2026</h1>
<p class="lead">Live-розрахунок мита, акцизу, ПДВ та пенсійного збору. Для TikTok-стріму натисни «🎬 Стрім».</p>
<div class="card">
  <label>⚡ Швидкі пресети</label>
  <div class="btn-group">
    <button class="btn secondary" onclick="preset('passat')">VW Passat 2020</button>
    <button class="btn secondary" onclick="preset('tesla')">Tesla 2022 ⚡</button>
    <button class="btn secondary" onclick="preset('x5')">BMW X5 2019</button>
    <button class="btn secondary" onclick="preset('audi')">Audi A4 EUR.1</button>
  </div>
</div>
<div class="card">
  <div class="row3">
    <div><label>Тип</label><select id="type"><option value="petrol">Бензин</option><option value="diesel">Дизель</option><option value="hybrid">Гібрид</option><option value="electric">Електро</option></select></div>
    <div><label>Рік</label><input id="year" type="number" value="2021" min="1990" max="2026"></div>
    <div><label>Походження</label><select id="origin"><option value="other">Інша (10%)</option><option value="eu">ЄС EUR.1 (0%)</option></select></div>
  </div>
  <div class="row">
    <div><label>Об'єм (см³)</label><input id="vol" type="number" value="2000"></div>
    <div><label>Батарея (кВт·год)</label><input id="bat" type="number" value="60"></div>
  </div>
  <div class="row3">
    <div><label>Ціна</label><input id="price" type="number" value="15000"></div>
    <div><label>Валюта</label><select id="curr"><option value="eur">EUR €</option><option value="usd">USD $</option></select></div>
    <div><label>Курс €</label><input id="rate" type="number" step="0.01" value="48.99"></div>
  </div>
  <div class="row">
    <div><label>Курс $</label><input id="rateUsd" type="number" step="0.01" value="45.24"></div>
    <div><label>Коеф. віку</label><input id="coef" readonly value="—"></div>
  </div>
</div>
<div class="card result-card">
  <div class="result-label">Разом до сплати</div>
  <div class="result-total" id="total">— ₴</div>
  <div class="result-sub" id="sub">—</div>
</div>
<div class="card"><div class="breakdown" id="bd"></div></div>
<div class="btn-group">
  <button class="btn" onclick="copyRes()">📋 Копіювати для чату</button>
  <button class="btn secondary" onclick="location.reload()">↻ Скинути</button>
</div>
<p class="note">Орієнтовно. Не враховує брокерські послуги та реєстрацію МВС. Курс НБУ та УКТ ЗЕД перевіряйте перед декларацією.</p>
<div class="ad-slot" data-ad-slot="inArticle"></div>
""" + faq(CAR_FAQ) + r"""
<script>
const C={pLow:50,pHigh:100,pThr:3000,dLow:75,dHigh:150,dThr:3500,eKwh:1,hFlat:100,duty:0.10,dutyEu:0,dutyEl:0,vat:0.20,pt1:549120,pt2:965120,pr1:0.03,pr2:0.04,pr3:0.05};
let last=null;
function fmt(n){return Math.round(n).toLocaleString('uk-UA');}
function ageCoef(y){return Math.min(15,Math.max(1,2026-y-1));}
function calc(){
  const type=document.getElementById('type').value;
  const year=+document.getElementById('year').value||2026;
  const origin=document.getElementById('origin').value;
  const vol=+document.getElementById('vol').value||0;
  const bat=+document.getElementById('bat').value||0;
  const price=+document.getElementById('price').value||0;
  const curr=document.getElementById('curr').value;
  const rEur=+document.getElementById('rate').value||48.99;
  const rUsd=+document.getElementById('rateUsd').value||45.24;
  const rate=curr==='eur'?rEur:rUsd;
  const customs=price*rate;
  const coef=ageCoef(year);
  document.getElementById('coef').value=coef;
  let dutyRate=C.duty,excEur=0;
  if(type==='petrol'){dutyRate=origin==='eu'?C.dutyEu:C.duty;excEur=(vol>C.pThr?C.pHigh:C.pLow)*(vol/1000)*coef;}
  else if(type==='diesel'){dutyRate=origin==='eu'?C.dutyEu:C.duty;excEur=(vol>C.dThr?C.dHigh:C.dLow)*(vol/1000)*coef;}
  else if(type==='hybrid'){dutyRate=origin==='eu'?C.dutyEu:C.duty;excEur=C.hFlat;}
  else{dutyRate=C.dutyEl;excEur=C.eKwh*bat;}
  const duty=customs*dutyRate;
  const excise=excEur*rEur;
  const vatBase=customs+duty+excise;
  const vat=vatBase*C.vat;
  let pens=0,pRate=0;
  if(type!=='electric'){
    if(vatBase>C.pt2)pRate=C.pr3; else if(vatBase>C.pt1)pRate=C.pr2; else pRate=C.pr1;
    pens=vatBase*pRate;
  }
  const total=customs+duty+excise+vat+pens;
  const totalEur=total/rEur;
  last={type,year,origin,vol,bat,price,curr,coef,dutyRate,excEur,customs,duty,excise,vat,pens,pRate,total,totalEur};
  const t=document.getElementById('total');
  t.textContent=fmt(total)+' ₴';
  t.classList.remove('flash'); void t.offsetWidth; t.classList.add('flash');
  document.getElementById('sub').textContent='≈ €'+fmt(totalEur);
  document.getElementById('bd').innerHTML=
    '<div class="bd-item"><div class="bd-label">Митна</div><div class="bd-value">'+fmt(customs)+' ₴</div></div>'+
    '<div class="bd-item"><div class="bd-label">Мито '+(dutyRate*100)+'%</div><div class="bd-value">'+fmt(duty)+' ₴</div></div>'+
    '<div class="bd-item"><div class="bd-label">Акциз</div><div class="bd-value">'+fmt(excise)+' ₴</div></div>'+
    '<div class="bd-item"><div class="bd-label">ПДВ 20%</div><div class="bd-value">'+fmt(vat)+' ₴</div></div>'+
    '<div class="bd-item"><div class="bd-label">Пенсійний '+(pRate*100)+'%</div><div class="bd-value">'+fmt(pens)+' ₴</div></div>'+
    '<div class="bd-item"><div class="bd-label">Коеф. віку</div><div class="bd-value">'+coef+'</div></div>';
}
function preset(n){
  const P={passat:{type:'petrol',year:2020,origin:'other',vol:2000,bat:60,price:10000},tesla:{type:'electric',year:2022,origin:'other',vol:2000,bat:75,price:18000},x5:{type:'diesel',year:2019,origin:'other',vol:3000,bat:60,price:25000},audi:{type:'petrol',year:2021,origin:'eu',vol:2000,bat:60,price:14000}}[n];
  if(!P)return;
  document.getElementById('type').value=P.type;document.getElementById('year').value=P.year;
  document.getElementById('origin').value=P.origin;document.getElementById('vol').value=P.vol;
  document.getElementById('bat').value=P.bat;document.getElementById('price').value=P.price;
  document.getElementById('curr').value='eur';calc();
}
function copyRes(){
  if(!last){alert('Немає даних');return;}
  const txt='🚗 Розмитнення '+last.type+' '+last.year+'\nЦіна: '+last.price+' '+last.curr+'\nМито: '+fmt(last.duty)+' ₴\nАкциз: '+fmt(last.excise)+' ₴\nПДВ: '+fmt(last.vat)+' ₴\nПенсійний: '+fmt(last.pens)+' ₴\nРАЗОМ: '+fmt(last.total)+' ₴ (≈€'+fmt(last.totalEur)+')\nkolumb369.github.io/my-factory';
  if(navigator.clipboard)navigator.clipboard.writeText(txt).then(()=>alert('✅ Скопійовано!'));
  else alert(txt);
}
['type','year','origin','vol','bat','price','curr','rate','rateUsd'].forEach(id=>{const el=document.getElementById(id);if(el){el.addEventListener('input',calc);el.addEventListener('change',calc);}});
calc();
</script>
"""

FOP_FAQ = [
    ("Ставки ЄП 2026?", "1 група — 332,80 грн/міс; 2 група — 1 729,40 грн/міс; 3 група — 5% (або 3% з ПДВ)."),
    ("Військовий збір?", "1 і 2 група — 864,70 грн/міс. 3 група — 1% від доходу."),
    ("Мінімальний ЄСВ 2026?", "1 902,34 грн/міс (22% від МЗП 8 647 грн).")
]

FOP_HTML = r"""
<h1>💼 Калькулятор податків ФОП 2026</h1>
<p class="lead">Live-розрахунок ЄП, ВЗ та ЄСВ для 1, 2, 3 групи. Для TikTok-стріму натисни «🎬 Стрім».</p>
<div class="card">
  <label>⚡ Швидкі пресети</label>
  <div class="btn-group">
    <button class="btn secondary" onclick="preset('g1')">1 група</button>
    <button class="btn secondary" onclick="preset('g2')">2 група</button>
    <button class="btn secondary" onclick="preset('g3_50')">3 гр. 50k</button>
    <button class="btn secondary" onclick="preset('g3_100')">3 гр. 100k</button>
    <button class="btn secondary" onclick="preset('g3_200v')">3 гр. 200k ПДВ</button>
  </div>
</div>
<div class="card">
  <div class="row3">
    <div><label>Група</label><select id="group"><option value="1">1 група</option><option value="2">2 група</option><option value="3">3 група</option></select></div>
    <div><label>Дохід/міс (грн)</label><input id="income" type="number" value="100000"></div>
    <div><label>Місяців</label><input id="months" type="number" value="12" min="1" max="12"></div>
  </div>
  <div class="row3">
    <div><label>ПДВ (3 гр.)</label><select id="vat"><option value="no">Ні (5%)</option><option value="yes">Так (3%)</option></select></div>
    <div><label>ЄСВ</label><select id="esv"><option value="pay">Сплачую</option><option value="exempt">Звільнений</option></select></div>
    <div><label>Ліміт</label><input id="limPct" readonly value="—"></div>
  </div>
</div>
<div class="card result-card">
  <div class="result-label">Разом податків</div>
  <div class="result-total" id="total">— ₴</div>
  <div class="result-sub" id="sub">—</div>
</div>
<div class="card"><div class="breakdown" id="bd"></div></div>
<div class="btn-group">
  <button class="btn" onclick="copyRes()">📋 Копіювати для чату</button>
  <button class="btn secondary" onclick="location.reload()">↻ Скинути</button>
</div>
<p class="note">Дані 2026: МЗП 8 647 грн, ПМ 3 328 грн, ЄСВ 1 902,34 грн/міс. Перевіряйте актуальні зміни перед сплатою.</p>
<div class="ad-slot" data-ad-slot="inArticle"></div>
""" + faq(FOP_FAQ) + r"""
<script>
const F={esv:1902.34,g1Ep:332.80,g1Vz:864.70,g1Lim:1444049,g2Ep:1729.40,g2Vz:864.70,g2Lim:7211598,g3Ep5:0.05,g3Ep3:0.03,g3Vz:0.01,g3Lim:10091049};
let last=null;
function fmt(n){return Math.round(n).toLocaleString('uk-UA');}
function calc(){
  const g=document.getElementById('group').value;
  const inc=+document.getElementById('income').value||0;
  const m=+document.getElementById('months').value||12;
  const vat=document.getElementById('vat').value==='yes';
  const ex=document.getElementById('esv').value==='exempt';
  const annual=inc*m;
  let ep=0,vz=0,lim=0;
  if(g==='1'){ep=F.g1Ep*m;vz=F.g1Vz*m;lim=F.g1Lim;}
  else if(g==='2'){ep=F.g2Ep*m;vz=F.g2Vz*m;lim=F.g2Lim;}
  else{const r=vat?F.g3Ep3:F.g3Ep5;ep=annual*r;vz=annual*F.g3Vz;lim=F.g3Lim;}
  const esv=ex?0:F.esv*m;
  const total=ep+vz+esv;
  const excess=Math.max(0,annual-lim);
  const pen=excess*0.15;
  const pct=lim?Math.min(100,(annual/lim)*100):0;
  last={g,inc,m,vat,ex,ep,vz,esv,total,lim,annual,excess,pen,pct};
  const t=document.getElementById('total');
  t.textContent=fmt(total)+' ₴';
  t.classList.remove('flash'); void t.offsetWidth; t.classList.add('flash');
  document.getElementById('sub').textContent='≈ '+fmt(total/m)+' ₴/міс | дохід '+fmt(annual)+' ₴';
  document.getElementById('limPct').value=pct.toFixed(1)+'%';
  let html='<div class="bd-item"><div class="bd-label">ЄП</div><div class="bd-value">'+fmt(ep)+' ₴</div></div>'+
    '<div class="bd-item"><div class="bd-label">Військ. збір</div><div class="bd-value">'+fmt(vz)+' ₴</div></div>'+
    '<div class="bd-item"><div class="bd-label">ЄСВ'+(ex?' (звільн.)':'')+'</div><div class="bd-value">'+fmt(esv)+' ₴</div></div>'+
    '<div class="bd-item"><div class="bd-label">Ліміт ('+pct.toFixed(0)+'%)</div><div class="bd-value">'+fmt(lim)+' ₴</div></div>';
  if(excess>0){
    html+='<div class="bd-item" style="border-color:#ef4444"><div class="bd-label" style="color:#fca5a5">Перевищення</div><div class="bd-value" style="color:#fca5a5">'+fmt(excess)+' ₴</div></div>';
    html+='<div class="bd-item" style="border-color:#ef4444"><div class="bd-label" style="color:#fca5a5">Штраф 15%</div><div class="bd-value" style="color:#fca5a5">'+fmt(pen)+' ₴</div></div>';
  }
  document.getElementById('bd').innerHTML=html;
}
function preset(n){
  const P={g1:{g:'1',inc:0,m:12,vat:'no'},g2:{g:'2',inc:0,m:12,vat:'no'},g3_50:{g:'3',inc:50000,m:12,vat:'no'},g3_100:{g:'3',inc:100000,m:12,vat:'no'},g3_200v:{g:'3',inc:200000,m:12,vat:'yes'}}[n];
  if(!P)return;
  document.getElementById('group').value=P.g;document.getElementById('income').value=P.inc;
  document.getElementById('months').value=P.m;document.getElementById('vat').value=P.vat;
  document.getElementById('esv').value='pay';calc();
}
function copyRes(){
  if(!last){alert('Немає даних');return;}
  const txt='💼 ФОП '+last.g+' група\nДохід: '+fmt(last.inc)+' ₴ × '+last.m+' міс\nЄП: '+fmt(last.ep)+' ₴\nВЗ: '+fmt(last.vz)+' ₴\nЄСВ: '+fmt(last.esv)+' ₴\nРАЗОМ: '+fmt(last.total)+' ₴\nkolumb369.github.io/my-factory';
  if(navigator.clipboard)navigator.clipboard.writeText(txt).then(()=>alert('✅ Скопійовано!'));
  else alert(txt);
}
['group','income','months','vat','esv'].forEach(id=>{const el=document.getElementById(id);if(el){el.addEventListener('input',calc);el.addEventListener('change',calc);}});
calc();
</script>
"""

tools = [
    ("car-customs-2026", "Калькулятор розмитнення авто 2026", "Live-розрахунок мита, акцизу, ПДВ та пенсійного збору 2026. Режим стріму, пресети, копіювання в чат.", CAR_HTML),
    ("fop-tax-2026", "Калькулятор податків ФОП 2026", "Live-розрахунок ЄП, ВЗ та ЄСВ для 1, 2, 3 групи. Режим стріму, пресети, ліміти та штрафи.", FOP_HTML)
]

for slug, title, desc, body in tools:
    d = os.path.join(TOOLS, slug)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(shell(title, desc, body))
    json.dump({"slug":slug,"title":title,"desc":desc,"category":"accounting","date":datetime.date.today().isoformat(),"status":"ok"},
              open(os.path.join(d, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

all_meta = []
for s in sorted(os.listdir(TOOLS)):
    mp = os.path.join(TOOLS, s, "meta.json")
    if os.path.exists(mp):
        all_meta.append(json.load(open(mp, encoding="utf-8")))

cards = ''.join(
    '<div class="tool-card"><div><h3>'+t["title"]+'</h3><p>'+t["desc"]+'</p></div><a class="btn" href="tools/'+t["slug"]+'/index.html">Відкрити →</a></div>'
    for t in all_meta
)
home_body = '<h1>Корисні браузерні інструменти</h1><p class="lead">Безкоштовні інструменти для бухгалтерів, підприємців та авто. Дані не покидають пристрій.</p><div class="grid">' + cards + '</div>'
open(os.path.join(PUB, "index.html"), "w", encoding="utf-8").write(shell("Головна", "Безкоштовні онлайн-інструменти 2026.", home_body))

data = {"updated": datetime.datetime.now().isoformat(timespec="seconds"), "total_tools": len(all_meta), "tools": all_meta, "earnings": {"adsense_usd": 0.0, "affiliate_usd": 0.0, "total_usd": 0.0, "note": "Оновлюй вручну"}}
json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

urls = [f"<url><loc>{BASE_URL}/</loc></url>", f"<url><loc>{BASE_URL}/dashboard.html</loc></url>"] + [f"<url><loc>{BASE_URL}/tools/{t['slug']}/</loc></url>" for t in all_meta]
open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(urls) + "</urlset>")

print("✅ Веб-калькулятори створено! Всього інструментів:", len(all_meta))
