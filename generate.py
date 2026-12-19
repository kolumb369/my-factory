import json, os, re, urllib.request, datetime, html, random

BASE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(BASE, "public")
TOOLS = os.path.join(PUB, "tools")
IDEAS = os.path.join(BASE, "ideas.json")
DATA = os.path.join(PUB, "data.json")
OLLAMA = "http://127.0.0.1:11434/api/generate"
MODEL = "qwen2.5-coder:1.5b"

os.makedirs(TOOLS, exist_ok=True)

def ask_ollama(prompt):
    payload = json.dumps({
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.2, "num_predict": 2048}
    }).encode()
    req = urllib.request.Request(OLLAMA, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=240) as r:
        return json.loads(r.read().decode()).get("response", "")

def clean_fragment(txt):
    txt = re.sub(r"^```(?:html)?\s*", "", txt.strip(), flags=re.I)
    txt = re.sub(r"\s*```$", "", txt.strip())
    return txt

def wrap_page(title, desc, fragment):
    # Якщо модель повернула повний html, дістаємо body
    if "<html" in fragment.lower():
        m = re.search(r"<body[^>]*>(.*)</body>", fragment, flags=re.I|re.S)
        if m:
            fragment = m.group(1)
    if "<main" not in fragment.lower():
        fragment = f"<main><h2>{html.escape(title)}</h2><p>{html.escape(desc)}</p>{fragment}</main>"
    if "<script" not in fragment.lower():
        fragment += "\n<p style='color:#f87171'>Увага: модель не згенерувала JS-логіку.</p>"

    return f"""<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} — MyFactory</title>
<meta name="description" content="{html.escape(desc)}">
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"WebApplication","name":"{html.escape(title)}","applicationCategory":"UtilityApplication","operatingSystem":"Any","offers":{{"@type":"Offer","price":"0","priceCurrency":"UAH"}}}}
</script>
<style>
body{{font-family:system-ui,Arial,sans-serif;max-width:860px;margin:0 auto;padding:20px;background:#0f172a;color:#e2e8f0;line-height:1.5}}
a{{color:#38bdf8}} button{{background:#2563eb;color:#fff;border:none;padding:10px 16px;border-radius:8px;cursor:pointer;font-weight:600}}
input,textarea,select{{background:#1e293b;color:#fff;border:1px solid #334155;padding:8px;border-radius:6px;width:100%;box-sizing:border-box;margin:4px 0}}
.ad-slot{{min-height:90px;border:1px dashed #475569;display:flex;align-items:center;justify-content:center;margin:16px 0;color:#64748b}}
main{{background:#1e293b;padding:16px;border-radius:12px;margin:16px 0}}
</style>
</head>
<body>
<nav><a href="../../index.html">← На головну</a> | <a href="../../dashboard.html">Панель</a></nav>
<h1>{html.escape(title)}</h1>
<p>{html.escape(desc)}</p>
<div class="ad-slot">Рекламний блок (AdSense / партнерки)</div>
{fragment}
<footer style="margin-top:40px;font-size:.85rem">
<a href="../../privacy.html">Політика конфіденційності</a> | <a href="../../about.html">Про сайт</a>
</footer>
</body>
</html>"""

def save_static():
    open(os.path.join(PUB, "privacy.html"), "w", encoding="utf-8").write(
        "<!DOCTYPE html><html lang='uk'><head><meta charset='UTF-8'><title>Privacy</title></head><body style='font-family:Arial;max-width:700px;margin:40px auto'><h1>Політика конфіденційності</h1><p>Інструменти працюють локально у браузері. Сторонні рекламні мережі можуть використовувати cookies.</p><a href='index.html'>На головну</a></body></html>"
    )
    open(os.path.join(PUB, "about.html"), "w", encoding="utf-8").write(
        "<!DOCTYPE html><html lang='uk'><head><meta charset='UTF-8'><title>About</title></head><body style='font-family:Arial;max-width:700px;margin:40px auto'><h1>Про сайт</h1><p>Щотижневі безкоштовні онлайн-інструменти.</p><a href='index.html'>На головну</a></body></html>"
    )

def rebuild():
    tools_meta = []
    tools_dir = os.path.join(TOOLS)
    for slug in sorted(os.listdir(tools_dir)):
        mpath = os.path.join(tools_dir, slug, "meta.json")
        if os.path.exists(mpath):
            tools_meta.append(json.load(open(mpath, encoding="utf-8")))

    # Головна сторінка
    li = "".join(
        f"<li><a href='tools/{t['slug']}/index.html'>{html.escape(t['title'])}</a> — {html.escape(t['desc'])}</li>"
        for t in tools_meta
    )
    index = f"""<!DOCTYPE html><html lang="uk"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>MyFactory Tools</title>
<style>body{{font-family:system-ui,Arial;max-width:760px;margin:0 auto;padding:24px;background:#0f172a;color:#e2e8f0}}a{{color:#38bdf8}}li{{margin:10px 0}}</style></head>
<body>
<h1>MyFactory Tools</h1>
<p>Безкоштовні інструменти, що працюють у браузері. <a href="dashboard.html">Відкрити панель власника →</a></p>
<ul>{li}</ul>
<footer style="margin-top:40px;font-size:.85rem"><a href="privacy.html">Privacy</a> | <a href="about.html">About</a></footer>
</body></html>"""
    open(os.path.join(PUB, "index.html"), "w", encoding="utf-8").write(index)

    # Sitemap
    urls = ["<url><loc>./index.html</loc></url>"] + [
        f"<url><loc>./tools/{t['slug']}/index.html</loc></url>" for t in tools_meta
    ]
    open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(urls) + "</urlset>"
    )

    # data.json для дашборда
    data = {
        "updated": datetime.datetime.now().isoformat(timespec="seconds"),
        "total_tools": len(tools_meta),
        "tools": tools_meta,
        "earnings": {
            "adsense_usd": 0.0,
            "affiliate_usd": 0.0,
            "total_usd": 0.0,
            "note": "Оновлюй вручну або через API пізніше"
        }
    }
    json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

def main():
    ideas = json.load(open(IDEAS, encoding="utf-8"))
    created = 0
    for idea in ideas:
        slug = idea["slug"]
        out_dir = os.path.join(TOOLS, slug)
        if os.path.exists(os.path.join(out_dir, "index.html")):
            print("Вже є:", slug)
            continue

        print("Генерую через Ollama:", slug, "...")
        try:
            raw = ask_ollama(idea["prompt"])
            frag = clean_fragment(raw)
        except Exception as e:
            print("Помилка Ollama:", e)
            frag = f"<p>Не вдалося згенерувати: {e}</p><script>console.log('err')</script>"

        page = wrap_page(idea["title"], idea["desc"], frag)
        os.makedirs(out_dir, exist_ok=True)
        open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(page)
        json.dump({
            "slug": slug,
            "title": idea["title"],
            "desc": idea["desc"],
            "date": datetime.date.today().isoformat(),
            "status": "ok"
        }, open(os.path.join(out_dir, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        created += 1
        print("Готово:", slug)

    save_static()
    rebuild()
    print(f"Створено нових інструментів: {created}")

if __name__ == "__main__":
    main()
