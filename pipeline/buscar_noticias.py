"""Paso 1 del pipeline: junta titulares de varias fuentes, agrupa los que hablan de lo mismo,
aplica la línea editorial y deja las 20 mejores candidatas en noticias/candidatas_<fecha>.json.
No usa IA. Uso: python -I buscar_noticias.py
"""
import json, os, re, time, html, datetime as dt
import urllib.request, urllib.parse
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "noticias")
UA = {"User-Agent": "Mozilla/5.0 (CanalNoticias research bot)"}

def gnews(q, lang):
    hl, gl, ceid = ("en-US", "US", "US:en") if lang == "en" else ("es-419", "MX", "MX:es-419")
    return f"https://news.google.com/rss/search?q={urllib.parse.quote(q + ' when:1d')}&hl={hl}&gl={gl}&ceid={ceid}"

FUENTES = [  # (nombre, url, peso, idioma)
    ("UPI Odd News", "https://rss.upi.com/news/odd_news.rss", 1.4, "en"),
    ("Sky News Strange", "https://feeds.skynews.com/feeds/rss/strange.xml", 1.3, "en"),
    ("Reddit nottheonion", "https://www.reddit.com/r/nottheonion/top/.rss?t=day", 1.5, "en"),
    ("Google News bizarre", gnews("bizarre OR weird OR unusual OR viral", "en"), 1.0, "en"),
    ("Google News record", gnews("world record OR strange discovery OR invention", "en"), 1.0, "en"),
    ("Google News insólito", gnews("insólito OR curioso OR viral OR increíble", "es"), 1.0, "es"),
]
TRENDS = ["https://trends.google.com/trending/rss?geo=US", "https://trends.google.com/trending/rss?geo=MX"]

# línea editorial (ver ESTRATEGIA_NOTICIAS.md): lo que NO cubrimos
PROHIBIDO = r"\b(dies|died|dead|death|killed|kill|murder|shooting|shot|suicide|war|bomb|terror|rape|abuse|massacre|" \
            r"election|trump|biden|harris|gaza|israel|ukraine|russia|hamas|muere|murió|muerto|muerte|asesin|tiroteo|" \
            r"guerra|suicid|violaci|abuso|elecci|crash victims|funeral|cancer)\b"
DEPORTE = r"\b(gol|goles|partido|campeón|campeonato|torneo|liga|fútbol|futbol|nba|nfl|wta|atp|season|playoff|match|" \
          r"inter miami|boca|river|rosario central|tabla anual|title race|quarterback|stadium|estadio|touchdown|pregame|" \
          r"win against|nuggets|pacers|76ers|bayern|lebron|caitlin clark|fallon|scores on|coach)\b"
PLUS = r"\b(record|robot|invent|discover|weird|strange|bizarre|animal|cat|dog|giant|tiny|world's|first|ai|alien|" \
       r"récord|robot|invent|descubr|raro|extraño|animal|gato|perro|gigante|primer|mundial)\b"

def fetch(url):
    try:
        return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20).read()
    except Exception as e:
        print("  ! no se pudo leer", url[:70], str(e)[:60]); return b""

def items(xml_bytes):
    if not xml_bytes: return []
    try: root = ET.fromstring(xml_bytes)
    except ET.ParseError: return []
    out = []
    for it in root.iter():
        tag = it.tag.split("}")[-1]
        if tag not in ("item", "entry"): continue
        def g(*names):  # primer hijo que exista (ojo: un Element sin hijos es "falso", no usar `or`)
            for name in names:
                for c in it:
                    if c.tag.split("}")[-1] == name: return c
            return None
        t = g("title"); l = g("link"); d = g("pubDate", "published", "updated"); s = g("description", "summary", "content")
        link = (l.get("href") if l is not None and l.get("href") else (l.text if l is not None else "")) or ""
        when = None
        if d is not None and d.text:
            try: when = parsedate_to_datetime(d.text)
            except Exception:
                try: when = dt.datetime.fromisoformat(d.text.replace("Z", "+00:00"))
                except Exception: when = None
        title = html.unescape(re.sub(r"<[^>]+>", "", t.text or "")).strip() if t is not None else ""
        summ = html.unescape(re.sub(r"<[^>]+>", " ", (s.text or "") if s is not None else ""))
        summ = re.sub(r"\s+", " ", summ).strip()[:400]
        if title: out.append({"titulo": title, "url": link.strip(), "fecha": when.isoformat() if when else None, "resumen": summ})
    return out

