#!/usr/bin/env python3
"""BUKU SKILL RUANG GENESIS (PDF): dirakit langsung dari berkas skill, jadi isinya selalu sama dengan yang dipakai mesin.

  python3 build_pdf.py [--keluar dist/RUANG-GENESIS-MASTER-SKILL.pdf]
Perlu: paket Python `markdown` dan Chromium/Chrome (dicari otomatis; atau setel RG_CHROMIUM)."""
import argparse, base64, html, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
import yaml
SK = Path(__file__).resolve().parents[1]; AKAR = SK.parents[2]; S3 = SK.parent
BAB = [("Skill utama", [("Master Skill", AKAR / "RUANG-GENESIS-MASTER-SKILL.md")]),
       ("Modul", [("Dunia 3D", S3 / "dunia-3d/SKILL.md"), ("Status dunia 3D", S3 / "dunia-3d/references/status.md"), ("Gerak grafis", S3 / "gerak-grafis/SKILL.md"), ("Animasi 2D (hanya bila diminta)", S3 / "animasi-2d/SKILL.md")]),
       ("Registri produksi", [("Kemampuan dan buktinya", "kemampuan"), ("Peta 16 modul", "modul"), ("Bahasa 27 genre", "genre"), ("Identitas merek", "merek"), ("Suara tokoh", "suara")]),
       ("Standar dan panduan", [("Mode film", SK / "references/film-mode.md"), ("Mode narasi", SK / "references/mode-narasi.md"), ("Character bible", SK / "references/character-bible.md"), ("Lingkungan", SK / "references/environments.md"), ("Identitas visual", SK / "references/visual-identity.md"), ("Standar mutu", SK / "references/kualitas.md"), ("Pemecahan masalah", SK / "references/pemecahan-masalah.md")]),
       ("Riwayat dan teknis", [("Evolusi dan pengetahuan historis", SK / "references/evolusi.md"), ("Teknologi dan lisensi", SK / "references/teknologi.md"), ("Penggunaan", AKAR / "documentation/penggunaan.md"), ("Instalasi", AKAR / "documentation/instalasi.md"), ("Dependensi", AKAR / "documentation/dependensi.md")])]
e = lambda v: html.escape(", ".join(map(str, v)) if isinstance(v, list) else ", ".join(f"{a}: {b}" for a, b in v.items()) if isinstance(v, dict) else str(v))
tabel = lambda k, B: "<table><thead><tr>" + "".join(f"<th>{e(x)}</th>" for x in k) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{x}</td>" for x in b) + "</tr>" for b in B) + "</tbody></table>"
_y = lambda n: yaml.safe_load((SK / "config" / f"{n}.yaml").read_text(encoding="utf-8")); nm = lambda n: n.replace("_", " ")
def kemampuan():
    r = "<p><b>TERUJI</b>: pernah menjadi video yang dirender dan dilihat. <b>GAMBAR</b>: baru frame diam yang dilihat. <b>EKSPERIMENTAL</b>: kode ada, hasil belum layak atau belum dilihat. <b>TIDAK</b>: belum bisa, lihat jalan keluarnya.</p>"
    for g, K in _y("kemampuan").items(): r += f"<h3>{nm(g).capitalize()}</h3>" + tabel(("Kemampuan", "Status", "Bukti atau jalan keluar"), [(nm(n), f'<span class="s {q["status"].lower()}">{q["status"]}</span>', e(q["bukti"]) + (("<br>" if q["bukti"] else "") + "Jalan keluar: " + e(q["ganti"]) if q.get("ganti") else "")) for n, q in K.items()])
    return r
