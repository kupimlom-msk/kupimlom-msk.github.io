import re, json, datetime, requests
from bs4 import BeautifulSoup

with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

m = re.search(r"const priceData=(\[.*?\]);", html)
if not m:
    exit(0)

data = json.loads(m.group(1))
headers = {"User-Agent": "Mozilla/5.0"}

for cat, slug, ico, items in data:
    try:
        r = requests.get("https://kupimlom-24.ru" + slug, headers=headers, timeout=15)
        if r.status_code != 200:
            continue
        soup = BeautifulSoup(r.text, "html.parser")
        for item in items:
            name = item[0]
            clean_name = name.split("•")[0].strip()
            for tr in soup.find_all("tr"):
                t = tr.get_text(" ", strip=True)
                if clean_name.lower() in t.lower():
                    prices = re.findall(r"\d[\d\s]*[.,]?\d*\s*₽/[а-яА-Яa-zA-Z]+", t)
                    if prices:
                        item[1] = prices[0].strip()
                        if len(item) > 2 and len(prices) > 1:
                            item[2] = prices[1].strip()
                    break
    except Exception:
        pass

new_json = json.dumps(data, ensure_ascii=False)
html = html[:m.start(1)] + new_json + html[m.end(1):]

for cat, slug, ico, items in data:
    for item in items:
        name, price = item[0], item[1]
        pattern = re.compile(r"(<h3>" + re.escape(name) + r"</h3>\s*<strong>)([^<]+)(</strong>)")
        html = pattern.sub(r"\g<1>" + price + r"\g<3>", html)
        if len(item) > 2:
            used_p = item[2]
            u_pat = re.compile(r"(<h3>" + re.escape(name) + r"</h3>\s*<strong>[^<]+</strong>\s*<small>Б/У:\s*)([^<]+)(</small>)")
            html = u_pat.sub(r"\g<1>" + used_p + r"\g<3>", html)

today = datetime.datetime.now().strftime("%d.%m.%Y")
html = re.sub(r"на \d{2}\.\d{2}\.\d{4}", f"на {today}", html)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)html = html.replace("+7 901 353-54-04", "+7 926 474-11-00").replace("tel:+79013535404", "tel:+79264741100").replace('"telephone":"+79013535404"', '"telephone":"+79264741100"')
with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)


