import os, re, time, json, threading, subprocess
from datetime import datetime
from flask import Flask, jsonify, request

try:
    from TikTokLive import TikTokLiveClient
    from TikTokLive.events import CommentEvent, ConnectEvent, DisconnectEvent, GiftEvent
    HAS_TT = True
except Exception as e:
    print("TikTokLive не установлен:", e)
    HAS_TT = False

TIKTOK_USERNAME = os.environ.get("TT_USER", "твій_нік_без_@")
TRIGGER_GIFTS = ["Rose", "TikTok", "Ice Cream", "GG", "Hand Hearts"]
GIFT_VERIFY_WINDOW = 300
PROCESS_ALL = os.environ.get("PROCESS_ALL", "1") == "1"
SPEAK = os.environ.get("SPEAK", "0") == "1"
PORT = int(os.environ.get("PORT", "8080"))

state = {"connected": False, "verified_users": {}, "results": [], "current": None}
state_lock = threading.Lock()

# ---------- ПАРСЕР ----------
def parse_number(s):
    s = s.lower().replace(' ', '').replace(',', '.')
    mult = 1
    if s.endswith('k') or s.endswith('к') or s.endswith('тис'):
        mult = 1000
        s = re.sub(r'(k|к|тис)$', '', s)
    try:
        return float(s) * mult
    except:
        return 0

def parse_request(text):
    t = text.lower().strip()
    # --- ФОП ---
    if re.search(r'\b(фоп|fop)\b', t):
        g = re.search(r'(?:фоп|fop)\s*([123])', t)
        if not g: return None
        income = 0
        rest = re.sub(r'(?:фоп|fop)\s*[123]', '', t)
        m = re.search(r'(\d[\d\s.,]*(?:k|к|тис|тыс)?)', rest)
        if m:
            income = parse_number(m.group(1))
        return {"kind": "fop", "group": g.group(1), "income": income, "months": 12, "vat": ("пдв" in t or "vat" in t)}
    # --- АВТО ---
    car_type = None
    if re.search(r'бензин|petrol|gas|passat|пассат|audi|ауді|vw|фольц|toyota|тойота|skoda|шкода|bmw|бмв|mercedes|мерс', t):
        car_type = "petrol"
    if re.search(r'дизел|diesel|touareg|туарег|x5|х5|q7|ку7|sprinter|спринтер', t):
        car_type = "diesel"
    if re.search(r'гібрид|гибрид|hybrid|prius|пріус|rav4', t):
        car_type = "hybrid"
    if re.search(r'електро|электро|electric|tesla|тесла|leaf|zoe|byd|id\.?3|id\.?4|ніссан|nissan', t):
        car_type = "electric"
    if not car_type: return None

    ym = re.search(r'\b(19[89]\d|20[0-2]\d)\b', t)
    year = int(ym.group(1)) if ym else 2020

    volume = None; battery = None
    vm = re.search(r'(\d+[.,]\d+)\s*(л|l|литр)', t)
    if vm:
        volume = float(vm.group(1).replace(',', '.')) * 1000
    else:
        vm2 = re.search(r'\b(\d\.\d|\d{3,4})\b', t)
        if vm2:
            v = float(vm2.group(1).replace(',', '.'))
            if v < 10: volume = v * 1000
            elif v > 500: volume = v

    bm = re.search(r'(\d+(?:[.,]\d+)?)\s*(квт|kwh|kw)', t)
    if bm: battery = float(bm.group(1).replace(',', '.'))

    price = 0; currency = "eur"
    pm = re.search(r'(\d[\d\s.,]*(?:k|к|тис|тыс)?)\s*(€|eur|евро|у\.?е|usd|\$|долл|бакс)', t)
    if pm:
        price = parse_number(pm.group(1))
        if any(x in pm.group(2).lower() for x in ['$', 'usd', 'долл', 'бакс']): currency = "usd"
    else:
        nums = re.findall(r'\b(\d[\d\s.,]*(?:k|к|тис)?)\b', t)
        cand = []
        for n in nums:
            val = parse_number(n)
            if val >= 1000: cand.append(val)
        if cand: price = cand[-1]
    if price == 0: return None
    origin = "eu" if ("eur.1" in t or "єс" in t or " eu" in t) else "other"
    return {"kind": "car", "type": car_type, "year": year, "volume": volume or 2000,
            "battery": battery or 60, "price": price, "currency": currency, "origin": origin}

