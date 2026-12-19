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
GIFT_VERIFY_WINDOW = 180
PROCESS_ALL = os.environ.get("PROCESS_ALL", "1") == "1"
SPEAK = os.environ.get("SPEAK", "0") == "1"
PORT = int(os.environ.get("PORT", "8080"))

state = {"connected": False, "verified_users": {}, "results": [], "current": None}
state_lock = threading.Lock()

def parse_request(text):
    t = text.lower().strip()
    if re.search(r'\b(фоп|fop)\b', t):
        g = re.search(r'(?:фоп|fop)\s*([123])', t)
        if not g: return None
        income = 0
        m = re.search(r'(\d[\d\s]*(?:[.,]\d+)?)\s*(k|к|тис|тыс)?', t.replace(g.group(0), ''))
        if m:
            try:
                income = float(re.sub(r'[^\d.,]', '', m.group(1)).replace(',', '.'))
                if m.group(2): income *= 1000
            except: pass
        return {"kind": "fop", "group": g.group(1), "income": income, "months": 12, "vat": "пдв" in t}
    car_type = None
    if re.search(r'бензин|petrol|gas', t): car_type = "petrol"
    elif re.search(r'дизел|diesel', t): car_type = "diesel"
    elif re.search(r'гібрид|гибрид|hybrid', t): car_type = "hybrid"
    elif re.search(r'електро|электро|electric|tesla|тесла|leaf|zoe|byd', t): car_type = "electric"
    if not car_type: return None
    ym = re.search(r'\b(19[89]\d|20[0-2]\d)\b', t)
    year = int(ym.group(1)) if ym else 2020
    volume = None; battery = None
    vm = re.search(r'(\d+[.,]\d+)\s*(л|l|литр)', t)
    if vm: volume = float(vm.group(1).replace(',', '.')) * 1000
    else:
        vm2 = re.search(r'\b(\d{3,4})\s*(cc|см3|cm3)\b', t)
        if vm2: volume = float(vm2.group(1))
    bm = re.search(r'(\d+(?:[.,]\d+)?)\s*(квт|kwh|kw)', t)
    if bm: battery = float(bm.group(1).replace(',', '.'))
    pm = re.search(r'(\d[\d\s]*(?:[.,]\d+)?)\s*(€|eur|евро|у\.?е|usd|\$|долл)', t)
    currency = "eur"; price = 0
    if pm:
        price = float(re.sub(r'[^\d.,]', '', pm.group(1)).replace(',', '.').replace(' ', ''))
        if any(x in pm.group(2).lower() for x in ['$', 'usd', 'долл']): currency = "usd"
    else:
        nums = re.findall(r'\b\d{4,}\b', t)
        if nums: price = float(nums[-1])
    if price == 0: return None
    return {"kind": "car", "type": car_type, "year": year, "volume": volume, "battery": battery,
            "price": price, "currency": currency,
            "origin": "eu" if ("eur.1" in t or "єс" in t or " eu" in t) else "other"}

def calc_car(r):
    C = {"excisePetrolLow": 50, "excisePetrolHigh": 100, "petrolThreshold": 3000,
         "exciseDieselLow": 75, "exciseDieselHigh": 150, "dieselThreshold": 3500,
         "exciseElectricPerKwh": 1, "exciseHybridFlat": 100,
         "dutyDefault": 0.10, "dutyEu": 0.0, "dutyElectric": 0.0, "vat": 0.20,
         "pensionT1": 549120, "pensionT2": 965120,
         "pensionR1": 0.03, "pensionR2": 0.04, "pensionR3": 0.05,
         "rateEur": 48.99, "rateUsd": 45.24}
    coef = min(15, max(1, 2026 - r["year"] - 1))
    rate = C["rateEur"] if r["currency"] == "eur" else C["rateUsd"]
    customs = r["price"] * rate
    if r["type"] == "petrol":
        dutyRate = C["dutyEu"] if r["origin"] == "eu" else C["dutyDefault"]
        base = C["excisePetrolHigh"] if (r["volume"] or 0) > C["petrolThreshold"] else C["excisePetrolLow"]
        exciseEur = base * ((r["volume"] or 2000) / 1000) * coef
    elif r["type"] == "diesel":
        dutyRate = C["dutyEu"] if r["origin"] == "eu" else C["dutyDefault"]
        base = C["exciseDieselHigh"] if (r["volume"] or 0) > C["dieselThreshold"] else C["exciseDieselLow"]
        exciseEur = base * ((r["volume"] or 2000) / 1000) * coef
    elif r["type"] == "hybrid":
        dutyRate = C["dutyEu"] if r["origin"] == "eu" else C["dutyDefault"]
        exciseEur = C["exciseHybridFlat"]
    else:
        dutyRate = C["dutyElectric"]
        exciseEur = C["exciseElectricPerKwh"] * (r["battery"] or 60)
    duty = customs * dutyRate
    excise = exciseEur * C["rateEur"]
    vatBase = customs + duty + excise
    vat = vatBase * C["vat"]
    pension = 0; pensionRate = 0
    if r["type"] != "electric":
        if vatBase > C["pensionT2"]: pensionRate = C["pensionR3"]
        elif vatBase > C["pensionT1"]: pensionRate = C["pensionR2"]
        else: pensionRate = C["pensionR1"]
        pension = vatBase * pensionRate
    total = customs + duty + excise + vat + pension
    return {"total": round(total), "total_eur": round(total / C["rateEur"]),
            "customs": round(customs), "duty": round(duty), "excise": round(excise),
            "vat": round(vat), "pension": round(pension),
            "pension_rate": int(pensionRate*100), "duty_rate": int(dutyRate*100), "coef": coef}

