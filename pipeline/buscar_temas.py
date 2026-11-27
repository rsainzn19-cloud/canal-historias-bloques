"""Buscador de temas "×normal": encuentra los videos que rindieron muy por encima de lo normal de su propio canal.

Para cada canal de temas/canales.txt baja la lista de sus últimos Shorts y videos (sin descargar nada pesado),
calcula lo normal del canal (mediana de vistas, aparte para Shorts y para videos largos) y la razón
vistas ÷ normal de cada uno. Un ×10 en un canal chico dice más del tema que 1 M en un canal gigante.

Uso:
  python -I buscar_temas.py                         # revisa canales.txt
  python -I buscar_temas.py --descubrir "historia real animada;invention story shorts"
                                                    # busca canales nuevos con esas búsquedas y los incluye en esta corrida
  python -I buscar_temas.py --subs 10               # además baja la transcripción de los 10 mejores
  opciones: --minimo 3 (razón mínima)  --vistas 100000 (vistas mínimas)  --ultimos 60 (videos por pestaña)
            --refrescar (ignora el caché de 24 h)  --agregar (guarda los canales descubiertos en canales.txt)
            --normal-min 10000 (canales con mediana menor no cuentan)  --apariciones 2 (veces que un canal debe salir en las búsquedas)

Salida: temas/temas_<fecha>.md (tabla para leer) y temas/temas_<fecha>.json (para el modelo que escribe guiones).
"""
import argparse, datetime, json, os, re, statistics, sys, time
import yt_dlp

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "temas"); CACHE = os.path.join(DIR, "cache"); SUBS = os.path.join(DIR, "subs")
for d in (DIR, CACHE, SUBS): os.makedirs(d, exist_ok=True)


class _Mudo:   # yt-dlp avisa "este canal no tiene pestaña de Shorts/videos"; no es un error para nosotros
    def debug(self, m): pass
    def info(self, m): pass
    def warning(self, m): pass
    def error(self, m): pass


def ydl(**extra):
    return yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "noprogress": True, "logger": _Mudo(), "extract_flat": "in_playlist",
                             "skip_download": True, "ignoreerrors": True, **extra})


def leer_canales():
    out = []
    for l in open(os.path.join(DIR, "canales.txt"), encoding="utf-8"):
        l = l.split("#", 1)[0].strip()
        if l: out.append(l)
    return out


def url_canal(c):
    if c.startswith("http"): return c.rstrip("/")
    return "https://www.youtube.com/" + (c if c.startswith("@") else "@" + c)


def clave(c): return re.sub(r"[^\w.-]", "_", url_canal(c).split("youtube.com/")[-1])


