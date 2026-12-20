#!/usr/bin/env python3
"""Генератор сторінок CARFORSALE.UA. Запуск: python3 build.py  (потрібен лише Python 3, без залежностей).
Бере активні авто з Supabase, будує /cars/<id>-<slug>/, /cars/, сторінки послуг і sitemap.xml."""
import json, os, re, shutil, sys, urllib.request, html, datetime
SITE = "https://carforsaleua.com"; OUT = sys.argv[1] if len(sys.argv) > 1 else "."
e = lambda s: html.escape(str(s or ""), quote=True)
def slug(t): return re.sub(r"[^a-z0-9]+", "-", str(t).lower()).strip("-")  # кирилиця відкидається (так само в JS)

MOCKDATA = json.load(open(os.environ["MOCK"])) if os.environ.get("MOCK") else None
def get(table, q, must=False):
    """Читає таблицю з Supabase. Якщо не вдалося: для авто падаємо (щоб не стерти сторінки), для решти беремо запасні значення."""
    if MOCKDATA is not None: return MOCKDATA.get(table, [])
    try:
        cfg = open(os.path.join(OUT, "config.js"), encoding="utf-8").read()
        url, key = re.search(r'url:\s*"([^"]+)"', cfg).group(1), re.search(r'key:\s*"([^"]+)"', cfg).group(1)
        rq = urllib.request.Request(f"{url}/rest/v1/{table}?{q}", headers={"apikey": key, "Authorization": "Bearer " + key})
        return json.load(urllib.request.urlopen(rq, timeout=30))
    except Exception as ex:
        if must: sys.exit(f"ПОМИЛКА читання {table}: {ex}. Сторінки не змінено.")
        return []
def load_cars(): return get("cars", "select=id,title,price,city,phone,owner,description,image&active=eq.true&order=sort.asc,id.desc", must=True)