# ---------- РОЗРАХУНКИ ----------
def calc_car(r):
    C = {"pLow": 50, "pHigh": 100, "pThr": 3000,
         "dLow": 75, "dHigh": 150, "dThr": 3500,
         "eKwh": 1, "hFlat": 100,
         "duty": 0.10, "dutyEu": 0.0, "dutyEl": 0.0, "vat": 0.20,
         "pt1": 549120, "pt2": 965120,
         "pr1": 0.03, "pr2": 0.04, "pr3": 0.05,
         "rEur": 48.99, "rUsd": 45.24}
    coef = min(15, max(1, 2026 - r["year"] - 1))
    rate = C["rEur"] if r["currency"] == "eur" else C["rUsd"]
    customs = r["price"] * rate
    if r["type"] == "petrol":
        dutyRate = C["dutyEu"] if r["origin"] == "eu" else C["duty"]
        base = C["pHigh"] if (r["volume"] or 0) > C["pThr"] else C["pLow"]
        excEur = base * ((r["volume"] or 2000) / 1000) * coef
        excNote = f"{base} € × {r['volume']/1000:.1f} л × коеф.{coef}"
    elif r["type"] == "diesel":
        dutyRate = C["dutyEu"] if r["origin"] == "eu" else C["duty"]
        base = C["dHigh"] if (r["volume"] or 0) > C["dThr"] else C["dLow"]
        excEur = base * ((r["volume"] or 2000) / 1000) * coef
        excNote = f"{base} € × {r['volume']/1000:.1f} л × коеф.{coef}"
    elif r["type"] == "hybrid":
        dutyRate = C["dutyEu"] if r["origin"] == "eu" else C["duty"]
        excEur = C["hFlat"]
        excNote = f"фіксовано 100 €"
    else:
        dutyRate = C["dutyEl"]
        excEur = C["eKwh"] * (r["battery"] or 60)
        excNote = f"1 € × {r['battery']} кВт·год"
    duty = customs * dutyRate
    excise = excEur * C["rEur"]
    vatBase = customs + duty + excise
    vat = vatBase * C["vat"]
    pens = 0; pRate = 0
    if r["type"] != "electric":
        if vatBase > C["pt2"]: pRate = C["pr3"]
        elif vatBase > C["pt1"]: pRate = C["pr2"]
        else: pRate = C["pr1"]
        pens = vatBase * pRate
    total = customs + duty + excise + vat + pens
    return {"total": round(total), "total_eur": round(total / C["rEur"]), "total_usd": round(total / C["rUsd"]),
            "customs": round(customs), "duty": round(duty), "excise": round(excise),
            "vat": round(vat), "pension": round(pens),
            "pRate": int(pRate*100), "dutyRate": int(dutyRate*100), "coef": coef,
            "excEur": round(excEur), "excNote": excNote, "rate": rate}

def calc_fop(r):
    F = {"esv": 1902.34, "g1Ep": 332.80, "g1Vz": 864.70, "g1Lim": 1444049,
         "g2Ep": 1729.40, "g2Vz": 864.70, "g2Lim": 7211598,
         "g3Ep5": 0.05, "g3Ep3": 0.03, "g3Vz": 0.01, "g3Lim": 10091049}
    g = r["group"]; m = r["months"]; inc = r["income"]; annual = inc * m
    if g == "1": ep = F["g1Ep"]*m; vz = F["g1Vz"]*m; lim = F["g1Lim"]; epNote = "332,80 ₴/міс"
    elif g == "2": ep = F["g2Ep"]*m; vz = F["g2Vz"]*m; lim = F["g2Lim"]; epNote = "1 729,40 ₴/міс"
    else:
        rate = F["g3Ep3"] if r["vat"] else F["g3Ep5"]
        ep = annual * rate; vz = annual * F["g3Vz"]; lim = F["g3Lim"]
        epNote = f"{int(rate*100)}% від доходу"
    esv = F["esv"] * m
    total = ep + vz + esv
    excess = max(0, annual - lim)
    return {"total": round(total), "ep": round(ep), "vz": round(vz), "esv": round(esv),
            "monthly": round(total / m), "limit": lim, "excess": round(excess),
            "penalty": round(excess * 0.15), "group": g, "income": inc, "months": m,
            "annual": annual, "epNote": epNote, "limitPct": round((annual/lim)*100, 1) if lim else 0}

