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

GTAG = '<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-K22G6B4P"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("js",new Date());</script>'
CSS = """:root{color-scheme:dark;--r:#e11d2a;--m:#a9a9b4}*{box-sizing:border-box}body{margin:0;background:#0a0a0b;color:#fff;font:16px/1.6 Inter,system-ui,sans-serif}
a{color:#fff}header,footer{padding:16px 5%;display:flex;flex-wrap:wrap;gap:8px 20px;align-items:center;border-bottom:1px solid #222}footer{border:0;border-top:1px solid #222;color:var(--m);margin-top:48px}
header b{font-size:20px;margin-right:auto}nav a{margin-right:16px;text-decoration:none;color:var(--m)}nav a:hover{color:#fff}main{max-width:920px;margin:0 auto;padding:24px 5%}
h1{font-size:clamp(26px,4vw,40px);line-height:1.15}h2{margin-top:32px}.bc{color:var(--m);font-size:14px}.bc a{color:var(--m)}.btn{display:inline-block;background:var(--r);color:#fff;padding:12px 22px;border-radius:99px;text-decoration:none;font-weight:700;margin:6px 8px 6px 0}
.btn.o{background:none;border:1px solid #444}img{max-width:100%;height:auto;border-radius:12px}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px}.c{background:#131316;border-radius:14px;padding:12px;text-decoration:none}
.c b{display:block;margin-top:8px}.c span{color:var(--m);font-size:14px}.k{color:var(--m)}"""
NAV = [("/cars/", "Авто"), ("/prodazh-avto-instagram/", "Instagram"), ("/prodazh-avto-facebook/", "Facebook"), ("/prodazh-avto-telegram/", "Telegram"), ("/prodazh-avto-tiktok/", "TikTok"), ("/tariffs/", "Тарифи"), ("/blog/", "Блог"), ("/reviews/", "Відгуки"), ("/faq/", "Питання"), ("/about/", "Про нас")]
def page(path, title, desc, h1, body, crumbs, schema=None, img=None):
    url = SITE + path; img = img or SITE + "/assets/og.jpg"
    bc = ' › '.join(f'<a href="{u}">{e(n)}</a>' for u, n in [("/", "Головна")] + crumbs[:-1]) + (" › " if len(crumbs) > 1 else "") + e(crumbs[-1][1])
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (u, n) in enumerate([("/", "Головна")] + crumbs)]}] + ([schema] if schema else [])
    d = os.path.join(OUT, path.strip("/")); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(f"""<!DOCTYPE html><html lang="uk"><head>{GTAG}<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{e(img)}"><meta property="og:locale" content="uk_UA"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.png"><style>{CSS}</style><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head><body>
<header><b><a href="/" style="text-decoration:none">CAR<span style="color:var(--r)">FOR</span>SALE.UA</a></b><nav>{''.join(f'<a href="{u}">{n}</a>' for u, n in NAV)}</nav></header>
<main><p class="bc">{bc}</p><h1>{e(h1)}</h1>{body}</main>
<footer><span>© CARFORSALE.UA · <a href="tel:+380731063852">+380 73 106 38 52</a> · <a href="mailto:carforsaleua@gmail.com">carforsaleua@gmail.com</a></span></footer></body></html>""")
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