TRACK = '<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a");if(!a||!window.gtag)return;var h=a.getAttribute("href")||"",m=h.indexOf("tel:")==0?"phone":h.indexOf("t.me/Mr_carforsale")>-1?"telegram_manager":h.indexOf("mailto:")==0?"email":h.indexOf("instagram.com")>-1?"instagram":"";if(m)gtag("event","contact_click",{method:m,page_path:location.pathname})});</script>'
GTAG = '<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-K22G6B4P"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("js",new Date());</script>'
CSS = """:root{color-scheme:dark;--r:#e11d2a;--m:#a9a9b4;--ln:#232326}*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:#070707;color:#fff;font:16px/1.65 Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;-webkit-font-smoothing:antialiased}
a{color:#fff}img{max-width:100%;height:auto;border-radius:16px}.w{max-width:1100px;margin:0 auto;padding:0 20px}
.hd{position:sticky;top:0;z-index:20;background:rgba(7,7,7,.92);backdrop-filter:blur(10px);border-bottom:1px solid var(--ln)}
.hd .w{display:flex;align-items:center;gap:16px;min-height:76px;max-width:1260px;flex-wrap:nowrap}
.br{display:flex;align-items:center;gap:12px;text-decoration:none;font:italic 800 22px Montserrat,Inter,sans-serif;margin-right:0}.br img{border-radius:50%;flex:none;width:46px;height:46px}.br{flex:none}.hd nav{margin-left:auto}.br i{color:var(--r)}
.hd nav{display:flex;gap:16px;align-items:center}.hd nav a,.dd>button{color:#d9d9de;text-decoration:none;font:600 14.5px Inter,sans-serif;background:none;border:0;cursor:pointer;padding:0}
.hd nav a:hover,.dd:hover>button{color:#fff}.dd{position:relative}.dm{display:none;position:absolute;top:100%;left:-14px;padding-top:14px}
.dd:hover .dm,.dd:focus-within .dm{display:block}.dm div{background:#111114;border:1px solid var(--ln);border-radius:14px;padding:10px 6px;min-width:200px}
.dm a{display:block;padding:8px 14px}.btn{display:inline-block;background:linear-gradient(180deg,#f0252f,#c4121d);color:#fff!important;padding:12px 24px;border-radius:99px;text-decoration:none;font-weight:700;font-size:15px;box-shadow:0 8px 26px rgba(225,29,42,.35);margin:6px 8px 6px 0;border:1px solid transparent}
.btn.o{background:none;border-color:#7a1119;box-shadow:none}.btn:hover{filter:brightness(1.1)}.hd .btn{margin:0;padding:10px 20px;font-size:14px}
.hero{padding:52px 0 40px;border-bottom:1px solid var(--ln);background:radial-gradient(900px 420px at 88% -15%,rgba(225,29,42,.30),transparent 62%),radial-gradient(600px 320px at 0 110%,rgba(225,29,42,.12),transparent 70%)}
.bc{color:var(--m);font-size:14px;margin:0 0 18px}.bc a{color:var(--m);text-decoration:none}.bc a:hover{color:#fff}
.tag{display:inline-block;border:1px solid #6a1119;color:#ff5560;border-radius:99px;padding:6px 16px;font-weight:700;font-size:13px}
h1{font:italic 800 clamp(26px,4.4vw,50px)/1.08 Montserrat,Inter,sans-serif;text-transform:uppercase;margin:18px 0 14px;overflow-wrap:break-word}
.lead{color:#cfcfd6;font-size:18px;max-width:780px;margin:0}main.w{padding:34px 20px 8px}main>p,main>ul{max-width:800px}
h2{font:800 clamp(22px,3vw,30px)/1.2 Montserrat,Inter,sans-serif;margin:38px 0 12px}h2 a{text-decoration:none}
main ul{list-style:none;padding:0}main li{position:relative;padding:7px 0 7px 26px}main li:before{content:"";position:absolute;left:0;top:17px;width:9px;height:9px;border-radius:50%;background:var(--r)}
.k{color:var(--m)}.g,.g2{display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}.g2{grid-template-columns:repeat(auto-fit,minmax(280px,1fr))}
.c,.card{display:block;background:#111114;border:1px solid var(--ln);border-radius:18px;padding:16px;text-decoration:none;transition:border-color .2s,transform .2s}.card{padding:24px}
a.c:hover,.card:hover{border-color:#7a1119;transform:translateY(-2px)}.c b{display:block;margin-top:8px}.c span{color:var(--m);font-size:14px}.card h2{margin-top:0}.c p{font-size:14px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:0 0 10px}.st{background:#0f0f12;border:1px solid var(--ln);border-radius:16px;padding:16px}
.st b{display:block;font:800 24px Montserrat,sans-serif;color:#fff}.st span{color:var(--m);font-size:13px}.pr{font:800 28px Montserrat,sans-serif;margin:6px 0}
details.fq{border-bottom:1px solid var(--ln);padding:18px 0;max-width:800px}details.fq summary{cursor:pointer;font-weight:700;font-size:18px;list-style:none;display:flex;justify-content:space-between;gap:16px}
details.fq summary::-webkit-details-marker{display:none}details.fq summary:after{content:"+";color:var(--r);font-size:24px;line-height:1}details[open].fq summary:after{content:"\\00d7"}details.fq p{color:#cfcfd6;margin:12px 0 0}
.ab{display:grid;grid-template-columns:260px 1fr;gap:28px;align-items:start}.ab img{width:100%;height:auto;aspect-ratio:4/5;object-fit:cover}@media(max-width:700px){.ab{grid-template-columns:1fr}.ab img{max-width:260px}}.cta{margin:60px 0 0;border:1px solid #6a1119;border-radius:28px;padding:48px 22px;text-align:center;background:radial-gradient(620px 240px at 50% 0,rgba(225,29,42,.28),transparent 70%),#0d0d10}
.cta h2{margin:0 0 10px}.cta p{color:#cfcfd6;margin:0 auto 18px;max-width:560px}
footer{margin-top:56px;border-top:1px solid var(--ln);padding:30px 0 40px;color:var(--m);font-size:14px}footer .w{display:flex;flex-direction:column;gap:14px}
footer nav{display:flex;flex-wrap:wrap;gap:8px 20px}footer nav a{color:var(--m);text-decoration:none}footer nav a:hover,footer a:hover{color:#fff}
@media(max-width:1180px){.hd .btn.o{display:none}}@media(max-width:860px){.hd .w{gap:10px;padding:10px 20px;flex-wrap:wrap}.hd nav{margin-left:0}.br{margin-right:auto;font-size:18px;gap:9px}.br img{width:38px;height:38px}.hd .btn{padding:9px 16px;font-size:13px}.hd nav{order:3;width:100%;overflow-x:auto;gap:16px;padding:4px 0 8px;white-space:nowrap}.dd>button{display:none}
.dm{display:block!important;position:static;padding:0}.dm div{display:flex;gap:16px;background:none;border:0;padding:0;min-width:0}.dm a{padding:0}.hd .btn.o{display:none}.hero{padding:34px 0 28px}}"""
NAV = [("/cars/", "Авто"), ("/prodazh-avto-instagram/", "Instagram"), ("/prodazh-avto-facebook/", "Facebook"), ("/prodazh-avto-telegram/", "Telegram"), ("/prodazh-avto-tiktok/", "TikTok"), ("/tariffs/", "Тарифи"), ("/blog/", "Блог"), ("/reviews/", "Відгуки"), ("/faq/", "Питання"), ("/about/", "Про нас")]
CSS += """.cp{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:28px;align-items:start}.cimg img{width:100%;height:auto;border-radius:18px;border:1px solid var(--ln)}
.cpr{font:800 clamp(28px,4vw,38px)/1.1 Montserrat,Inter,sans-serif;color:#ff3b47}.cloc{display:flex;align-items:center;gap:7px;color:var(--m);margin:6px 0 4px}.cloc svg,.sp1 svg{fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}.cloc svg{width:18px;height:18px;color:#ff4d5a;flex:none}
.spec{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:16px 0}.sp1{display:flex;align-items:center;gap:11px;min-width:0;padding:10px 12px;border:1px solid var(--ln);border-radius:14px;background:#111114}
.sp1 i{flex:none;width:38px;height:38px;border-radius:11px;border:1px solid #6a1119;background:rgba(225,29,42,.1);display:grid;place-items:center;color:#ff4d5a}.sp1 svg{width:20px;height:20px}.sp1 div{min-width:0}
.sp1 small{display:block;color:var(--m);font-size:11px;text-transform:uppercase;letter-spacing:.05em;line-height:1.2}.sp1 span{display:block;font:700 15px/1.3 Inter,sans-serif;overflow-wrap:anywhere}.sp1.v span{font:600 12px/1.3 ui-monospace,Menlo,monospace}.cdesc p{margin:0 0 8px;max-width:800px}
@media(max-width:860px){.cp{grid-template-columns:1fr}}"""
FONTS = "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Montserrat:ital,wght@0,700;0,800;1,800&display=swap"
SOC = [("/prodazh-avto-instagram/", "Instagram"), ("/prodazh-avto-facebook/", "Facebook"), ("/prodazh-avto-telegram/", "Telegram"), ("/prodazh-avto-tiktok/", "TikTok")]
HNAV = '<a href="/cars/">Каталог</a><span class="dd"><button type="button">Соцмережі ▾</button><span class="dm"><div>' + "".join(f'<a href="{u}">{n}</a>' for u, n in SOC) + '</div></span></span><a href="/tariffs/">Тарифи</a><a href="/blog/">Блог</a><a href="/reviews/">Відгуки</a><a href="/faq/">Питання</a><a href="/about/">Про нас</a>'
FNAV = "".join(f'<a href="{u}">{n}</a>' for u, n in [("/cars/", "Каталог авто")] + [(u, "Продаж авто в " + n) for u, n in SOC] + [("/tariffs/", "Тарифи"), ("/blog/", "Блог"), ("/reviews/", "Відгуки"), ("/faq/", "Питання та відповіді"), ("/about/", "Про нас"), ("/privacy/", "Політика конфіденційності")])
STATS = '<div class="stats"><div class="st"><b>2,27 млн</b><span>Підписників</span></div><div class="st"><b>87 МЛН+</b><span>Охоплення</span></div><div class="st"><b>350₴</b><span>Оплата після публікації</span></div><div class="st"><b>100%</b><span>Без посередників</span></div></div>'
def page(path, title, desc, h1, body, crumbs, schema=None, img=None, lead=None, tag="Онлайн продаж автомобілів в Україні"):
    url = SITE + path; img = img or SITE + "/assets/og.jpg"
    if len(desc) > 160: desc = desc[:157].rsplit(" ", 1)[0].rstrip(",.;: ") + "…"
    if len(title) > 60 and "|" in title: title = title.rsplit("|", 1)[0].strip()
    bc = ' › '.join(f'<a href="{u}">{e(n)}</a>' for u, n in [("/", "Головна")] + crumbs[:-1]) + " › " + e(crumbs[-1][1])
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (u, n) in enumerate([("/", "Головна")] + crumbs)]}] + ([schema] if schema else [])
    if lead is None: lead = "" if re.match(r"^/cars/\d", path) else desc
    d = os.path.join(OUT, path.strip("/")); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(f"""<!DOCTYPE html><html lang="uk"><head><meta charset="UTF-8">{GTAG}<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{e(img)}"><meta property="og:locale" content="uk_UA"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/assets/favicon.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="{FONTS}" onload="this.onload=null;this.rel='stylesheet'"><noscript><link rel="stylesheet" href="{FONTS}"></noscript>
<style>{CSS}</style><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head><body>
<header class="hd"><div class="w"><a class="br" href="/"><img src="/assets/logo.png" width="46" height="46" alt="CARFORSALE.UA"><span>CAR<i>FOR</i>SALE.UA</span></a><nav>{HNAV}</nav><a class="btn o" href="https://t.me/Mr_carforsale">Написати менеджеру</a><a class="btn" href="https://t.me/Mr_carforsale">Продати авто</a></div></header>
<section class="hero"><div class="w"><p class="bc">{bc}</p><span class="tag">◆ {e(tag)}</span><h1>{e(h1)}</h1>{f'<p class="lead">{e(lead)}</p>' if lead else ''}</div></section>
<main class="w">{body}<section class="cta"><h2>Готові продати авто?</h2><p>Надішліть фото й короткий опис, а решту зробимо ми. Оплата лише після публікації.</p><a class="btn" href="https://t.me/Mr_carforsale">Розмістити оголошення</a><a class="btn o" href="/tariffs/">Тарифи</a></section></main>
<footer><div class="w"><nav>{FNAV}</nav><span>© CARFORSALE.UA · <a href="tel:+380731063852">+380 73 106 38 52</a> · <a href="mailto:carforsaleua@gmail.com">carforsaleua@gmail.com</a> · Працюємо по всій Україні 🇺🇦</span></div></footer>{TRACK}</body></html>""")
    return path


_C = {}
def cached(k, table, q):
    if k not in _C: _C[k] = get(table, q)
    return _C[k]
okurl = lambda u: str(u or "").startswith("http")
def partners_html():
    P = cached("p", "partners", "select=id,name,link,followers,description&active=eq.true&order=sort.asc,id.asc")
    if not P: return ""
    cards = "".join(f'<div class="c"><b>{e(p["name"])}</b>' + (f'<span>{e(p["followers"])} підписників</span>' if p.get("followers") else "") + (f'<p class="k">{e(p["description"])}</p>' if p.get("description") else "") + (f'<a href="{e(p["link"])}" target="_blank" rel="noopener">Сторінка партнера ↗</a>' if okurl(p.get("link")) else "") + "</div>" for p in P)
    return f'<h2>Наші партнери</h2><p>Ми співпрацюємо з тематичними авто-сторінками й групами партнерів у соцмережах. Ваше оголошення публікується не лише на наших майданчиках, а й у {len(P)} партнерських спільнотах із загальною аудиторією понад 2,27 млн підписників. Партнерські сторінки можна відкрити й перевірити самостійно.</p><div class="g">{cards}</div>'