def calc_fop(r):
    F = {"esvMin": 1902.34, "g1Ep": 332.80, "g1Vz": 864.70, "g1Limit": 1444049,
         "g2Ep": 1729.40, "g2Vz": 864.70, "g2Limit": 7211598,
         "g3EpNoVat": 0.05, "g3EpVat": 0.03, "g3Vz": 0.01, "g3Limit": 10091049}
    g = r["group"]; m = r["months"]; income = r["income"]; annual = income * m
    if g == "1": ep = F["g1Ep"]*m; vz = F["g1Vz"]*m; limit = F["g1Limit"]
    elif g == "2": ep = F["g2Ep"]*m; vz = F["g2Vz"]*m; limit = F["g2Limit"]
    else:
        rate = F["g3EpVat"] if r["vat"] else F["g3EpNoVat"]
        ep = annual * rate; vz = annual * F["g3Vz"]; limit = F["g3Limit"]
    esv = F["esvMin"] * m
    total = ep + vz + esv
    excess = max(0, annual - limit)
    return {"total": round(total), "ep": round(ep), "vz": round(vz), "esv": round(esv),
            "monthly": round(total / m), "limit": limit, "excess": round(excess),
            "penalty": round(excess * 0.15)}

def fmt(n): return f"{round(n):,}".replace(",", " ")

def process_comment(username, text, verified=False):
    req = parse_request(text)
    if not req: return None
    if req["kind"] == "car":
        c = calc_car(req)
        result = {"kind": "car", "user": username, "input": text, "verified": verified,
                  "calc": c, "ts": datetime.now().isoformat(),
                  "title": f"🚗 {req['type'].title()} {req['year']}",
                  "total_str": fmt(c["total"]) + " ₴",
                  "subtitle": f"≈ €{fmt(c['total_eur'])} | @{username}"}
    else:
        c = calc_fop(req)
        result = {"kind": "fop", "user": username, "input": text, "verified": verified,
                  "calc": c, "ts": datetime.now().isoformat(),
                  "title": f"💼 ФОП {req['group']} група",
                  "total_str": fmt(c["total"]) + " ₴",
                  "subtitle": f"≈ {fmt(c['monthly'])} ₴/міс | @{username}"}
    with state_lock:
        state["current"] = result
        state["results"].insert(0, result)
        state["results"] = state["results"][:20]
    if SPEAK:
        try: subprocess.Popen(["termux-tts-speak", f"Разом {fmt(result['calc']['total'])} гривень"])
        except Exception: pass
    return result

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
            gname = getattr(e.gift, "name", None) or getattr(getattr(e, "gift", None), "info", None).name
            if gname in TRIGGER_GIFTS:
                state["verified_users"][e.user.unique_id.lower()] = time.time()
                print(f"🎁 @{e.user.unique_id} → {gname}")
        except Exception as ex:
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

app = Flask(__name__)