def modul(): return "".join(f'<div class="u"><h3>' f"{nm(n).capitalize()}</h3><p>{e(m['tujuan'])}</p>" + tabel(("Bagian", "Isi"), [(j, e(m[k])) for j, k in (("Ruang lingkup", "lingkup"), ("Kapan dipakai", "kapan"), ("Masukan", "masuk"), ("Keluaran", "keluar"), ("Dependensi", "perlu"), ("Alur kerja", "langkah"), ("Standar mutu", "mutu"), ("Uji", "uji"), ("Dokumentasi", "baca")) if m[k]]) + "</div>" for n, m in _y("modul").items())
def genre(): return "".join(f'<div class="u"><h3>' f"{nm(n).capitalize()}</h3><p>{e(g['inti']).capitalize()}.</p>" + tabel(("Bagian", "Isi"), [("Alur", " &rarr; ".join(map(e, g["struktur"]))), ("Panjang shot", f"{g['shot'][0]}–{g['shot'][1]} detik"), ("Kamera", e(g["kamera"])), ("Cahaya dan warna", f"{e(g['cahaya'])}; {e(g['grade'])}; tema {e(g['tema'])}"), ("Suara", e(g["suara"])), ("Musik bila diminta", e(g["musik"])), ("Hindari", e(g["hindari"])), ("Akhir", e(g["akhir"]))]) + "</div>" for n, g in _y("bahasa_genre").items())
def merek():
    m = _y("merek"); return tabel(("Hal", "Ketentuan"), [("DNA merek", e(m["dna"])), ("Suara merek", e(m["suara_merek"])), ("Kanal", e(m["kanal"])), ("Narator", e(m["narator"])), ("Warna", e(m["warna"]))]) + "<h3>Unsur khas</h3>" + tabel(("Unsur", "Dipakai", "Cara"), [(nm(n), e(q.get("pakai", "")), e(q.get("cara", ""))) for n, q in m["unsur"].items()])
def suara(): return "<pre>" + html.escape((SK / "config/suara-tokoh.yaml").read_text(encoding="utf-8")) + "</pre>"
KHUSUS = dict(kemampuan=kemampuan, modul=modul, genre=genre, merek=merek, suara=suara)
def md(p):
    import markdown
    t = p.read_text(encoding="utf-8"); t = re.sub(r"\A---\n.*?\n---\n", "", t, flags=re.S); t = re.sub(r"\A\s*# .*\n", "", t); t = re.sub(r"(?<!!)\[([^\]]+)\]\((?!http)[^)]+\)", r"\1", t)
    h = markdown.markdown(t, extensions=["tables", "fenced_code", "sane_lists"]); return re.sub(r"<(/?)h([1-5])", lambda m: f"<{m[1]}h{min(6, int(m[2]) + 1)}", h)