def listar(canal, ultimos, refrescar):
    """Lista Shorts y videos del canal, con caché de 24 h."""
    p = os.path.join(CACHE, clave(canal) + ".json")
    if not refrescar and os.path.exists(p) and time.time() - os.path.getmtime(p) < 86400:
        return json.load(open(p, encoding="utf-8"))
    base = url_canal(canal); res = {"canal": canal, "nombre": None, "subs": None, "items": []}
    for tab, tipo in (("shorts", "short"), ("videos", "video")):
        with ydl(playlistend=ultimos) as y:
            info = y.extract_info(f"{base}/{tab}", download=False)
        if not info: continue
        res["nombre"] = res["nombre"] or info.get("channel") or info.get("uploader") or info.get("title")
        res["subs"] = res["subs"] or info.get("channel_follower_count")
        for pos, e in enumerate(info.get("entries") or []):
            if not e or not e.get("id"): continue
            res["items"].append({"id": e["id"], "tipo": tipo, "titulo": e.get("title") or "", "vistas": e.get("view_count"),
                                 "dur": e.get("duration"), "pos": pos})
    json.dump(res, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return res


def descubrir(consultas, por_consulta=40):
    """Canales que aparecen en búsquedas de YouTube (Shorts incluidos)."""
    vistos = {}
    for q in consultas:
        with ydl() as y:
            info = y.extract_info(f"ytsearch{por_consulta}:{q}", download=False)
        for e in (info or {}).get("entries") or []:
            if not e: continue
            cid = e.get("channel_url") or (("https://www.youtube.com/channel/" + e["channel_id"]) if e.get("channel_id") else None)
            if cid: vistos.setdefault(cid, {"nombre": e.get("channel") or e.get("uploader"), "consulta": q, "n": 0})["n"] += 1
    return vistos


def puntuar(res, minimo, vistas_min, normal_min):
    out = []
    for tipo in ("short", "video"):
        its = [i for i in res["items"] if i["tipo"] == tipo and isinstance(i["vistas"], int)]
        if len(its) < 6: continue   # con muy pocos videos no hay "normal" confiable
        normal = statistics.median(i["vistas"] for i in its) or 1
        if normal < normal_min: continue   # canal diminuto: un golpe de suerte da razones absurdas (×10,000)
        for i in its:
            r = i["vistas"] / normal
            if r >= minimo and i["vistas"] >= vistas_min:
                url = f"https://www.youtube.com/{'shorts/' if tipo == 'short' else 'watch?v='}{i['id']}"
                out.append({**i, "razon": round(r, 1), "normal": int(normal), "canal": res["nombre"] or res["canal"],
                            "subs_canal": res["subs"], "url": url})
    return out


def transcribir(it):
    """Baja subtítulos automáticos y los deja como texto plano en temas/subs/<id>.txt."""
    dest = os.path.join(SUBS, it["id"] + ".txt")
    if os.path.exists(dest): return dest
    tmpl = os.path.join(SUBS, it["id"])
    with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "noprogress": True, "logger": _Mudo(), "skip_download": True, "writeautomaticsub": True, "writesubtitles": True,
                           "subtitleslangs": ["es-orig", "en-orig", "es", "en"], "subtitlesformat": "vtt", "outtmpl": tmpl, "ignoreerrors": True}) as y:
        y.download([it["url"]])
    vtts = sorted((f for f in os.listdir(SUBS) if f.startswith(it["id"]) and f.endswith(".vtt")), key=lambda f: "orig" not in f)
    if not vtts: return None
    vistos, txt = set(), []
    for l in open(os.path.join(SUBS, vtts[0]), encoding="utf-8"):
        l = re.sub(r"<[^>]+>", "", l).strip()
        if not l or "-->" in l or l in vistos or l.startswith(("WEBVTT", "Kind:", "Language:")): continue
        vistos.add(l); txt.append(l)
    open(dest, "w", encoding="utf-8").write(" ".join(txt))
    for f in vtts: os.remove(os.path.join(SUBS, f))
    return dest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--descubrir", default=""); ap.add_argument("--agregar", action="store_true")
    ap.add_argument("--subs", type=int, default=0); ap.add_argument("--minimo", type=float, default=3)
    ap.add_argument("--vistas", type=int, default=100000); ap.add_argument("--ultimos", type=int, default=60)
    ap.add_argument("--refrescar", action="store_true"); ap.add_argument("--normal-min", type=int, default=10000)
    ap.add_argument("--apariciones", type=int, default=2)
    a = ap.parse_args()
    canales = leer_canales(); n_lista = len(canales)
    if a.descubrir:
        nuevos = descubrir([q.strip() for q in a.descubrir.split(";") if q.strip()])
        conocidos = {url_canal(c).lower() for c in canales}
        # un canal que sale una sola vez en 40 resultados suele ser ruido (marcas, tutoriales); pedimos que se repita
        extra = [u for u, d in sorted(nuevos.items(), key=lambda kv: -kv[1]["n"]) if u.lower() not in conocidos and d["n"] >= a.apariciones]
        print(f"descubiertos {len(extra)} canales nuevos:")
        for u in extra: print(f"   {nuevos[u]['nombre']}  ({nuevos[u]['n']} resultados, '{nuevos[u]['consulta']}')  {u}")
        canales += extra
        if a.agregar and extra:
            with open(os.path.join(DIR, "canales.txt"), "a", encoding="utf-8") as f:
                for u in extra: f.write(f"{u}   # {nuevos[u]['nombre']} (descubierto: {nuevos[u]['consulta']})\n")
    todos, resumen = [], []
    for k, c in enumerate(canales, 1):
        try:
            res = listar(c, a.ultimos, a.refrescar)
        except Exception as e:
            print(f"[{k}/{len(canales)}] {c}: error {e}"); continue
        p = puntuar(res, a.minimo, a.vistas, a.normal_min)
        for i in p: i["origen"] = "lista" if k <= n_lista else "descubierto"
        todos += p
        resumen.append((res["nombre"] or c, res["subs"], len(res["items"]), len(p)))
        print(f"[{k}/{len(canales)}] {res['nombre'] or c}: {len(res['items'])} videos, {len(p)} sobre lo normal", flush=True)
    todos.sort(key=lambda i: (i["origen"] != "lista", -i["razon"]))   # primero los canales elegidos a mano
    if a.subs:
        for it in todos[:a.subs]:
            it["transcripcion"] = transcribir(it)
    hoy = datetime.date.today().isoformat()
    json.dump(todos, open(os.path.join(DIR, f"temas_{hoy}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    md = [f"# Temas ×normal · {hoy}", "", f"Razón = vistas ÷ mediana de vistas del mismo canal (Shorts y videos por separado). Mínimo ×{a.minimo:g} y {a.vistas:,} vistas.",
          "`pos` = qué tan reciente es (0 = el más nuevo de la pestaña).", "",
          "📝 = transcripción en `temas/subs/<id>.txt`."]
    for org, tit in (("lista", "De canales.txt"), ("descubierto", "De canales descubiertos")):
        md += ["", f"## {tit}", "", "| # | ×normal | Vistas | Normal | Canal | Tipo | pos | Título |", "|---|---|---|---|---|---|---|---|"]
        for n, i in enumerate([i for i in todos if i["origen"] == org], 1):
            t = i["titulo"].replace("|", "/"); tr = " 📝" if i.get("transcripcion") else ""
            md.append(f"| {n} | **×{i['razon']}** | {i['vistas']:,} | {i['normal']:,} | {i['canal']} | {i['tipo']} | {i['pos']} | [{t}]({i['url']}){tr} |")
    md += ["", "## Canales revisados", "", "| Canal | Suscriptores | Videos leídos | Sobre lo normal |", "|---|---|---|---|"]
    md += [f"| {n} | {s:,} | {v} | {o} |" if isinstance(s, int) else f"| {n} | ? | {v} | {o} |" for n, s, v, o in resumen]
    open(os.path.join(DIR, f"temas_{hoy}.md"), "w", encoding="utf-8").write("\n".join(md))
    print(f"\n{len(todos)} temas · temas/temas_{hoy}.md")
    for i in todos[:15]: print(f"  ×{i['razon']:<6} {i['vistas']:>12,}  {i['canal'][:22]:<22} {i['titulo'][:70]}")


if __name__ == "__main__":
    main()
