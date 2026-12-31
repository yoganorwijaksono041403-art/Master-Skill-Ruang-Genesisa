"""Aset Poly Haven (CC0) untuk pustaka lokasi `kota:`: diunduh sekali saat dipakai ke assets/cache/kota."""
import json, os, sys, urllib.error, urllib.request
from pathlib import Path
RG = Path(__file__).resolve().parents[7]; W = Path(os.environ.get("RG_KOTA", RG / "assets/cache/kota")); PH = W / "ph"; FONT = str(RG / "assets/fonts") + "/"; TX = str(W / "tex") + "/"
def _get(u, p):
    if p.exists() and p.stat().st_size: return p
    p.parent.mkdir(parents=True, exist_ok=True); t = p.with_name(p.name + f".{os.getpid()}.sebagian")
    for k in range(4):
        try: t.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "asset-fetch/1.0"}), timeout=120).read()); t.replace(p); return p
        except Exception:
            if k == 3: raise SystemExit(f"gagal mengunduh {u}: periksa jaringan (api.polyhaven.com dan dl.polyhaven.org harus diizinkan)")
def _files(n): return json.loads(_get("https://api.polyhaven.com/files/" + n, W / "meta" / f"{n}.json").read_text())
def hdri(n, res="4k"): p = PH / "hdri" / f"{n}.hdr"; return str(p if p.exists() else _get(_files(n)["hdri"][res]["hdr"]["url"], p))
def model(n):
    p = PH / "models" / n / f"{n}.gltf"
    if not p.exists():
        r = _files(n)["gltf"]["1k"]["gltf"]
        for q, x in r.get("include", {}).items(): _get(x["url"], p.parent / q)
        _get(r["url"], p)
    return str(p)
def tekstur(n):
    d = PH / "tex" / n
    if not (d / "ok").exists():
        f = _files(n)
        for m, o in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
            if m in f: _get(f[m]["1k"]["jpg"]["url"], d / f"{o}.jpg")
        (d / "ok").write_text("")
    return d
def jakarta():
    """foto udara Jakarta malam, CC0 (Unsplash lewat Wikimedia Commons)"""
    p = W / "foto/jkt_malam.jpg"
    if not p.exists():
        import time
        for k in range(4):          # Wikimedia membatasi laju: tunggu sesuai Retry-After
            try: q = json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&iiprop=url%7Cextmetadata&iiurlwidth=2560&titles=File:City_activity_Jakarta_(Unsplash).jpg", headers={"User-Agent": "asset-fetch/1.0"}), timeout=60)); break
            except urllib.error.HTTPError as e:
                if e.code != 429 or k == 3: raise
                time.sleep(min(30, int(e.headers.get("Retry-After") or 0) + 3))
        i = next(iter(q["query"]["pages"].values()))["imageinfo"][0]; _get(i.get("thumburl") or i["url"], p)
    return str(p)
def layar():
    """gambar isi layar, label kemasan, kertas: dibuat sekali"""
    if not (W / "tex/lap1.png").exists(): import tekstur as T; T.buat()
    return TX