def fmt(n): return f"{round(n):,}".replace(",", " ")

def process_comment(username, text, verified=False):
    req = parse_request(text)
    if not req: return None
    if req["kind"] == "car":
        c = calc_car(req)
        title = f"🚗 { {'petrol':'Бензин','diesel':'Дизель','hybrid':'Гібрид','electric':'Електро'}[c and req['type']] } {req['year']}"
        result = {"kind": "car", "user": username, "input": text, "verified": verified,
                  "req": req, "calc": c, "ts": datetime.now().isoformat(),
                  "title": title, "total_str": fmt(c["total"]) + " ₴", "total_num": c["total"],
                  "subtitle": f"≈ €{fmt(c['total_eur'])} | ≈ ${fmt(c['total_usd'])} | @{username}"}
    else:
        c = calc_fop(req)
        title = f"💼 ФОП {c['group']} група"
        result = {"kind": "fop", "user": username, "input": text, "verified": verified,
                  "req": req, "calc": c, "ts": datetime.now().isoformat(),
                  "title": title, "total_str": fmt(c["total"]) + " ₴", "total_num": c["total"],
                  "subtitle": f"≈ {fmt(c['monthly'])} ₴/міс | дохід {fmt(c['annual'])} ₴/рік | @{username}"}
    with state_lock:
        state["current"] = result
        state["results"].insert(0, result)
        state["results"] = state["results"][:20]
    if SPEAK:
        try: subprocess.Popen(["termux-tts-speak", f"Разом {fmt(c['total'])} гривень"])
        except Exception: pass
    return result

# ---------- TIKTOK ----------
def start_tiktok():
    if not HAS_TT: print("TikTokLive не установлен"); return
    if not TIKTOK_USERNAME or TIKTOK_USERNAME == "твій_нік_без_@":
        print("⚠ Укажи TT_USER=твій_нік_без_@"); return
    client = TikTokLiveClient(unique_id=TIKTOK_USERNAME)
    @client.on(ConnectEvent)
    async def on_conn(e):
        state["connected"] = True; print(f"✅ LIVE @{TIKTOK_USERNAME}")
    @client.on(DisconnectEvent)
    async def on_disc(e):
        state["connected"] = False; print("❌ Офлайн")
    @client.on(GiftEvent)
    async def on_gift(e):
        try:
            gname = getattr(e.gift, "name", None) or "gift"
            if gname in TRIGGER_GIFTS:
                state["verified_users"][e.user.unique_id.lower()] = time.time()
                print(f"🎁 @{e.user.unique_id} → {gname}")
        except Exception:
            pass
    @client.on(CommentEvent)
    async def on_comment(e):
        user = e.user.unique_id.lower(); text = e.comment
        print(f"💬 @{user}: {text}")
        verified = user in state["verified_users"] and (time.time() - state["verified_users"][user] < GIFT_VERIFY_WINDOW)
        if PROCESS_ALL or verified:
            res = process_comment(user, text, verified)
            if res: print(f"  → {res['total_str']} {'✔' if verified else '•'}")
    print(f"🔌 Подключение к @{TIKTOK_USERNAME}...")
    client.run()

# ---------- ПОВНИЙ ВІЗУАЛ ДОДАТКА (Flask + UI) ----------
app = Flask(__name__)