CTA = '<p><a class="btn" href="https://t.me/Mr_carforsale">Розмістити оголошення</a><a class="btn o" href="/tariffs/">Тарифи</a></p>'
SERV = {  # (path, title, desc, h1, [(h2, text)], крихта)
 "instagram": ("Instagram", "25,6 тис. підписників", "Instagram-сторінка carforsale.ua_online має 25,6 тис. підписників і близько 1,4 млн переглядів за 30 днів."),
 "facebook": ("Facebook", "21 тис. читачів", "Сторінка Carforsale.ua у Facebook налічує 21 тис. читачів. Оголошення бачать власники й покупці авто з усієї України."),
 "telegram": ("Telegram", "канал CAR FOR SALE || UA", "Telegram-канал t.me/carforsaleua публікує оголошення про продаж авто з фото та прямим номером власника."),
 "tiktok": ("TikTok", "33,3 тис. вподобань", "У TikTok @car.forsale ми публікуємо відеоогляди й фото-оголошення, які набирають перегляди без реклами."),
}
def services():
    for k, (name, fact, extra) in SERV.items():
        p = f"/prodazh-avto-{k}/"
        body = (f"<p>{e(extra)} Ми беремо на себе банер і публікацію: ви надсилаєте фото й опис, а покупці телефонують напряму власнику.</p>"
                f"<h2>Як ми продаємо авто через {name}</h2><p>Оголошення виходить у форматі, який підходить саме для {name}, з номером телефону, ціною та містом. Реклама триває до продажу авто, ліміту днів немає.</p>"
                "<h2>Скільки це коштує</h2><p>Від 350 ₴. Оплата лише після того, як ми опублікували оголошення й надіслали вам посилання.</p>" + partners_html() + CTA +
                '<h2>Інші майданчики</h2><p>' + ' · '.join(f'<a href="/prodazh-avto-{o}/">{SERV[o][0]}</a>' for o in SERV if o != k) + ' · <a href="/cars/">Авто в продажу</a></p>')
        page(p, f"Продаж авто через {name} в Україні | CARFORSALE.UA", f"Продаж авто через {name} без посередників: {fact}. Оплата від 350 грн лише після публікації.", f"Продаж авто через {name} без посередників", body, [(p, f"Продаж через {name}")])
        yield p
    p = "/tariffs/"
    T = get("tariffs", "select=*&active=eq.true&order=sort.asc,id.asc"); S = {r["key"]: r["value"] for r in get("settings", "select=key,value")}
    fill = lambda t: re.sub(r"\{(\w+)\}", lambda m: str(S.get(m.group(1), "")), str(t or ""))
    tb = "".join(f"<h2>{e(t['name'])} — {e(fill(t.get('price')))}</h2><p class='k'>{e(fill(t.get('subtitle')))}</p><ul>" + "".join(f"<li>{e(x.strip().lstrip('+').strip())}</li>" for x in fill(t.get('features')).split("\n") if x.strip()) + "</ul>" for t in T)
    page(p, "Тарифи на продаж авто в соцмережах — від 350 грн | CARFORSALE.UA", "Скільки коштує реклама авто в Instagram, Facebook, TikTok і Telegram: від 350 грн, оплата тільки після публікації.", "Тарифи на розміщення авто",
         (tb or "<ul><li><b>350 ₴</b> — 4 тематичні майданчики</li><li><b>+150 ₴</b> — ще 10 груп партнерів</li><li><b>+150 ₴</b> — ще 15 груп і сайт</li></ul>") + "<p>Ви платите лише після публікації, коли ми надіслали вам посилання. Реклама триває до продажу авто.</p>" + CTA, [(p, "Тарифи")]); yield p
    p = "/faq/"
    S2 = {r["key"]: r["value"] for r in cached("s", "settings", "select=key,value")}
    f2 = lambda t: re.sub(r"\{(\w+)\}", lambda m: str(S2.get(m.group(1), "")), str(t or ""))
    F = [(f2(r["question"]), f2(r["answer"])) for r in cached("f", "faq", "select=question,answer&active=eq.true&order=sort.asc,id.asc") if r.get("question")]
    if F:
        fs = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in F]}
        page(p, "Питання та відповіді про продаж авто в соцмережах | CARFORSALE.UA", "Відповіді на часті питання: коли платити, на який термін публікується оголошення, хто дзвонить покупцям і чим відрізняються тарифи.", "Питання та відповіді",
             "".join(f"<h2>{e(q)}</h2><p>{e(a)}</p>" for q, a in F) + CTA, [(p, "Питання")], fs); yield p
    p = "/about/"
    page(p, "Про CARFORSALE.UA — онлайн авторинок України", "CARFORSALE.UA — український проєкт продажу авто через соцмережі. Засновник Роман Драпак. Бізнес розташований у Рівному.", "Про CARFORSALE.UA",
         "<p>Проєкт український і розвивається своїми силами. Засновник — Роман Драпак. Ми будуємо чесну альтернативу великим авторинкам: без прихованих комісій і посередників.</p><p>Адреса: вул. Соборна, Рівне. Працюємо по всій Україні.</p>" + partners_html() + CTA, [(p, "Про нас")]); yield p


ART_DATE = "2026-12-10"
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
]
def blog():
    page_links = []
    for slug, title, desc, h1, body in ARTICLES:
        p = f"/blog/{slug}/"
        sch = {"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc, "datePublished": ART_DATE, "dateModified": ART_DATE, "inLanguage": "uk",
               "mainEntityOfPage": SITE + p, "image": SITE + "/assets/og.jpg", "author": {"@type": "Organization", "name": "CARFORSALE.UA", "url": SITE + "/"},
               "publisher": {"@type": "Organization", "name": "CARFORSALE.UA", "logo": {"@type": "ImageObject", "url": SITE + "/assets/logo.png"}}}
        page(p, f"{title} | CARFORSALE.UA", desc, h1, f'<p class="k">Автор: CARFORSALE.UA · Опубліковано <time datetime="{ART_DATE}">10.12.2026</time></p>{body}{CTA}', [("/blog/", "Блог"), (p, h1)], sch)
        page_links.append((p, h1, desc)); yield p
    p = "/blog/"
    page(p, "Блог про продаж авто: поради та інструкції | CARFORSALE.UA", "Корисні статті про те, як продати авто без перекупників, сфотографувати його та розмістити оголошення в соцмережах.", "Блог про продаж авто",
         "".join(f'<h2><a href="{u}">{e(t)}</a></h2><p>{e(d)}</p>' for u, t, d in page_links), [(p, "Блог")]); yield p