STOP = set("the a an of to in on for and with at from by is are was were be this that it its as after over into new man woman "
           "el la los las de del en un una y que por con para se su al es".split())
def toks(s):
    return {w for w in re.findall(r"[a-záéíóúñü0-9']+", s.lower()) if len(w) > 2 and w not in STOP}

def main():
    os.makedirs(OUT, exist_ok=True)
    ahora = dt.datetime.now(dt.timezone.utc)
    todas = []
    for nombre, url, peso, lang in FUENTES:
        its = items(fetch(url)); print(f"{nombre}: {len(its)}")
        for it in its: it.update(fuente=nombre, peso=peso, idioma=lang); todas.append(it)
        time.sleep(1)
    tendencias = set()
    for u in TRENDS:
        for it in items(fetch(u)): tendencias |= toks(it["titulo"])
    # Google News pone " - Medio" al final del título
    for it in todas:
        it["titulo_limpio"] = re.sub(r"\s+-\s+[^-]{2,40}$", "", it["titulo"])
        it["tk"] = toks(it["titulo_limpio"])
    # agrupar historias parecidas (Jaccard de palabras)
    grupos = []
    for it in todas:
        for g in grupos:
            inter = len(it["tk"] & g["tk"]); uni = len(it["tk"] | g["tk"]) or 1
            if inter / uni >= .34 or inter >= 4:
                g["items"].append(it); g["tk"] |= it["tk"]; break
        else:
            grupos.append({"items": [it], "tk": set(it["tk"])})
    cands = []
    for g in grupos:
        txt = " ".join(i["titulo_limpio"] + " " + i["resumen"] for i in g["items"]).lower()
        if re.search(PROHIBIDO, txt): continue
        fechas = [dt.datetime.fromisoformat(i["fecha"]) for i in g["items"] if i["fecha"]]
        horas = min(((ahora - f).total_seconds() / 3600 for f in fechas), default=48)
        if horas > 72: continue
        fuentes = {i["fuente"] for i in g["items"]}
        score = sum(i["peso"] for i in g["items"]) + .8 * (len(fuentes) - 1)
        score += .6 * len(g["tk"] & tendencias) + .5 * len(re.findall(PLUS, txt))
        score *= 1.0 if horas < 24 else .6
        if re.search(DEPORTE, txt): score *= .35   # el deporte clickbait no es nuestro nicho
        best = max(g["items"], key=lambda i: i["peso"])
        cands.append({"titulo": best["titulo_limpio"], "puntaje": round(score, 2), "horas": round(horas, 1),
                      "fuentes": sorted(fuentes), "enlaces": [i["url"] for i in g["items"]][:4],
                      "resumen": best["resumen"], "idioma": best["idioma"]})
    cands.sort(key=lambda c: -c["puntaje"])
    fecha = ahora.strftime("%Y-%m-%d")
    path = os.path.join(OUT, f"candidatas_{fecha}.json")
    json.dump(cands[:20], open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"\n{len(todas)} titulares, {len(grupos)} historias, {len(cands)} pasan el filtro -> {path}")
    for c in cands[:20]: print(f"{c['puntaje']:5} | {c['horas']:4}h | {len(c['fuentes'])} fuentes | {c['titulo'][:90]}")

if __name__ == "__main__":
    main()