OVERLAY = r"""<!DOCTYPE html>
<html lang="uk"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Live App · Калькулятор 2026</title>
<style>
:root{
  --bg:#070b14; --panel:#0f172a; --panel2:#162238; --border:#24344d;
  --text:#f1f5f9; --muted:#94a3b8; --accent:#38bdf8; --green:#22c55e; --amber:#f59e0b; --red:#ef4444;
}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;background:radial-gradient(1200px 600px at 50% -10%,#172554 0%,var(--bg) 65%);color:var(--text);min-height:100vh;padding:16px}
.app{max-width:1180px;margin:0 auto;display:flex;flex-direction:column;gap:14px}
.topbar{display:flex;justify-content:space-between;align-items:center;background:rgba(15,23,42,.85);border:1px solid var(--border);border-radius:16px;padding:12px 18px;backdrop-filter:blur(8px)}
.brand{display:flex;align-items:center;gap:12px;font-weight:800;font-size:1.15rem}
.brand-icon{width:36px;height:36px;border-radius:10px;background:linear-gradient(135deg,#2563eb,#38bdf8);display:flex;align-items:center;justify-content:center;font-size:1.2rem}
.live-pill{display:inline-flex;align-items:center;gap:7px;padding:6px 12px;border-radius:999px;font-size:.82rem;font-weight:700;background:#1e293b;color:#94a3b8;border:1px solid var(--border)}
.live-pill.on{background:#052e16;color:#86efac;border-color:#166534}
.dot{width:8px;height:8px;border-radius:50%;background:#64748b}
.live-pill.on .dot{background:#22c55e;box-shadow:0 0 10px #22c55e;animation:pulse 1.4s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.4}}

/* Comment banner */
.comment-banner{display:none;align-items:center;gap:14px;background:linear-gradient(90deg,#0c4a6e,#1e3a8a);border:1px solid #38bdf8;border-radius:14px;padding:12px 16px;animation:pop .3s ease-out}
.comment-banner.show{display:flex}
.comment-banner.verified{background:linear-gradient(90deg,#14532d,#1e3a8a);border-color:#22c55e}
.cb-avatar{width:40px;height:40px;border-radius:50%;background:#0284c7;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:1.1rem;flex-shrink:0}
.cb-text{font-size:1.05rem;font-weight:600}
.cb-user{color:#7dd3fc;font-weight:800}
.cb-badge{background:#22c55e;color:#052e16;padding:3px 9px;border-radius:999px;font-size:.75rem;font-weight:900;margin-left:8px}

/* Main grid */
.grid-main{display:grid;grid-template-columns:1fr 1.25fr;gap:14px}
@media(max-width:900px){.grid-main{grid-template-columns:1fr}}

.card{background:rgba(15,23,42,.9);border:1px solid var(--border);border-radius:16px;padding:16px;box-shadow:0 12px 30px -15px rgba(0,0,0,.7)}
.card-title{font-size:.82rem;text-transform:uppercase;letter-spacing:1px;color:var(--muted);font-weight:700;margin-bottom:12px;display:flex;justify-content:space-between;align-items:center}

/* Inputs grid inside app */
.inputs-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.inp-box{background:#0b1322;border:1px solid var(--border);border-radius:12px;padding:10px 12px;transition:border-color .25s}
.inp-box.highlight{border-color:var(--accent);box-shadow:0 0 0 2px rgba(56,189,248,.2)}
.inp-label{font-size:.72rem;color:var(--muted);text-transform:uppercase;letter-spacing:.4px}
.inp-val{font-size:1.15rem;font-weight:800;margin-top:3px;font-variant-numeric:tabular-nums}
.inp-val.accent{color:#38bdf8}
.inp-val.green{color:#4ade80}

/* Calculation steps / receipt */
.steps{display:flex;flex-direction:column;gap:8px}
.step-row{display:flex;justify-content:space-between;align-items:center;gap:10px;background:#0b1322;border:1px solid var(--border);border-radius:12px;padding:11px 14px;opacity:0;transform:translateX(-12px);transition:all .32s ease}
.step-row.show{opacity:1;transform:translateX(0)}
.step-row.total-row{border-color:#22c55e;background:linear-gradient(90deg,#052e16,#0f172a)}
.step-left{display:flex;flex-direction:column}
.step-name{font-weight:700;font-size:.98rem}
.step-note{font-size:.75rem;color:var(--muted);margin-top:2px}
.step-val{font-weight:800;font-size:1.1rem;font-variant-numeric:tabular-nums;white-space:nowrap}
.step-val.green{color:#4ade80;font-size:1.3rem}
.step-val.red{color:#f87171}

/* Grand total hero */
.hero-total{background:linear-gradient(135deg,#1d4ed8 0%,#0f172a 65%,#14532d 100%);border:2px solid #38bdf8;border-radius:18px;padding:20px;text-align:center;box-shadow:0 0 40px -10px rgba(56,189,248,.45)}
.hero-label{font-size:.85rem;text-transform:uppercase;letter-spacing:2px;color:#bae6fd;font-weight:800}
.hero-num{font-size:3.8rem;font-weight:900;line-height:1.05;letter-spacing:-2px;margin-top:6px;background:linear-gradient(180deg,#fff 20%,#38bdf8 100%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;font-variant-numeric:tabular-nums}
.hero-sub{font-size:1.05rem;color:#cbd5e1;margin-top:6px;font-weight:600}
@media(max-width:600px){.hero-num{font-size:2.6rem}.inputs-grid{grid-template-columns:1fr}}

/* Queue footer */
.queue{background:rgba(15,23,42,.85);border:1px solid var(--border);border-radius:14px;padding:10px 14px;font-size:.85rem;color:var(--muted)}
.queue b{color:#e2e8f0}
.empty-state{text-align:center;padding:40px 16px;color:#64748b}
.empty-state h2{color:#94a3b8;margin-bottom:8px;font-size:1.4rem}
.empty-state code{background:#1e293b;color:#38bdf8;padding:3px 8px;border-radius:6px;font-size:.95rem}
</style></head><body>
<div class="app">
  <div class="topbar">
    <div class="brand">
      <div class="brand-icon">🧮</div>
      <div>
        <div>LiveCalc 2026 · Розмитнення & ФОП</div>
        <div style="font-size:.75rem;color:var(--muted);font-weight:500">Автоматичний розрахунок з коментарів TikTok</div>
      </div>
    </div>
    <div class="live-pill" id="livePill"><span class="dot"></span><span id="liveText">Офлайн</span></div>
  </div>

  <div class="comment-banner" id="commentBanner">
    <div class="cb-avatar" id="cbAvatar">?</div>
    <div style="flex:1">
      <div class="cb-text"><span class="cb-user" id="cbUser">@user</span>: «<span id="cbInput"></span>» <span id="cbBadge" class="cb-badge" style="display:none">🌹 ПОДАРУНОК</span></div>
    </div>
  </div>

  <div id="appContent">
    <div class="card empty-state">
      <h2>Очікую коментар з TikTok...</h2>
      <p>Напиши в чат: <code>Passat 2020 2.0 10к€</code> або <code>ФОП 3 100к</code></p>
    </div>
  </div>

  <div class="queue" id="queue">Історія останніх розрахунків з’явиться тут.</div>
</div>

<script>
let lastTs = null;
let animFrames = [];

function fmt(n){ return Math.round(n).toLocaleString('uk-UA').replace(/,/g,' '); }

function animateNum(el, target, duration, suffix){
  const start = performance.now();
  function step(now){
    const t = Math.min(1, (now - start) / duration);
    const eased = 1 - Math.pow(1 - t, 3);
    el.textContent = fmt(target * eased) + (suffix || ' ₴');
    if(t < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

async function poll(){
  try{
    const d = await (await fetch('/api/state')).json();
    const pill = document.getElementById('livePill');
    const txt = document.getElementById('liveText');
    if(d.connected){ pill.classList.add('on'); txt.textContent = 'LIVE'; }
    else { pill.classList.remove('on'); txt.textContent = 'Офлайн'; }

    if(d.current && d.current.ts !== lastTs){
      lastTs = d.current.ts;
      renderApp(d.current);
    }
    if(d.results && d.results.length){
      document.getElementById('queue').innerHTML = '<b>Останні розрахунки:</b><br>' +
        d.results.slice(0,4).map(r =>
          `• ${r.title} — <b>${r.total_str}</b> (@${r.user})`
        ).join('<br>');
    }
  }catch(e){}
  setTimeout(poll, 500);
}

function renderApp(c){
  // 1. Comment banner
  const banner = document.getElementById('commentBanner');
  banner.classList.add('show');
  banner.classList.toggle('verified', !!c.verified);
  document.getElementById('cbAvatar').textContent = (c.user[0] || '?').toUpperCase();
  document.getElementById('cbUser').textContent = '@' + c.user;
  document.getElementById('cbInput').textContent = c.input;
  document.getElementById('cbBadge').style.display = c.verified ? 'inline-block' : 'none';

  const root = document.getElementById('appContent');

  if(c.kind === 'car'){
    const q = c.req, r = c.calc;
    const typeNames = {petrol:'Бензин', diesel:'Дизель', hybrid:'Гібрид', electric:'Електро'};
    const typeIcons = {petrol:'⛽', diesel:'🛢️', hybrid:'🔋⛽', electric:'⚡'};
    root.innerHTML = `
      <div class="grid-main">
        <div class="card">
          <div class="card-title"><span>📋 Вхідні дані авто</span><span>${typeIcons[q.type]} ${typeNames[q.type]}</span></div>
          <div class="inputs-grid" id="inputsGrid">
            <div class="inp-box"><div class="inp-label">Тип двигуна</div><div class="inp-val accent">${typeNames[q.type]}</div></div>
            <div class="inp-box"><div class="inp-label">Рік випуску</div><div class="inp-val">${q.year}</div></div>
            <div class="inp-box"><div class="inp-label">Коефіцієнт віку</div><div class="inp-val">${r.coef}×</div></div>
            <div class="inp-box"><div class="inp-label">${q.type==='electric'?'Батарея':'Об’єм двигуна'}</div><div class="inp-val">${q.type==='electric' ? q.battery+' кВт·год' : q.volume+' см³'}</div></div>
            <div class="inp-box"><div class="inp-label">Вартість авто</div><div class="inp-val green">${fmt(q.price)} ${q.currency==='eur'?'€':'$'}</div></div>
            <div class="inp-box"><div class="inp-label">Курс НБУ</div><div class="inp-val">${r.rate.toFixed(2)} ₴</div></div>
            <div class="inp-box"><div class="inp-label">Походження / Мито</div><div class="inp-val">${q.origin==='eu'?'ЄС EUR.1 (0%)':'Стандарт (10%)'}</div></div>
            <div class="inp-box"><div class="inp-label">Митна вартість</div><div class="inp-val accent">${fmt(r.customs)} ₴</div></div>
          </div>
        </div>

        <div class="card">
          <div class="card-title"><span>🧾 Повний розрахунок платежів</span></div>
          <div class="steps" id="stepsBox">
            <div class="step-row"><div class="step-left"><span class="step-name">1. Митна вартість</span><span class="step-note">${fmt(q.price)} ${q.currency==='eur'?'€':'$'} × ${r.rate.toFixed(2)} ₴</span></div><span class="step-val" data-target="${r.customs}">0 ₴</span></div>
            <div class="step-row"><div class="step-left"><span class="step-name">2. Ввізне мито (${r.dutyRate}%)</span><span class="step-note">${q.origin==='eu'?'Пільгова ставка 0% (EUR.1)':'Стандартна ставка 10%'}</span></div><span class="step-val" data-target="${r.duty}">0 ₴</span></div>
            <div class="step-row"><div class="step-left"><span class="step-name">3. Акцизний податок</span><span class="step-note">${r.excNote} = ${r.excEur} €</span></div><span class="step-val" data-target="${r.excise}">0 ₴</span></div>
            <div class="step-row"><div class="step-left"><span class="step-name">4. ПДВ (20%)</span><span class="step-note">20% × (митна + мито + акциз)</span></div><span class="step-val" data-target="${r.vat}">0 ₴</span></div>
            <div class="step-row"><div class="step-left"><span class="step-name">5. Пенсійний збір (${r.pRate}%)</span><span class="step-note">${q.type==='electric'?'Електромобілі звільнені (0%)':'База: митна + мито + акциз'}</span></div><span class="step-val" data-target="${r.pension}">0 ₴</span></div>
            <div class="step-row total-row"><div class="step-left"><span class="step-name">РАЗОМ ДО СПЛАТИ</span><span class="step-note">Митниця + Пенсійний фонд</span></div><span class="step-val green" data-target="${r.total}" data-total="1">0 ₴</span></div>
          </div>
        </div>
      </div>

      <div class="hero-total" style="margin-top:14px">
        <div class="hero-label">💰 Загальна сума до сплати</div>
        <div class="hero-num" id="heroNum">0 ₴</div>
        <div class="hero-sub">≈ €${fmt(r.total_eur)} · ≈ $${fmt(r.total_usd)} · ${typeNames[q.type]} ${q.year}</div>
      </div>
    `;
    animateCarSteps(r.total);
  } else {
    const q = c.req, r = c.calc;
    root.innerHTML = `
      <div class="grid-main">
        <div class="card">
          <div class="card-title"><span>📋 Параметри ФОП</span><span>Група ${r.group}</span></div>
          <div class="inputs-grid">
            <div class="inp-box"><div class="inp-label">Група ФОП</div><div class="inp-val accent">${r.group} група</div></div>
            <div class="inp-box"><div class="inp-label">Дохід на місяць</div><div class="inp-val green">${fmt(r.income)} ₴</div></div>
            <div class="inp-box"><div class="inp-label">Період</div><div class="inp-val">${r.months} міс.</div></div>
            <div class="inp-box"><div class="inp-label">Річний дохід</div><div class="inp-val">${fmt(r.annual)} ₴</div></div>
            <div class="inp-box"><div class="inp-label">ПДВ</div><div class="inp-val">${q.vat ? 'Так (3%)' : 'Ні (5%)'}</div></div>
            <div class="inp-box"><div class="inp-label">Використання ліміту</div><div class="inp-val ${r.limitPct>90?'red':'accent'}">${r.limitPct}%</div></div>
            <div class="inp-box"><div class="inp-label">Ліміт групи</div><div class="inp-val">${fmt(r.limit)} ₴</div></div>
            <div class="inp-box"><div class="inp-label">МЗП / ПМ 2026</div><div class="inp-val">8 647 / 3 328 ₴</div></div>
          </div>
        </div>

        <div class="card">
          <div class="card-title"><span>🧾 Повний розрахунок податків</span></div>
          <div class="steps" id="stepsBox">
            <div class="step-row"><div class="step-left"><span class="step-name">1. Єдиний податок (ЄП)</span><span class="step-note">${r.epNote}</span></div><span class="step-val" data-target="${r.ep}">0 ₴</span></div>
            <div class="step-row"><div class="step-left"><span class="step-name">2. Військовий збір (ВЗ)</span><span class="step-note">${r.group==='3' ? '1% від доходу' : '864,70 ₴/міс'}</span></div><span class="step-val" data-target="${r.vz}">0 ₴</span></div>
            <div class="step-row"><div class="step-left"><span class="step-name">3. ЄСВ</span><span class="step-note">1 902,34 ₴ × ${r.months} міс.</span></div><span class="step-val" data-target="${r.esv}">0 ₴</span></div>
            ${r.excess > 0 ? `<div class="step-row"><div class="step-left"><span class="step-name">⚠ Перевищення ліміту</span><span class="step-note">Штраф 15% на суму понад ліміт</span></div><span class="step-val red" data-target="${r.penalty}">0 ₴</span></div>` : ''}
            <div class="step-row total-row"><div class="step-left"><span class="step-name">РАЗОМ ПОДАТКІВ</span><span class="step-note">ЄП + ВЗ + ЄСВ за ${r.months} міс.</span></div><span class="step-val green" data-target="${r.total}" data-total="1">0 ₴</span></div>
          </div>
        </div>
      </div>

      <div class="hero-total" style="margin-top:14px">
        <div class="hero-label">💰 Загальна сума податків до сплати</div>
        <div class="hero-num" id="heroNum">0 ₴</div>
        <div class="hero-sub">≈ ${fmt(r.monthly)} ₴/міс · ФОП ${r.group} група · дохід ${fmt(r.annual)} ₴/рік</div>
      </div>
    `;
    animateSteps(r.total);
  }
}

function animateSteps(grandTotal){
  const rows = document.querySelectorAll('#stepsBox .step-row');
  rows.forEach((row, idx) => {
    setTimeout(() => {
      row.classList.add('show');
      const valEl = row.querySelector('.step-val');
      const target = parseFloat(valEl.getAttribute('data-target')) || 0;
      const isTotal = valEl.getAttribute('data-total') === '1';
      animateNum(valEl, target, 650, ' ₴');
      if(isTotal){
        const hero = document.getElementById('heroNum');
        if(hero) animateNum(hero, grandTotal, 1100, ' ₴');
      }
    }, 250 + idx * 320);
  });
}

poll();
</script></body></html>"""

@app.route("/")
def index(): return OVERLAY

@app.route("/api/state")
def api_state():
    with state_lock:
        return jsonify({"connected": state["connected"], "current": state["current"],
                        "results": state["results"][:20]})

@app.route("/api/mock", methods=["POST"])
def api_mock():
    data = request.get_json() or {}
    text = data.get("text", "")
    user = data.get("user", "test")
    r = process_comment(user, text, verified=data.get("verified", False))
    return jsonify({"ok": bool(r), "result": r})

if __name__ == "__main__":
    threading.Thread(target=start_tiktok, daemon=True).start()
    print(f"🌐 Повний додаток доступний за адресою: http://localhost:{PORT}/")
    app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)