OVERLAY = r"""<!DOCTYPE html>
<html lang="uk"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Stream Overlay</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:system-ui,Arial;background:#000;color:#fff;overflow:hidden;height:100vh}
.stage{display:flex;flex-direction:column;align-items:center;justify-content:center;height:100vh;padding:20px;text-align:center}
.title{font-size:2rem;color:#38bdf8;font-weight:800;margin-bottom:20px;text-shadow:0 0 20px rgba(56,189,248,.6)}
.total{font-size:8rem;font-weight:900;background:linear-gradient(180deg,#fff 0%,#38bdf8 100%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;letter-spacing:-4px;line-height:1;font-variant-numeric:tabular-nums}
.total.flash{animation:fl .5s}
@keyframes fl{0%{transform:scale(1)}50%{transform:scale(1.15)}100%{transform:scale(1)}}
.subtitle{font-size:1.8rem;color:#cbd5e1;margin-top:20px;font-weight:600}
.breakdown{display:flex;gap:14px;flex-wrap:wrap;justify-content:center;margin-top:28px;max-width:900px}
.bd{background:#0f172a;border:1px solid #334155;border-radius:12px;padding:10px 16px;min-width:110px}
.bd-label{font-size:.75rem;color:#94a3b8;text-transform:uppercase;letter-spacing:.5px}
.bd-value{font-size:1.3rem;font-weight:800;color:#e6edf7;margin-top:2px}
.status{position:fixed;top:14px;left:14px;font-size:.85rem;color:#64748b;font-family:monospace}
.status.connected{color:#22c55e}
.verified{display:inline-block;background:#14532d;color:#86efac;padding:3px 10px;border-radius:999px;font-size:.9rem;font-weight:700;margin-left:8px}
.empty{font-size:2rem;color:#475569}
.recent{position:fixed;bottom:14px;left:14px;font-size:.8rem;color:#64748b;font-family:monospace;text-align:left}
@media(max-width:800px){.total{font-size:5rem}.title{font-size:1.4rem}.subtitle{font-size:1.2rem}.breakdown{gap:8px}.bd{padding:8px 12px;min-width:90px}.bd-value{font-size:1rem}}
</style></head><body>
<div class="status" id="status">● Офлайн</div>
<div class="stage" id="stage"><div class="empty">Ожидаю комментарий...<br><span style="font-size:1rem;color:#64748b;display:block;margin-top:10px">Напиши: «Passat 2020 2.0 10000€» или «ФОП 3 100000»</span></div></div>
<div class="recent" id="recent"></div>
<script>
let lastTs=null;
async function poll(){
  try{
    const d = await (await fetch('/api/state')).json();
    document.getElementById('status').textContent = d.connected ? '● LIVE' : '● Офлайн';
    document.getElementById('status').className = 'status' + (d.connected ? ' connected' : '');
    if(d.current && d.current.ts !== lastTs){ lastTs = d.current.ts; render(d.current); }
    if(d.results && d.results.length){
      document.getElementById('recent').innerHTML = d.results.slice(0,3).map(r=>`${r.title} → ${r.total_str} <span style="color:#475569">(@${r.user})</span>`).join('<br>');
    }
  }catch(e){}
  setTimeout(poll, 1500);
}
function fmt(n){ return Math.round(n).toLocaleString('uk-UA'); }
function render(c){
  const s=document.getElementById('stage');
  const vb = c.verified ? '<span class="verified">✔ ПОДАРУНОК</span>' : '';
  let bd='';
  if(c.kind==='car'){ const r=c.calc; bd=`
    <div class="bd"><div class="bd-label">Митна</div><div class="bd-value">${fmt(r.customs)} ₴</div></div>
    <div class="bd"><div class="bd-label">Мито ${r.duty_rate}%</div><div class="bd-value">${fmt(r.duty)} ₴</div></div>
    <div class="bd"><div class="bd-label">Акциз</div><div class="bd-value">${fmt(r.excise)} ₴</div></div>
    <div class="bd"><div class="bd-label">ПДВ 20%</div><div class="bd-value">${fmt(r.vat)} ₴</div></div>
    <div class="bd"><div class="bd-label">Пенсійний ${r.pension_rate}%</div><div class="bd-value">${fmt(r.pension)} ₴</div></div>`;}
  else{ const r=c.calc; bd=`
    <div class="bd"><div class="bd-label">ЄП</div><div class="bd-value">${fmt(r.ep)} ₴</div></div>
    <div class="bd"><div class="bd-label">Військ. збір</div><div class="bd-value">${fmt(r.vz)} ₴</div></div>
    <div class="bd"><div class="bd-label">ЄСВ</div><div class="bd-value">${fmt(r.esv)} ₴</div></div>`;}
  s.innerHTML = `<div class="title">${c.title}${vb}</div><div class="total" id="bt">${c.total_str}</div><div class="subtitle">${c.subtitle}</div><div class="breakdown">${bd}</div>`;
  const el=document.getElementById('bt'); el.classList.add('flash'); setTimeout(()=>el.classList.remove('flash'),500);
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
    print(f"🌐 Overlay: http://localhost:{PORT}/")
    app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)