def huruf(n, k, b): return f"@font-face{{font-family:'{n}';font-weight:{b};src:url(data:font/ttf;base64,{base64.b64encode((AKAR / 'assets/fonts' / k).read_bytes()).decode()})}}"
CSS = """@page{size:A4;margin:19mm 17mm 18mm}@page{@bottom-left{content:"RUANG GENESIS Master Skill";font:8pt Poppins;color:#8a8478}@bottom-right{content:counter(page);font:8pt Poppins;color:#8a8478}}@page sampul{margin:0;@bottom-left{content:""}@bottom-right{content:""}}
*{box-sizing:border-box}body{font:9.6pt/1.55 Poppins,sans-serif;color:#1d1b18;margin:0}h1,h2,h3,h4,h5,h6{line-height:1.25;break-after:avoid}h1{font:700 25pt Cinzel;color:#8a6a1e;margin:0 0 4mm;padding-bottom:3mm;border-bottom:1.2pt solid #d4a73c}h2{font-size:18pt;margin:0 0 5mm;break-before:page}.awal h2{break-before:auto}h3{font-size:13.5pt;margin:8mm 0 2mm}h4{font-size:11pt;margin:5mm 0 1.5mm}h5,h6{font-size:10pt;margin:4mm 0 1mm}
p,ul,ol{margin:0 0 2.6mm}li{margin:.6mm 0}a{color:#7a5a12}b,strong{font-weight:600}code{font:8.3pt 'DejaVu Sans Mono',monospace;background:#f3efe6;padding:.2mm .8mm;overflow-wrap:anywhere}pre{background:#f3efe6;padding:3mm 4mm;white-space:pre-wrap;overflow-wrap:anywhere;font:7.8pt/1.5 'DejaVu Sans Mono',monospace}pre code{background:none;padding:0;font:inherit}blockquote{margin:0 0 3mm;padding:1mm 4mm;background:#f8f5ee}
table{border-collapse:collapse;width:100%;margin:0 0 4mm;font-size:8.4pt;line-height:1.42}th{text-align:left;background:#17150f;color:#f2d27a;font-weight:600}th,td{padding:1.5mm 2.2mm;vertical-align:top;border-bottom:.4pt solid #ddd6c6;overflow-wrap:anywhere}td:first-child{min-width:27mm}tr,.u{break-inside:avoid}th code{background:none;color:inherit}thead{display:table-header-group}hr{border:0;margin:3mm 0}
.s{font-weight:600;white-space:nowrap}.teruji{color:#1e6b3a}.gambar{color:#8a6a1e}.eksperimental{color:#a3541a}.tidak{color:#9b1c1c}.bab{break-before:page}
.sampul{page:sampul;height:297mm;background:#0a0a0c;color:#f5f2ea;padding:62mm 24mm 24mm;display:flex;flex-direction:column}.sampul h1{font-size:40pt;color:#d4a73c;border:0;margin:0 0 6mm;padding:0;line-height:1.12}.sampul p{font-size:13pt;margin:0 0 3mm;max-width:135mm}.sampul .k{margin-top:auto;font-size:10pt;color:#b9b19f}.isi a{color:inherit;text-decoration:none}.isi li{margin:1.1mm 0}.isi>ol>li{margin-top:4mm;font-weight:600}.isi ol ol{font-weight:400;list-style:none;padding-left:4mm}"""
def dokumen(tgl, versi):
    isi = daftar = ""
    for i, (b, L) in enumerate(BAB, 1):
        daftar += f'<li><a href="#b{i}">{b}</a><ol>' + "".join(f'<li><a href="#b{i}s{j}">{t}</a></li>' for j, (t, _) in enumerate(L, 1)) + "</ol></li>"; isi += f'<section class="bab" id="b{i}"><h1>{b}</h1>'
        for j, (t, p) in enumerate(L, 1): isi += f'<div class="{"awal" if j == 1 else ""}" id="b{i}s{j}"><h2>{t}</h2>{KHUSUS[p]() if isinstance(p, str) else md(p)}</div>'
        isi += "</section>"
    mulai = f"""<section class="bab isi"><h1>Mulai dari sini</h1><p>Buku ini memuat seluruh instruksi, standar, registri, dan panduan skill RUANG GENESIS. Mesin yang merender video (kode Python dan Blender, aset, tes) ada di GitHub; PDF saja tidak bisa merender.</p>
<h4>Cara memakai</h4><ol style="font-weight:400"><li style="margin:1mm 0;font-weight:400">Buka Claude Code, pilih repositori <a href="https://github.com/yoganorwijaksono041403-art/Master-Skill-Ruang-Genesisa">yoganorwijaksono041403-art/Master-Skill-Ruang-Genesisa</a>.</li><li style="margin:1mm 0;font-weight:400">Jalankan <code>bash setup.sh</code> satu kali sampai muncul <code>AUDIT: SIAP PRODUKSI</code>.</li><li style="margin:1mm 0;font-weight:400">Ketik <code>/ruang-genesis</code> lalu naskah, narasi, atau ide Anda.</li></ol><h4>Isi buku</h4><ol>{daftar}</ol></section>"""
    return f'<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><title>RUANG GENESIS Master Skill</title><style>{huruf("Cinzel", "Cinzel-Bold.ttf", 700)}{huruf("Poppins", "Poppins-Medium.ttf", 400)}{huruf("Poppins", "Poppins-SemiBold.ttf", 600)}{CSS}</style></head><body><section class="sampul"><h1>RUANG<br>GENESIS</h1><p>Master Skill produksi animasi dan motion graphics</p><p>Tokoh stickman 2.5D di dunia 3D realistis, dari naskah sampai video jadi.</p><div class="k">Versi {versi} · {tgl}</div></section>{mulai}{isi}</body></html>'
def peramban():
    for c in (os.environ.get("RG_CHROMIUM"), "/opt/pw-browsers/chromium", *map(shutil.which, ("chromium", "chromium-browser", "google-chrome", "chrome"))):
        if c and Path(c).exists(): return c
    sys.exit("Chromium/Chrome tidak ditemukan; setel RG_CHROMIUM")
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--keluar", default=str(AKAR / "dist/RUANG-GENESIS-MASTER-SKILL.pdf")); a = ap.parse_args(); m = _y("merek"); o = Path(a.keluar).resolve(); o.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        h = Path(d) / "buku.html"; h.write_text(dokumen(m["rilis"]["tanggal"], m["rilis"]["versi"]), encoding="utf-8")
        subprocess.run([peramban(), "--headless", "--no-sandbox", "--disable-gpu", f"--user-data-dir={d}/p", "--no-pdf-header-footer", "--generate-pdf-document-outline", f"--print-to-pdf={o}", h.as_uri()], check=True, capture_output=True, timeout=180)
    print("jadi", o, f"{o.stat().st_size / 1e6:.1f} MB")
if __name__ == "__main__": main()
