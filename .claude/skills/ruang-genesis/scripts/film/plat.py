"""PLAT mode film (Blender/Cycles): set 3D + kamera -> plates/<nama>/{plate.png, depth.npy, cam.json}. Jalankan dengan python Blender.
`--preview` cepat; `--ulang` merender ulang meski naskah tidak berubah (dipakai setelah isi sebuah set diubah).
film.yaml:
plat:
  kafe_lebar: {set: "kafe:s4_lebar"}                          # sudut siap pakai (daftar: python plat.py --daftar)
  kafe_baru:  {set: "kafe.s4", kamera: {loc: [..], tgt: [..], lens: 30, dof: 4, f: 2.8, m: 1.9}, exp: .9, bloom: .35}
  m3_ngebut:  {mobil: m3, jalan: A, sopir: G}                 # mobil bergerak: lihat plat_mobil.py
  bank:       {set: "kota:bk_lebar"}                           # 120-an sudut lokasi nyata: set/kota/kota.py
  kantor:     {set: "env:office_open"}                         # salah satu dari 71 lingkungan mode narasi, kamera bawaan
"""
import json, sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); _a = sys.argv; sys.argv = _a[:1]
import jalur
import sets_ll as S, envs
SIAP = {}
def _pustaka():
    SIAP.update({f"ll:{k}": v for k, v in S.V.items()})
    import sets_umur20 as U; SIAP.update({f"umur20:{k}": v for k, v in U.V.items()})
    import sets_umur20b as U2; SIAP.update({f"umur20:{k}": v for k, v in U2.V.items()})
    import sets_narator as NR; SIAP.update({f"narator:{k}": v for k, v in NR.V.items()})
    import sets_rg as RGS; SIAP.update({f"rg:{k}": v for k, v in RGS.V.items()})
    import sets_gunung as GN; SIAP.update({f"gunung:{k}": v for k, v in GN.V.items()})
    import sets_panggung as PG; SIAP.update({f"panggung:{k}": v for k, v in PG.V.items()})
    import sets_bertahun as T; SIAP.update({f"kafe:{k}": v for k, v in T.V.items() if k.startswith("s4")}); SIAP.update({f"parkir:{k}": v for k, v in T.V.items() if not k.startswith("s4")}); return dict(ll=S, umur20=U, kafe=T, parkir=T)
def pilih(d, M):
    n = d["set"]; km = d.get("kamera"); kw = {k: d[k] for k in ("exp", "bloom") if k in d}
    if n.startswith("env:"):
        if n[4:] not in envs.ENVS: raise SystemExit(f"lingkungan '{n[4:]}' tidak ada")
        def bangun():          # `waktu` (pagi, malam, ...) dan `cuaca` mengubah langit dan cahaya lingkungan yang sama
            envs.ENVS[n[4:]]("vertical")
            if d.get("waktu") or d.get("cuaca"): import envkit; envkit.apply_variant(d.get("waktu"), d.get("cuaca"))
        return bangun, (dict(km) if km else None), kw
    if ":" in n: f, c, k = SIAP[n]; return f, {**(c or {}), **(km or {})} or None, {**k, **kw}
    m, f = n.split("."); return getattr(M[m], f), dict(km), kw
def sudut(n):
    """isi sudut kota: ikut ke kunci, supaya perbaikan pada pustaka lokasi membuat plat lama dirender ulang"""
    sys.path.append(str(jalur.FILM / "set/kota")); import view_bo, view_fr
    return repr({**view_fr.VIEW, **view_bo.VIEW}.get(n))
def kunci(d): return json.dumps({**{k: d.get(k) for k in ("set", "kamera", "exp", "bloom", *[q for q in ("ev", "waktu", "cuaca", "arah", "jauh", "kabut", "warna_kabut", "basah", "kabur", "malam", "warna", "isi", "detik") if q in d])}, **({"sudut": sudut(d["set"][5:])} if str(d.get("set", "")).startswith("kota:") else {})}, sort_keys=True)      # berubah -> plat dirender ulang
if __name__ == "__main__":
    M = _pustaka(); arg = _a[1:]
    if "--daftar" in arg: sys.path.append(str(jalur.FILM / "set/kota")); import kota; print("LOKASI KOTA (kota:...):", *sorted(kota.VIEW), sep="\n  "); print("SIAP PAKAI:", *sorted(SIAP), sep="\n  "); print("LINGKUNGAN (env:...):", *sorted(envs.ENVS), sep="\n  "); sys.exit()
    prev = "--preview" in arg; import naskah; film = naskah.muat(); F = {n: q for n, q in (film.get("plat") or {}).items() if not {"dunia", "grafis"} & set(q)}; pakai = [a for a in arg if not a.startswith("--")] or list(F); gagal = []
    import plat_mobil; S.MENDATAR = film.get("format") == "mendatar"
    sys.path.append(str(jalur.FILM / "set/kota"))
    for n in pakai:
        if plat_mobil.bergerak(F[n]):
            try: plat_mobil.render(n, F[n], film, prev)
            except Exception as e: import traceback; traceback.print_exc(); gagal.append(n)
            continue
        o = jalur.P / ("plates_prev" if prev else "plates") / n
        if "--ulang" not in arg and (o / "cam.json").exists() and (o / "depth.npy").exists() and (o / "plate.png").exists() and ((o / "kunci.json").read_text() if (o / "kunci.json").exists() else kunci(F[n])) == kunci(F[n]): continue
        if str(F[n].get("set", "")).startswith(("foto360:", "dunia3d:")):
            import foto360
            try: (foto360.dunia if F[n]["set"].startswith("dunia3d:") else foto360.render)(F[n], o, prev); (o / "kunci.json").write_text(kunci(F[n]))
            except (Exception, SystemExit) as e: import traceback; traceback.print_exc(); gagal.append(n)
            continue
        if str(F[n].get("set", "")).startswith("kota:"):
            import kota
            try: kota.render(n, F[n]["set"][5:], o, prev, F[n].get("kamera"), F[n].get("ev")); (o / "kunci.json").write_text(kunci(F[n]))
            except (Exception, SystemExit) as e: import traceback; traceback.print_exc(); gagal.append(n)
            continue
        S.V.clear(); S.V[n] = pilih(F[n], M)
        try: S.render(n, prev); (o / "kunci.json").write_text(kunci(F[n]))
        except Exception as e:
            import traceback; traceback.print_exc(); gagal.append(n)
    if gagal: raise SystemExit(f"plat gagal: {gagal}")