def reviews():
    p = "/reviews/"; R = cached("r", "reviews", "select=name,stars,text&active=eq.true&order=sort.asc,id.desc")
    body = "".join(f"<h2>{e(r['name'])} {'★' * min(5, max(1, r.get('stars') or 5))}</h2><p>«{e(r['text'])}»</p>" for r in R) or "<p>Відгуки зʼявляться незабаром.</p>"
    page(p, "Відгуки клієнтів CARFORSALE.UA про продаж авто", "Реальні відгуки клієнтів, які продали авто через CARFORSALE.UA. Читайте й залишайте свої відгуки.", "Відгуки клієнтів", body + '<p><a class="btn o" href="https://www.google.com/maps/search/?api=1&query=Carforsale.ua+Рівне">Відгуки в Google Maps</a></p>' + CTA, [(p, "Відгуки")]); yield p

def cars_pages(cars):
    urls, cards = [], []
    for c in cars:
        p = f"/cars/{c['id']}-{slug(c['title'])}/"; img = c.get("image") or ""; img = img if img.startswith("http") else (SITE + "/" + img.lstrip("/") if img else "")
        pr = re.sub(r"[^\d]", "", str(c.get("price") or "")); cur = "USD" if "$" in str(c.get("price")) else "UAH"
        ph = re.sub(r"[^\d+]", "", str(c.get("phone") or "")); city = re.sub(r"\s*\(.*", "", str(c.get("city") or "")).replace("м.", "").strip()
        txt = "".join(f"<p>{e(l)}</p>" for l in str(c.get("description") or "").split("\n") if l.strip())
        short = re.sub(r"\s+", " ", str(c.get("description") or ""))[:110].strip()
        body = (f'<img src="{e(img)}" alt="{e(c["title"])} — продаж {e(city)}" width="900" height="900" fetchpriority="high"><p><b>{e(c.get("price"))}</b> · {e(c.get("city"))}</p>{txt}' + where_html(c['id']) +
                f'<p><a class="btn" href="tel:{e(ph)}">Зателефонувати {e(c.get("owner"))}</a><a class="btn o" href="/cars/">Усі авто</a></p>')
        sch = {"@context": "https://schema.org", "@type": "Car", "name": c["title"], "image": img, "description": short, "offers": {"@type": "Offer", "price": pr, "priceCurrency": cur, "availability": "https://schema.org/InStock", "url": SITE + p}} if pr else None
        page(p, f"Купити {c['title']} {city} — {c.get('price')} | CARFORSALE.UA", f"Продаж {c['title']}, {city}, {c.get('price')}. {short}. Прямий телефон власника без посередників.", f"{c['title']} — {c.get('price')}", body, [("/cars/", "Авто"), (p, c["title"])], sch, img or None)
        urls.append(p); cards.append(f'<a class="c" href="{p}"><img src="{e(img)}" alt="{e(c["title"])}" loading="lazy" width="300" height="300"><b>{e(c["title"])}</b><span>{e(c.get("price"))} · {e(c.get("city"))}</span></a>')
    os.makedirs(os.path.join(OUT, "cars"), exist_ok=True)
    json.dump({str(c["id"]): u for c, u in zip(cars, urls)}, open(os.path.join(OUT, "cars", "pages.json"), "w"), ensure_ascii=False)
    page("/cars/", "Купити авто від власника в Україні без посередників | CARFORSALE.UA", "Актуальні оголошення про продаж авто від власників по всій Україні. Прямі телефони без комісій і посередників.", "Авто у продажу без посередників",
         f'<div class="g">{"".join(cards)}</div>' if cards else "<p>Оголошення зʼявляться незабаром.</p>", [("/cars/", "Авто")]); return ["/cars/"] + urls

if __name__ == "__main__":
    cars = load_cars(); shutil.rmtree(os.path.join(OUT, "cars"), ignore_errors=True)  # видалені авто зникають
    urls = ["/"] + list(services()) + list(blog()) + list(reviews()) + cars_pages(cars); today = datetime.date.today().isoformat()
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    print(f"OK: {len(cars)} авто, {len(urls)} URL у sitemap")