def where_html(cid):
    P = {p["id"]: p for p in cached("p", "partners", "select=id,name,link,followers,description&active=eq.true&order=sort.asc,id.asc")}
    R = [x for x in cached("cp", "car_partners", "select=car_id,partner_id,post_url") if x.get("car_id") == cid and (x.get("partner_id") in P)]
    if not R: return ""
    li = "".join(f'<li>{e(P[x["partner_id"]]["name"])}' + (f' — <a href="{e(x["post_url"])}" target="_blank" rel="noopener">пост ↗</a>' if okurl(x.get("post_url")) else "") + "</li>" for x in R)
    return f"<h2>Де розміщено оголошення</h2><ul>{li}</ul>"

CTA = ""
SERV = {  # (path, title, desc, h1, [(h2, text)], крихта)
 "instagram": ("Instagram", "25,6 тис. підписників", "Instagram-сторінка carforsale.ua_online має 25,6 тис. підписників і близько 1,4 млн переглядів за 30 днів."),
 "facebook": ("Facebook", "21 тис. читачів", "Сторінка Carforsale.ua у Facebook налічує 21 тис. читачів. Оголошення бачать власники й покупці авто з усієї України."),
 "telegram": ("Telegram", "канал CAR FOR SALE || UA", "Telegram-канал t.me/carforsaleua публікує оголошення про продаж авто з фото та прямим номером власника."),
 "tiktok": ("TikTok", "33,3 тис. вподобань", "У TikTok @car.forsale ми публікуємо відеоогляди й фото-оголошення, які набирають перегляди без реклами."),
}
def services():
    for k, (name, fact, extra) in SERV.items():
        p = f"/prodazh-avto-{k}/"
        body = (STATS + f"<p>{e(extra)} Ми беремо на себе банер і публікацію: ви надсилаєте фото й опис, а покупці телефонують напряму власнику.</p>"
                f"<h2>Як ми продаємо авто через {name}</h2><p>Оголошення виходить у форматі, який підходить саме для {name}, з номером телефону, ціною та містом. Реклама триває до продажу авто, ліміту днів немає.</p>"
                "<h2>Скільки це коштує</h2><p>Від 350 ₴. Оплата лише після того, як ми опублікували оголошення й надіслали вам посилання.</p>" + partners_html() + CTA +
                '<h2>Інші майданчики</h2><p>' + ' · '.join(f'<a href="/prodazh-avto-{o}/">{SERV[o][0]}</a>' for o in SERV if o != k) + ' · <a href="/cars/">Авто в продажу</a></p>')
        page(p, f"Продаж авто через {name} в Україні | CARFORSALE.UA", f"Продаж авто через {name} без посередників: {fact}. Оплата від 350 грн лише після публікації.", f"Продаж авто через {name} без посередників", body, [(p, f"Продаж через {name}")])
        yield p
    p = "/tariffs/"
    T = get("tariffs", "select=*&active=eq.true&order=sort.asc,id.asc"); S = {r["key"]: r["value"] for r in get("settings", "select=key,value")}
    fill = lambda t: re.sub(r"\{(\w+)\}", lambda m: str(S.get(m.group(1), "")), str(t or ""))
    tb = "<div class='g2'>" + "".join(f"<div class='card'><h2>{e(t['name'])} — {e(fill(t.get('price')))}</h2><p class='k'>{e(fill(t.get('subtitle')))}</p><ul>" + "".join(f"<li>{e(x.strip().lstrip('+').strip())}</li>" for x in fill(t.get('features')).split("\n") if x.strip()) + "</ul></div>" for t in T) + "</div>"
    page(p, "Тарифи на продаж авто в соцмережах — від 350 грн | CARFORSALE.UA", "Скільки коштує реклама авто в Instagram, Facebook, TikTok і Telegram: від 350 грн, оплата тільки після публікації.", "Тарифи на розміщення авто",
         (tb or "<ul><li><b>350 ₴</b> — 4 тематичні майданчики</li><li><b>+150 ₴</b> — ще 10 груп партнерів</li><li><b>+150 ₴</b> — ще 15 груп і сайт</li></ul>") + "<p>Ви платите лише після публікації, коли ми надіслали вам посилання. Реклама триває до продажу авто.</p>" + CTA, [(p, "Тарифи")]); yield p
    p = "/faq/"
    S2 = {r["key"]: r["value"] for r in cached("s", "settings", "select=key,value")}
    f2 = lambda t: re.sub(r"\{(\w+)\}", lambda m: str(S2.get(m.group(1), "")), str(t or ""))
    F = [(f2(r["question"]), f2(r["answer"])) for r in cached("f", "faq", "select=question,answer&active=eq.true&order=sort.asc,id.asc") if r.get("question")]
    if F:
        fs = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in F]}
        page(p, "Питання та відповіді про продаж авто в соцмережах | CARFORSALE.UA", "Відповіді на часті питання: коли платити, на який термін публікується оголошення, хто дзвонить покупцям і чим відрізняються тарифи.", "Питання та відповіді",
             "".join(f'<details class="fq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in F) + CTA, [(p, "Питання")], fs); yield p
    p = "/privacy/"
    page(p, "Політика конфіденційності | CARFORSALE.UA", "Як CARFORSALE.UA збирає, використовує та захищає дані відвідувачів сайту й власників авто: файли cookie, аналітика, контакти, видалення даних.", "Політика конфіденційності",
         "<p class='k'>Оновлено: 12.12.2026</p><h2>Хто ми</h2><p>Сайт carforsaleua.com належить сервісу CARFORSALE.UA (вул. Соборна, Рівне). Контакти: <a href='mailto:carforsaleua@gmail.com'>carforsaleua@gmail.com</a>, <a href='tel:+380731063852'>+380 73 106 38 52</a>.</p>"
         "<h2>Які дані ми обробляємо</h2><ul><li><b>Дані оголошень.</b> Марка й опис авто, ціна, місто, фото, ім'я та телефон власника. Ви надаєте їх самі для публікації, і вони відображаються в оголошенні за вашою згодою.</li><li><b>Звернення.</b> Повідомлення, які ви надсилаєте нам у Telegram, на пошту чи телефоном.</li><li><b>Технічні дані відвідувачів.</b> Адреса сторінки, тип пристрою й браузера, приблизна локація, дії на сайті (через Google Analytics і Google Tag Manager).</li></ul>"
         "<h2>Навіщо</h2><p>Для публікації й показу оголошень, зв'язку з вами, покращення сайту та вимірювання відвідуваності. Ми не продаємо персональні дані третім особам.</p>"
         "<h2>Cookie та аналітика</h2><p>Сайт використовує файли cookie та сервіси Google (Analytics, Tag Manager), щоб розуміти, які сторінки цікавлять відвідувачів. Ви можете вимкнути cookie в налаштуваннях браузера або скористатися розширенням Google Analytics Opt-out.</p>"
         "<h2>Де зберігаються дані</h2><p>Оголошення та дані форм зберігаються в хмарній базі (Supabase). Сайт розміщений на GitHub Pages.</p>"
         "<h2>Ваші права</h2><p>Ви можете попросити змінити або видалити своє оголошення чи персональні дані, написавши на <a href='mailto:carforsaleua@gmail.com'>carforsaleua@gmail.com</a> або менеджеру в Telegram. Ми виконаємо запит у розумний строк.</p>"
         "<h2>Зміни</h2><p>Ми можемо оновлювати цю політику. Актуальна версія завжди розміщена на цій сторінці.</p>", [(p, "Конфіденційність")], tag="Документи"); yield p
    p = "/about/"
    ST = '<div class="stats"><div class="st"><b>6 років</b><span>активної роботи</span></div><div class="st"><b>9 000+</b><span>публікацій авто клієнтів</span></div><div class="st"><b>25,6 тис.</b><span>підписників в Instagram</span></div><div class="st"><b>2,27 млн</b><span>аудиторія мережі</span></div></div>'
    ab = ST + (
     '<h2>Хто ми</h2><div class="ab"><img src="/assets/founder.webp" alt="Роман Драпак, засновник CARFORSALE.UA" width="320" height="400" loading="lazy"><div>'
     '<p>CARFORSALE.UA це український сервіс продажу авто через соцмережі. Ми працюємо вже <b>6 років</b> і щодня публікуємо оголошення власників так, щоб їх побачили тисячі потенційних покупців: у власних сторінках, у партнерських спільнотах, на сайті та в мобільних застосунках.</p>'
     '<p>Засновник проєкту Роман Драпак створював сервіс як чесну альтернативу великим авторинкам: без прихованих платежів, без нав’язливої реклами і з прямим контактом між власником і покупцем.</p>'
     '<p>Мета проста: щоб авто продавалось швидко, а власник не платив щомісяця за те, щоб його оголошення не загубилось.</p></div></div>'
     '<h2>Одна екосистема замість окремих майданчиків</h2><p>Зазвичай оголошення розміщують у одному місці. Ми поєднали в одному сервісі все, що потрібно для продажу:</p>'
     '<div class="g2"><div class="card"><h2>Соцмережі</h2><p class="k">Основний канал охоплення: Instagram (25,6 тис.), Facebook (21 тис.), TikTok (33,3 тис. вподобань) і Telegram. Оголошення бачать одразу після публікації.</p></div>'
     '<div class="card"><h2>Партнерська мережа</h2><p class="k">Тематичні авто-групи й сторінки партнерів із загальною аудиторією понад 2,27 млн підписників. Ваше авто публікується і в них.</p></div>'
     '<div class="card"><h2>Сайт і каталог</h2><p class="k">Окрема сторінка кожного авто з фото, описом, ціною та прямим телефоном власника. Каталог доступний усім, хто шукає авто.</p></div>'
     '<div class="card"><h2>Мобільні застосунки</h2><p class="k">Два мобільні застосунки CARFORSALE.UA в App Store. Власники керують оголошеннями, а покупці переглядають актуальні пропозиції з усієї України.</p></div></div>'
     '<h2>Чим наш підхід відрізняється</h2><div class="g2"><div class="card"><h2>Класична дошка оголошень</h2><ul><li>Оголошення бачать лише ті, хто зайшов на сайт чи в застосунок</li><li>Щоб піднятись угору, потрібне платне просування («топ»)</li><li>Просування діє обмежений час, далі треба платити знову</li></ul></div>'
     '<div class="card"><h2>CARFORSALE.UA</h2><ul><li>Охоплення одразу: соцмережі й партнери, а не очікування трафіку</li><li>Реклама триває до продажу авто, без щомісячних доплат за «топ»</li><li>Оплата лише після публікації, коли ви вже бачите результат</li></ul></div></div>'
     '<p>Власник отримує охоплення в соцмережах і водночас присутність на сайті та в застосунку. Такий комплексний підхід (соцмережі, партнери, сайт і застосунки в одному сервісі) і є нашою відмінністю.</p>'
     '<h2>Досвід і репутація</h2><ul><li><b>6 років</b> безперервної роботи з власниками авто по всій Україні</li><li>Понад <b>9 000 публікацій</b> авто клієнтів лише на попередній Instagram-сторінці</li><li><b>Сотні проданих авто</b> через наші майданчики</li><li><b>Сотні відгуків</b> і реальні переписки з клієнтами, які ми публікуємо в Instagram (рубрика «Відгуки»)</li><li>Оцінка <b>5,0</b> у Google Maps</li></ul>'
     '<p>Наш попередній Instagram-акаунт мав близько <b>170 тис. підписників</b>. Його було втрачено внаслідок масових скарг (за нашою інформацією, від недобросовісних конкурентів). Ми не зупинились: запустили нову сторінку, яка вже має 25,6 тис. підписників, і продовжили працювати з тими самими клієнтами та принципами.</p>'
     '<p><a class="btn o" href="/reviews/">Читати відгуки</a><a class="btn o" href="https://www.instagram.com/carforsale.ua_online/">Наш Instagram</a></p>'
     '<h2>Наші принципи</h2><div class="g2"><div class="card"><h2>Прозорість</h2><p class="k">Ціни відомі заздалегідь, прихованих платежів немає.</p></div><div class="card"><h2>Оплата після результату</h2><p class="k">Ви платите лише після публікації, коли отримали посилання на пост.</p></div><div class="card"><h2>Без посередників</h2><p class="k">Номер телефону власника вказаний у публікації: покупці дзвонять напряму.</p></div><div class="card"><h2>Реклама до продажу</h2><p class="k">Оголошення працює, доки авто не знайде нового власника.</p></div></div>'
     '<h2>Де нас знайти</h2><ul><li>Instagram: <a href="https://www.instagram.com/carforsale.ua_online/">carforsale.ua_online</a></li><li>TikTok: <a href="https://www.tiktok.com/@car.forsale">@car.forsale</a></li><li>Telegram-канал: <a href="https://t.me/carforsaleua">t.me/carforsaleua</a></li><li>Facebook: <a href="https://www.facebook.com/people/Carforsaleua/61557268495368/">Carforsale.ua</a></li><li>Застосунки: <a href="https://apps.apple.com/ua/search?term=carforsale.ua">App Store</a> · <a href="https://play.google.com/store/search?q=carforsale.ua&c=apps">Google Play</a></li><li>Адреса: вул. Соборна, Рівне. Працюємо по всій Україні</li><li>Телефон: <a href="tel:+380731063852">+380 73 106 38 52</a>, пошта: <a href="mailto:carforsaleua@gmail.com">carforsaleua@gmail.com</a></li></ul>') + partners_html()
    ash = {"@context": "https://schema.org", "@type": "AboutPage", "name": "Про CARFORSALE.UA", "url": SITE + p, "inLanguage": "uk",
           "about": {"@type": "Organization", "name": "CARFORSALE.UA", "url": SITE + "/", "founder": {"@type": "Person", "name": "Роман Драпак"},
                     "address": {"@type": "PostalAddress", "streetAddress": "вул. Соборна", "addressLocality": "Рівне", "addressCountry": "UA"},
                     "sameAs": ["https://www.instagram.com/carforsale.ua_online/", "https://www.tiktok.com/@car.forsale", "https://t.me/carforsaleua", "https://www.facebook.com/people/Carforsaleua/61557268495368/"]}}
    page(p, "Про нас: CARFORSALE.UA, 6 років продажу авто в соцмережах", "CARFORSALE.UA: 6 років, екосистема з соцмереж, партнерів, сайту й застосунків, сотні проданих авто та відгуків. Дізнайтесь, чим наш підхід відрізняється.", "Про CARFORSALE.UA: екосистема продажу авто",
         ab, [(p, "Про нас")], ash, lead="Шість років ми допомагаємо власникам продавати авто швидко: через соцмережі, партнерів, сайт і мобільні застосунки. Без посередників і прихованих платежів."); yield p


ART_DATE = "2026-12-10"
DATES = {"yaki-dokumenty-potribni-dlya-prodazhu-avto": "2026-12-12", "yak-otsiniti-avto-pered-prodazhem": "2026-12-12", "chomu-oholoshennia-v-topi-ne-prodaie-avto": "2026-12-12"}
ARTICLES = [
 ("yak-prodaty-avto-bez-perekupiv", "Як продати авто без перекупників: покроковий план", "Як продати авто самостійно й не потрапити на перекупів: ціна, документи, опис, перевірка покупця та безпечна угода.", "Як продати авто без перекупників",
  "<p>Перекупи пишуть першими й просять знижку «на місці». Щоб продати авто за справедливу ціну напряму, потрібна підготовка. Ось покроковий план.</p>"
  "<h2>1. Визначте ціну за ринком</h2><p>Знайдіть 5-10 схожих авто (марка, рік, пробіг, стан) і порівняйте ціни. Закладайте невеликий запас на торг, але не завищуйте суму вдвічі: такі оголошення ігнорують.</p>"
  "<h2>2. Підготуйте документи</h2><p>Перевірте техпаспорт, документи на власність і відсутність обтяжень. Покупці охочіше телефонують, коли в описі зазначено, що документи в порядку.</p>"
  "<h2>3. Чесно опишіть авто</h2><p>Вкажіть рік, пробіг, двигун, коробку, комплектацію, стан і що вже замінено. Чесний опис відсіює тих, хто приїде «просто подивитись» і поторгуватись.</p>"
  "<h2>4. Зробіть якісні фото</h2><p>Це половина успіху. Про зйомку читайте в статті <a href=\"/blog/yak-sfotografuvaty-avto-dlya-prodazhu/\">Як сфотографувати авто для продажу</a>.</p>"
  "<h2>5. Розмістіть оголошення там, де вас побачать</h2><p>Чим більше людей побачить авто, тим швидше з'явиться покупець. Ми публікуємо оголошення в Instagram, Facebook, TikTok, Telegram і у партнерських спільнотах, а покупці дзвонять напряму власнику. Деталі: <a href=\"/tariffs/\">тарифи</a>.</p>"
  "<h2>6. Безпечна угода</h2><p>Зустрічайтесь у людному місці, не передавайте документи до оплати, договір купівлі-продажу оформлюйте у сервісному центрі МВС. Остерігайтесь тих, хто просить передоплату або надсилає чужі посилання.</p>"),
 ("yak-sfotografuvaty-avto-dlya-prodazhu", "Як сфотографувати авто для продажу: 10 порад", "Як зробити фото авто, які продають: світло, ракурси, салон, двигун і чесне фото недоліків. Прості поради без дорогої техніки.", "Як сфотографувати авто для продажу",
  "<p>Хороші фото збільшують кількість дзвінків. Дорога камера не потрібна, вистачить телефону й години вільного часу.</p>"
  "<h2>Підготовка</h2><ul><li>Помийте авто й пропилососьте салон.</li><li>Приберіть з салону особисті речі.</li><li>Оберіть нейтральне тло: чистий двір, паркінг, зелень.</li></ul>"
  "<h2>Світло</h2><p>Найкраще знімати вранці або ввечері, коли сонце м'яке. Уникайте прямого південного сонця, воно дає відблиски й різкі тіні.</p>"
  "<h2>Обов'язкові ракурси</h2><ul><li>Спереду під кутом 45° та ззаду під кутом 45°.</li><li>Збоку, на весь профіль.</li><li>Салон: передні сидіння, задній ряд, панель приладів із пробігом.</li><li>Багажник, двигун, колеса й диски.</li></ul>"
  "<h2>Чесність</h2><p>Сфотографуйте подряпини чи сколи. Покупець, який побачив недолік на фото, не торгуватиметься через нього на місці.</p>"
  "<h2>Формат</h2><p>Знімайте горизонтально, без фільтрів і рамок. Після цього <a href=\"/prodazh-avto-instagram/\">розмістіть авто в Instagram</a> або в інших соцмережах через CARFORSALE.UA.</p>"),
 ("yak-prodaty-avto-cherez-instagram", "Як продати авто через Instagram в Україні", "Як продати авто через Instagram: формат публікації, фото, опис, ціна, контакти й що дає розміщення на великій тематичній сторінці.", "Як продати авто через Instagram",
  "<p>Instagram давно став майданчиком, де шукають авто: покупці гортають стрічку й одразу бачать фото та ціну. Ось що важливо.</p>"
  "<h2>Що має бути в публікації</h2><ul><li>Чітке фото й назва авто.</li><li>Рік, пробіг, двигун, коробка, стан.</li><li>Ціна й місто.</li><li>Прямий номер телефону власника.</li></ul>"
  "<h2>Чому важлива велика сторінка</h2><p>На своїй сторінці без підписників оголошення майже ніхто не побачить. Наш акаунт carforsale.ua_online має 25,6 тис. підписників, а оголошення бачать ще й у інших наших майданчиках і в партнерських спільнотах. Детальніше: <a href=\"/prodazh-avto-instagram/\">продаж авто через Instagram</a>.</p>"
  "<h2>Скільки це коштує</h2><p>Від 350 ₴, причому оплата лише після публікації, коли ми надіслали вам посилання на пост. Реклама триває до продажу. Усі тарифи на сторінці <a href=\"/tariffs/\">Тарифи</a>.</p>"
  "<h2>Як розмістити</h2><p>Напишіть менеджеру в <a href=\"https://t.me/Mr_carforsale\">Telegram</a> або подайте заявку на головній сторінці: надішліть фото й короткий опис, решту ми зробимо самі.</p>"),
 ("yaki-dokumenty-potribni-dlya-prodazhu-avto", "Які документи потрібні для продажу авто в Україні", "Які документи підготувати для продажу авто в Україні: свідоцтво про реєстрацію, паспорт, ІПН, договір у сервісному центрі МВС та перевірка обтяжень.", "Які документи потрібні для продажу авто в Україні",
  "<p>Чим краще підготовлені документи, тим швидше проходить продаж авто і тим менше питань виникає в покупця. Ось що варто зібрати заздалегідь.</p>"
  "<h2>Документи на авто</h2><ul><li><b>Свідоцтво про реєстрацію транспортного засобу</b> (техпаспорт).</li><li>Документи, які підтверджують право власності (договір купівлі-продажу, довідка-рахунок тощо).</li><li>Сервісна книжка й чеки на обслуговування (необов'язково, але підвищують довіру).</li></ul>"
  "<h2>Документи продавця</h2><ul><li>Паспорт власника (ID-картка або книжечка).</li><li>Реєстраційний номер облікової картки платника податків (РНОКПП, ІПН).</li><li>Якщо авто у спільній власності подружжя, може знадобитися згода другого з подружжя.</li></ul>"
  "<h2>Перевірте авто перед продажем</h2><p>Переконайтеся, що на авто немає арешту, застави чи заборони відчуження. Покупець з великою ймовірністю перевірить це сам, тож краще дізнатися першим. Перевірити авто за державним номером можна в офіційних сервісах МВС.</p>"
  "<h2>Оформлення угоди</h2><p>Договір купівлі-продажу авто в Україні оформлюють у <b>сервісному центрі МВС</b> або у нотаріуса. Умови й перелік документів можуть змінюватися, тому перед угодою зателефонуйте в центр і уточніть актуальний перелік.</p>"
  "<h2>Чого уникати</h2><ul><li>Продажу за довіреністю від третіх осіб без перевірки документів.</li><li>Передачі авто й документів до повної оплати.</li><li>Підозрілих покупців, які пропонують чеки та переказ, не побачивши авто.</li></ul>"
  "<p>Податкові питання (оподаткування доходу від продажу) залежать від вашої ситуації, тому уточніть їх у податковій службі або у фахівця. Для швидкого пошуку покупця <a href=\"/tariffs/\">розмістіть авто через CARFORSALE.UA</a>, а розмову про документи ведіть уже з покупцем, який подзвонив напряму.</p>"
  "<p>Читайте також: <a href=\"/blog/yak-prodaty-avto-bez-perekupiv/\">Як продати авто без перекупників</a>.</p>"),
 ("yak-otsiniti-avto-pered-prodazhem", "Як оцінити авто перед продажем і визначити ціну", "Як правильно оцінити авто перед продажем: порівняння аналогів, вплив року, пробігу й стану, запас на торг та типові помилки у ціні.", "Як правильно оцінити авто перед продажем",
  "<p>Ціна визначає, скільки дзвінків ви отримаєте. Занадто висока відлякує покупців, занадто низька означає втрачені гроші. Ось простий порядок оцінки.</p>"
  "<h2>1. Знайдіть схожі пропозиції</h2><p>Підберіть 8-10 авто тієї ж марки, моделі, покоління, з близьким роком, пробігом, типом двигуна й коробкою. Перегляньте <a href=\"/cars/\">каталог CARFORSALE.UA</a> і оголошення на інших майданчиках. Орієнтуйтеся на ціни авто, які реально продаються, а не на найвищі побажання.</p>"
  "<h2>2. Врахуйте ключові фактори</h2><ul><li><b>Рік і покоління</b>: різниця навіть у один рік може змінити ціну.</li><li><b>Пробіг</b>: порівнюйте з середнім для такого віку.</li><li><b>Стан кузова й салону</b>: сколи, пошкоджене фарбування, зношені сидіння.</li><li><b>Комплектація</b> та наявність додаткових опцій.</li><li><b>Історія обслуговування</b>: чеки й сервісна книжка додають довіри.</li><li><b>ДТП і ремонти</b>: чесне зазначення зазвичай кращe, ніж «сюрприз» на огляді.</li></ul>"
  "<h2>3. Зробіть діагностику</h2><p>Короткий огляд на СТО (двигун, підвіска, електроніка) допоможе обґрунтувати ціну. Покупці охочіше погоджуються на заявлену суму, коли бачать підтвердження стану.</p>"
  "<h2>4. Закладіть запас на торг</h2><p>Майже кожен покупець торгується. Визначте мінімальну ціну, за яку ви готові продати, і додайте до неї невеликий запас. Не завищуйте суму вдвічі, бо такі оголошення просто ігнорують.</p>"
  "<h2>5. Звіряйте ціну з відгуком ринку</h2><p>Якщо за 1-2 тижні немає дзвінків, імовірно, ціна вища за ринкову або оголошення мало людей бачили. Перше виправляється ціною, друге охопленням: <a href=\"/prodazh-avto-instagram/\">розмістіть авто в соцмережах</a>, де його побачить широка аудиторія.</p>"
  "<p>Читайте також: <a href=\"/blog/yak-sfotografuvaty-avto-dlya-prodazhu/\">Як сфотографувати авто для продажу</a>.</p>"),
 ("chomu-oholoshennia-v-topi-ne-prodaie-avto", "Чому оголошення в «топі» не завжди продає авто", "Чому топ-оголошення не гарантує продаж авто, у чому різниця між дошкою оголошень і продажем через соцмережі та чому реклама в Instagram, Facebook, TikTok і Telegram працює швидше.", "Чому оголошення в «топі» не завжди продає авто",
  "<p>Багато власників думають так: заплачу за «топ», і авто продасться. Іноді це спрацьовує, але часто гроші витрачаються, а дзвінків немає. Розберемося, чому так буває і який підхід до того, щоб продати авто швидко, працює надійніше.</p>"
  "<h2>Що таке «топ» оголошення і як він працює</h2><p>«Топ», або платне просування оголошення, піднімає ваше авто вгору в списку на сайті чи в застосунку дошки оголошень. Він збільшує видимість серед тих, хто вже зайшов на цей майданчик і шукає авто. Просування, як правило, діє обмежений час, а коли воно завершується, оголошення знову опускається в списку, і для повторного піднімання потрібна нова оплата.</p>"
  "<h2>Чому «топ» не гарантує продаж авто</h2><ul><li><b>Аудиторія обмежена майданчиком.</b> Вас бачать лише ті, хто прийшов на цей сайт і шукає саме таке авто.</li><li><b>Конкуренція в топі.</b> Платять багато власників, тож «топ» стає тісним.</li><li><b>Дія тимчасова.</b> Після закінчення оплаченого періоду видимість падає.</li><li><b>Результат залежить від ціни й фото.</b> Якщо ціна завищена, а фото слабкі, навіть топ не принесе дзвінків.</li><li><b>Повторні витрати.</b> Якщо авто не продалось, доводиться платити знову й знову.</li></ul>"
  "<h2>Як працює продаж авто через соцмережі</h2><p>Соцмережі показують оголошення людям, які не шукали авто активно, але бачать у стрічці цікаву пропозицію: на сторінці з великою аудиторією, у відео, у групі авто-ентузіастів. Тому <a href=\"/prodazh-avto-instagram/\">реклама авто в Instagram</a>, <a href=\"/prodazh-avto-facebook/\">у Facebook</a>, <a href=\"/prodazh-avto-tiktok/\">у TikTok</a> і <a href=\"/prodazh-avto-telegram/\">в Telegram</a> дає охоплення одразу після публікації, а не після того, як хтось випадково відкриє потрібну категорію на сайті.</p>"
  "<h2>Як працюємо ми в CARFORSALE.UA</h2><ul><li>Публікуємо авто на власних сторінках: Instagram (25,6 тис. підписників), Facebook, TikTok і Telegram.</li><li>Додаємо оголошення в партнерські спільноти: загальна аудиторія мережі понад 2,27 млн.</li><li>Розміщуємо авто на сайті й у мобільних застосунках.</li><li>Вказуємо в публікації прямий телефон власника, покупці дзвонять без посередників.</li><li>Оплата лише <b>після публікації</b>, коли ми надіслали посилання на пост. Вартість від 350 грн.</li><li>Реклама триває <b>до продажу авто</b>, без щомісячних доплат за «топ».</li></ul>"
  "<h2>Порівняння: «топ» і продаж через соцмережі</h2><div class=\"g2\"><div class=\"card\"><h2>Платний «топ»</h2><ul><li>Видно на одному майданчику</li><li>Діє обмежений час</li><li>Щоб підтримувати позицію, потрібні повторні платежі</li></ul></div><div class=\"card\"><h2>Соцмережі й партнери</h2><ul><li>Охоплення в кількох мережах одночасно</li><li>Реклама до продажу авто</li><li>Оплата після публікації, ціна від 350 грн</li></ul></div></div>"
  "<h2>Що ще впливає на швидкий продаж</h2><p>Жоден канал не замінює правильну ціну й хороші фото. Звірте ціну з ринком (<a href=\"/blog/yak-otsiniti-avto-pered-prodazhem/\">як оцінити авто</a>), зробіть якісні знімки (<a href=\"/blog/yak-sfotografuvaty-avto-dlya-prodazhu/\">поради зі зйомки</a>) і підготуйте <a href=\"/blog/yaki-dokumenty-potribni-dlya-prodazhu-avto/\">документи</a>. Тоді охоплення в соцмережах перетворюється на дзвінки.</p>"
  "<h2>Часті питання</h2><h3>Чи можна продати авто швидко без перекупників?</h3><p>Так: розмістіть оголошення з прямим номером власника в соцмережах і партнерських групах, і покупці телефонуватимуть напряму.</p><h3>Скільки коштує розмістити авто в соцмережах?</h3><p>Базове розміщення у CARFORSALE.UA від 350 грн, оплата після публікації. Деталі на сторінці <a href=\"/tariffs/\">Тарифи</a>.</p><h3>Яка соцмережа найкраща для продажу авто?</h3><p>Найкраще працює поєднання: Instagram і TikTok дають візуальне охоплення, Facebook і Telegram приводять покупців із авто-груп.</p>"),
]
def blog():
    page_links = []
    for slug, title, desc, h1, body in ARTICLES:
        p = f"/blog/{slug}/"
        sch = {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc, "datePublished": DATES.get(slug, ART_DATE), "dateModified": DATES.get(slug, ART_DATE), "inLanguage": "uk",
               "mainEntityOfPage": SITE + p, "image": SITE + "/assets/og.jpg", "author": {"@type": "Organization", "name": "CARFORSALE.UA", "url": SITE + "/"},
               "publisher": {"@type": "Organization", "name": "CARFORSALE.UA", "logo": {"@type": "ImageObject", "url": SITE + "/assets/logo.png"}}}
        page(p, title + (" | CARFORSALE.UA" if len(title) <= 40 else ""), desc, h1, f'<p class="k">Автор: CARFORSALE.UA · Опубліковано <time datetime="{DATES.get(slug, ART_DATE)}">{DATES.get(slug, ART_DATE)[8:]}.{DATES.get(slug, ART_DATE)[5:7]}.{DATES.get(slug, ART_DATE)[:4]}</time></p>{body}<h2>Інші статті</h2><ul>{"".join(f'<li><a href="/blog/{s2}/">{e(h2)}</a></li>' for s2, _t, _d, h2, _b in ARTICLES if s2 != slug)}</ul>{CTA}', [("/blog/", "Блог"), (p, h1)], sch)
        page_links.append((p, h1, desc)); yield p
    p = "/blog/"
    page(p, "Блог про продаж авто: поради та інструкції | CARFORSALE.UA", "Корисні статті про те, як продати авто без перекупників, сфотографувати його та розмістити оголошення в соцмережах.", "Блог про продаж авто",
         "<div class='g2'>" + "".join(f'<a class="card" href="{u}"><h2>{e(t)}</h2><p class="k">{e(d)}</p><span class="btn o">Читати</span></a>' for u, t, d in page_links) + "</div>", [(p, "Блог")]); yield p
def reviews():
    p = "/reviews/"; R = cached("r", "reviews", "select=name,stars,text&active=eq.true&order=sort.asc,id.desc")
    body = "<div class='g2'>" + "".join(f"<div class='card'><h2>{e(r['name'])} {'★' * min(5, max(1, r.get('stars') or 5))}</h2><p>«{e(r['text'])}»</p></div>" for r in R) + "</div>" or "<p>Відгуки зʼявляться незабаром.</p>"
    page(p, "Відгуки клієнтів CARFORSALE.UA про продаж авто", "Реальні відгуки клієнтів, які продали авто через CARFORSALE.UA. Читайте й залишайте свої відгуки.", "Відгуки клієнтів", body + '<p><a class="btn o" href="https://www.google.com/maps/search/?api=1&query=Carforsale.ua+Рівне">Відгуки в Google Maps</a></p>' + CTA, [(p, "Відгуки")]); yield p

def notfound():
    page("/404-tmp/", "Сторінку не знайдено | CARFORSALE.UA", "Такої сторінки немає. Можливо, авто вже продане. Перегляньте каталог або тарифи.", "Сторінку не знайдено",
         "<p>Можливо, посилання застаріло, а авто вже продане й оголошення видалено. Ось куди можна перейти:</p><p><a class='btn' href='/cars/'>Каталог авто</a><a class='btn o' href='/tariffs/'>Тарифи</a><a class='btn o' href='/'>Головна</a></p>", [("/404-tmp/", "404")], lead="", tag="Помилка 404")
    src = os.path.join(OUT, "404-tmp", "index.html"); s = open(src, encoding="utf-8").read()
    s = re.sub(r'<link rel="canonical"[^>]*>', "", s); s = re.sub(r'<script type="application/ld\+json">.*?</script>', "", s, flags=re.S)
    s = s.replace("index,follow,max-image-preview:large", "noindex,follow"); open(os.path.join(OUT, "404.html"), "w", encoding="utf-8").write(s); shutil.rmtree(os.path.join(OUT, "404-tmp"))
INDEXNOW_KEY = "8d6ccb4b9b76464ce699defd6355abf6"
def indexnow(new_urls):
    """Повідомляє Bing та інші пошуковики про нові адреси (IndexNow). Помилки не зупиняють збірку."""
    open(os.path.join(OUT, INDEXNOW_KEY + ".txt"), "w").write(INDEXNOW_KEY)
    if not new_urls or MOCKDATA is not None: return
    body = json.dumps({"host": "carforsaleua.com", "key": INDEXNOW_KEY, "keyLocation": f"{SITE}/{INDEXNOW_KEY}.txt", "urlList": [SITE + u for u in new_urls][:9000]}).encode()
    try:
        r = urllib.request.urlopen(urllib.request.Request("https://api.indexnow.org/IndexNow", data=body, headers={"Content-Type": "application/json; charset=utf-8"}), timeout=20)
        print("IndexNow: надіслано", len(new_urls), "адрес, код", r.status)
    except Exception as ex: print("IndexNow: не вдалося (не критично):", ex)
def fit(*opts, n=60):
    for o in opts:
        if len(o) <= n: return o
    return opts[-1][:n - 1].rsplit(" ", 1)[0] + "…"

SPI = {"year": "<rect x=\"3\" y=\"5\" width=\"18\" height=\"16\" rx=\"2\"/><path d=\"M8 3v4M16 3v4M3 10h18\"/>", "mileage": "<path d=\"M4 18a9 9 0 1 1 16 0\"/><path d=\"M12 14l4-5\"/><circle cx=\"12\" cy=\"14\" r=\"1\"/>", "engine": "<path d=\"M3 11h2M19 11h2M6 8h3l1-2h5l1 2h2v10H6z\"/><path d=\"M10 13h4\"/>", "fuel": "<path d=\"M5 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16M4 21h12M15 9h2a2 2 0 0 1 2 2v5a1.5 1.5 0 0 0 3 0V9l-3-3\"/><path d=\"M8 8h4\"/>", "gearbox": "<circle cx=\"6\" cy=\"6\" r=\"2\"/><circle cx=\"18\" cy=\"6\" r=\"2\"/><circle cx=\"6\" cy=\"18\" r=\"2\"/><path d=\"M6 8v8M18 8v3a2 2 0 0 1-2 2H6\"/>", "drive": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><circle cx=\"12\" cy=\"12\" r=\"3\"/><path d=\"M12 3v6M12 15v6M3 12h6M15 12h6\"/>", "color": "<path d=\"M12 3a9 9 0 1 0 0 18c1.5 0 2-1 1.5-2s0-2 1.5-2h2a4 4 0 0 0 4-4c0-5-4.5-10-9-10z\"/><circle cx=\"8\" cy=\"11\" r=\"1\"/><circle cx=\"12\" cy=\"7.5\" r=\"1\"/><circle cx=\"16\" cy=\"11\" r=\"1\"/>", "vin": "<rect x=\"3\" y=\"6\" width=\"18\" height=\"12\" rx=\"2\"/><path d=\"M7 10v4M10 10v4M13 10v4M17 10v4\"/>", "pin": "<path d=\"M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z\"/><circle cx=\"12\" cy=\"10\" r=\"2.5\"/>"}
SPK = ["Рік", "Пробіг", "Розташування", "Двигун", "Паливо", "Коробка передач", "Привід", "Колір", "VIN"]
SPL = [("Рік", "year", "Рік"), ("Пробіг", "mileage", "Пробіг"), ("Двигун", "engine", "Двигун"), ("Паливо", "fuel", "Паливо"), ("Коробка передач", "gearbox", "Коробка"), ("Привід", "drive", "Привід"), ("Колір", "color", "Колір"), ("VIN", "vin", "VIN")]
def parse_spec(desc):
    """Розбирає опис на характеристики (Рік:, Пробіг: …) і вільний текст власника. Дзеркало JS-функції parseSpec на головній."""
    rx = re.compile(r"^(%s)\s*:\s*(.*)$" % "|".join(SPK), re.I); sp, rest = {}, []
    for line in str(desc or "").split("\n"):
        if not line.strip(): rest.append(""); continue
        for part in re.split(r"(?=(?:%s)\s*:)" % "|".join(SPK), line, flags=re.I):
            m = rx.match(part.strip())
            if m:
                k = next(x for x in SPK if x.lower() == m.group(1).lower())
                if m.group(2).strip(): sp[k] = m.group(2).strip()
            elif part.strip(): rest.append(part.strip())
    return sp, re.sub(r"\n{3,}", "\n\n", "\n".join(rest).strip("\n"))
def norm_km(v):
    v = v.strip().rstrip(".")
    if re.fullmatch(r"\d+([.,]\d+)?", v): return v.replace(",", ".") + " тис. км"
    v = re.sub(r"(\d)\s*тис\.?\s*км\.?", r"\1 тис. км", v, flags=re.I); return re.sub(r"(\d)\s*км\.?$", r"\1 км", v, flags=re.I)
def km_value(v):
    v = v.lower().replace(",", ".")
    if "тис" in v: m = re.search(r"\d+(?:\.\d+)?", v); return int(float(m.group()) * 1000) if m else None
    if "км" in v: d = re.sub(r"\D", "", v); return int(d) if d else None
    return int(float(v) * 1000) if re.fullmatch(r"\d+(\.\d+)?", v.strip()) else None
def fmt_price(p):
    p = str(p or "").strip(); dg = re.sub(r"\D", "", p)
    if not dg: return p
    cur = "€" if "€" in p else "₴" if ("₴" in p or "грн" in p.lower()) else "$"
    return f"{int(dg):,}".replace(",", "\u00a0") + "\u00a0" + cur
def tile(key, label, val): return f'<div class="sp1{" v" if key == "vin" else ""}"><i><svg viewBox="0 0 24 24">{SPI[key]}</svg></i><div><small>{e(label)}</small><span>{e(val)}</span></div></div>'
def cars_pages(cars):
    urls, cards = [], []
    for c in cars:
        p = f"/cars/{c['id']}-{slug(c['title'])}/"; img = c.get("image") or ""; img = img if img.startswith("http") else (SITE + "/" + img.lstrip("/") if img else "")
        pr = re.sub(r"[^\d]", "", str(c.get("price") or "")); cur = "USD" if "$" in str(c.get("price")) else "UAH"
        ph = re.sub(r"[^\d+]", "", str(c.get("phone") or "")); city = re.sub(r"\s*\(.*", "", str(c.get("city") or "")).replace("м.", "").strip()
        sp, rest = parse_spec(c.get("description")); pf = fmt_price(c.get("price")).replace("\u00a0", " ")
        loc = str(c.get("city") or sp.get("Розташування") or ""); locline = ("Продаж: " + loc if re.search("обл", loc, re.I) else "Продаж у м. " + loc) if loc else ""
        tiles = "".join(tile(k2, lab, norm_km(sp[k]) if k == "Пробіг" else sp[k]) for k, k2, lab in SPL if sp.get(k))
        txt = "".join(f"<p>{e(l)}</p>" for l in rest.split("\n") if l.strip())
        facts = ", ".join(x for x in [(sp.get("Рік", "") + " р.") if sp.get("Рік") else "", norm_km(sp["Пробіг"]) if sp.get("Пробіг") else "", sp.get("Двигун", ""), sp.get("Коробка передач", "")] if x)
        short = (facts or re.sub(r"\s+", " ", rest)[:110].strip()).rstrip(".")
        body = ('<div class="cp"><div class="cimg">' + (f'<img src="{e(img)}" alt="{e(c["title"])} — продаж {e(city)}" width="900" height="675" fetchpriority="high">' if img else "") + '</div><div class="cinfo">'
                + (f'<div class="cpr">{e(pf)}</div>' if pr else "") + (f'<div class="cloc"><svg viewBox="0 0 24 24">{SPI["pin"]}</svg><span>{e(locline)}</span></div>' if locline else "")
                + (f'<div class="spec">{tiles}</div>' if tiles else "") + f'<p><a class="btn" href="tel:{e(ph)}">Зателефонувати {e(c.get("owner"))}</a><a class="btn o" href="/cars/">Усі авто</a></p></div></div>'
                + (f'<h2>Опис від власника</h2><div class="cdesc">{txt}</div>' if txt else "") + where_html(c["id"]))
        sch = None
        if pr:
            sch = {"@context": "https://schema.org", "@type": "Car", "name": c["title"], "image": img, "description": short, "offers": {"@type": "Offer", "price": pr, "priceCurrency": cur, "availability": "https://schema.org/InStock", "url": SITE + p}}
            if re.fullmatch(r"(19|20)\d\d", sp.get("Рік", "")): sch["vehicleModelDate"] = sp["Рік"]
            if sp.get("Пробіг") and km_value(norm_km(sp["Пробіг"])) is not None: sch["mileageFromOdometer"] = {"@type": "QuantitativeValue", "value": km_value(norm_km(sp["Пробіг"])), "unitCode": "KMT"}
            for k, prop in (("Колір", "color"), ("Коробка передач", "vehicleTransmission"), ("Привід", "driveWheelConfiguration"), ("Паливо", "fuelType")):
                if sp.get(k): sch[prop] = sp[k]
            if sp.get("Двигун"): sch["vehicleEngine"] = {"@type": "EngineSpecification", "name": sp["Двигун"]}
        page(p, fit(f"Купити {c['title']} {city} — {pf} | CARFORSALE.UA", f"Купити {c['title']} {city} — {pf}", f"{c['title']} — {pf} | CARFORSALE.UA", f"{c['title']} — {pf}", c['title']), f"Продаж {c['title']}, {city}, {pf}. {short}. Прямий телефон власника без посередників.", c["title"], body, [("/cars/", "Авто"), (p, c["title"])], sch, img or None)
        urls.append(p); cards.append(f'<a class="c" href="{p}"><img src="{e(img)}" alt="{e(c["title"])}" loading="lazy" width="300" height="300"><b>{e(c["title"])}</b><span><b style="display:inline;color:#ff3b47">{e(pf)}</b> · {e(c.get("city"))}</span></a>')
    os.makedirs(os.path.join(OUT, "cars"), exist_ok=True)
    json.dump({str(c["id"]): u for c, u in zip(cars, urls)}, open(os.path.join(OUT, "cars", "pages.json"), "w"), ensure_ascii=False)
    page("/cars/", "Купити авто від власника в Україні без посередників | CARFORSALE.UA", "Актуальні оголошення про продаж авто від власників по всій Україні. Прямі телефони без комісій і посередників.", "Авто у продажу без посередників",
         f'<div class="g">{"".join(cards)}</div>' if cards else "<p>Оголошення зʼявляться незабаром.</p>", [("/cars/", "Авто")]); return ["/cars/"] + urls

if __name__ == "__main__":
    cars = load_cars(); shutil.rmtree(os.path.join(OUT, "cars"), ignore_errors=True)  # видалені авто зникають
    sm = os.path.join(OUT, "sitemap.xml"); old = set(re.findall(r"<loc>https://carforsaleua.com(/[^<]*)</loc>", open(sm, encoding="utf-8").read())) if os.path.exists(sm) else set()
    urls = ["/"] + list(services()) + list(blog()) + list(reviews()) + cars_pages(cars); today = datetime.date.today().isoformat()
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    notfound(); indexnow([u for u in urls if u not in old])
    print(f"OK: {len(cars)} авто, {len(urls)} URL у sitemap")
