"""Laporan audit + QC EP1: bukti frame sebelum (v1) vs sesudah (v3). python laporan.py <video_baru>"""
import subprocess, sys, html, json, ep1 as V
OLD = "/home/user/Master-Skill-Ruang-Genesisa/output/umur20-episode-1-final.mp4"; NEW = sys.argv[1]; L = V.P / "lap"
def fr(v, t, n, crop=None): subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", "-vf", (f"crop={crop}," if crop else "") + "scale=300:-1", str(L / n)], check=True)
tc = lambda t: f"{int(t//60):02d}:{t%60:04.1f}"; w = V.w; s = {}; 
for n, t in V.SHOTS: s.setdefault(n, []).append(t)
G0 = V.L0("G", 0)
# no, waktu v1, waktu baru, crop v1, crop baru, masalah, penyebab, solusi, prioritas
T = [
 (13.2, s["edc"][0] + .75, None, None, "Tangan membayar melayang seperti kait, tidak memegang apa pun", "Pose tangan mengarah ke udara, tidak ada benda atau mesin pembayaran", "Ponsel digenggam jari, didekatkan ke mesin EDC; ditambah sisipan 3D kontaknya", "KRITIS"),
 (36.2, s["cr2"][0] + 1.0, "760:560:0:1360", "760:560:0:1080", "Kedua tangan tenggelam menembus daun meja", "Titik IK tangan 5 cm di bawah permukaan meja", "Titik IK dinaikkan tepat di permukaan; satu tangan di cangkir, satu di pangkuan", "KRITIS"),
 (75.0, s["m_relasi"][0] + 1.4, None, None, "Adegan memperluas relasi: tangan tidak berjabat, tergantung di depan badan", "Klip jabat tangan sekali jalan habis dalam 0,6 detik", "Tangan bertemu di satu titik IK, digoyang dua kali, lalu ditahan; siku turun", "KRITIS"),
 (58.4, s["garis"][0] + 2.2, None, None, "Bayangan ganda pada rumah saat kamera melaju", "Frame antara dibuat dengan pencampuran dua gambar", "Interpolasi aliran optik dua arah", "PENTING"),
 (3.2, 3.4, "1000:620:40:280", "1000:620:40:380", "Neon KAFE rusak: huruf A terisi penuh; kusen jendela melengkung", "Kontur font bertumpuk; kamera semu dari satu gambar", "Font dibersihkan; pembuka dirender ulang dengan kamera 3D sungguhan per frame", "PENTING"),
 (.75, .75, None, None, "Mobil terlihat seperti mainan: kotak, tanpa interior, velg diam", "Model dari potongan profil datar", "Sedan baru: bodi lengkung, kaca tembus, jok, lampu, velg berputar sesuai laju", "PENTING"),
 (74.2, s["m_relasi"][0] + 2.0, "1080:700:0:0", "1080:700:0:0", "Daun pohon robek berkotak-kotak", "Peta kedalaman kasar dipakai untuk pergeseran kamera", "Shot diam memakai zoom murni; kedalaman dihaluskan", "PENTING"),
 (70.2, s["m_kantor"][0] + 1.5, None, None, "Mentor kembar dengan tokoh Sang Don, lengan terlipat patah, tanpa aktivitas", "Tokoh bos lama dipakai ulang dan posenya ditimpa sebagian", "Tokoh Mentor baru (rambut abu, rompi, kacamata) menjelaskan lewat tablet; Riki mencatat", "PENTING"),
 (86.6, s["ortu"][0] + 1.6, None, None, "Kalimat tentang usia 40-an tidak didukung gambar; halaman rumah buram", "Latar umum dipakai ulang", "Orang tua berdiri di angka 40 pada garis waktu, di depan rumah yang sudah jadi", "PENTING"),
 (33.6, s["dua"][0] + 1.0, None, None, "Lengan jauh terpotong seperti puntung di bahu", "Lengan belakang selalu digambar di balik badan", "Urutan lengan diperbaiki di rig; tangan istirahat di pangkuan", "PENTING"),
 (20.6, s["riki_hp"][1] + 1.7, None, None, "Riki memegang ponsel tanpa jari, lalu ponselnya hilang di shot berikutnya", "Rig tangan hanya bola; ponsel tidak dimodelkan di meja", "Jari dan ibu jari melingkari ponsel; ponsel 3D tetap di meja sesudahnya", "KRITIS"),
 (44.0, s["ots_g"][0] + 1.5, None, None, "Sudut kamera berulang; tidak ada shot lewat bahu", "Hanya 4 set kamera di kafe", "Ditambah lewat bahu (2 arah), sudut rendah, dan sisipan", "PENTING"),
 (30.5, s["low"][0] + 2.6, None, None, "Genesis terpotong dan komposisi datar pada kalimat kunci", "Bidikan terlalu tinggi, tokoh di tepi", "Sudut rendah dari tinggi meja dengan dorongan kamera pelan", "PENTING"),
 (8.9, 9.0, None, None, "Barista kembar dengan pengunjung, tertutup kepala Genesis", "Desain polos yang sama, posisi segaris kamera", "Barista diberi rambut dan celemek, wajah ramah; digeser ke celah pandang", "POLES"),
 (38.8, s["cu_riki"][0] + 1.0, None, None, "Bentuk mulut berubah dalam satu frame, terasa berkedip", "Kurva bibir tidak dihaluskan", "Kurva bibir dirata-rata antar-frame; bibir tertutup mengikuti emosi", "POLES"),
]
if __name__ == "__main__":
    rows = ""
    for k, (a, b, ca, cb, m, p, q, r) in enumerate(T, 1):
        fr(OLD, a, f"a{k:02d}.jpg", ca); fr(NEW, b, f"b{k:02d}.jpg", cb); rows += f"<div class=t><div class=n>{k}</div><div class=g><figure><img src=a{k:02d}.jpg><figcaption>v1 {tc(a)}</figcaption></figure><figure><img src=b{k:02d}.jpg><figcaption>baru {tc(b)}</figcaption></figure></div><div class=x><b class={r}>{r}</b><p><b>Masalah.</b> {html.escape(m)}</p><p><b>Penyebab.</b> {html.escape(p)}</p><p><b>Perbaikan.</b> {html.escape(q)}</p></div></div>"
    sk = json.load(open(L / "skor.json")) if (L / "skor.json").exists() else []; K = ["Tokoh", "Gerak", "Wajah", "Bibir", "Tangan", "Fisika", "Lingkungan", "Cahaya", "Kamera", "Cerita"]
    tb = "<table><tr><th>Shot<th>Waktu" + "".join(f"<th>{x}" for x in K) + "<th>Hasil</tr>" + "".join(f"<tr><td>{html.escape(r[0])}<td>{r[1]}" + "".join(f"<td class={'ok' if (v or 9) >= 8 else 'no'}>{v or '-'}" for v in r[2]) + f"<td>{r[3]}</tr>" for r in sk) + "</table>"
    css = '@font-face{font-family:C;src:url(/home/user/RG/assets/fonts/Cinzel-Bold.ttf)}@page{size:A4;margin:12mm}body{font:10.5px/1.45 "DejaVu Sans",sans-serif;color:#1c1a17;margin:0}h1{font:24px C;margin:0 0 4px;color:#6b4d12}h2{font:15px C;color:#6b4d12;border-bottom:1px solid #cbb27a;margin:18px 0 8px;break-after:avoid}.t{display:flex;gap:10px;break-inside:avoid;margin:0 0 12px;border-bottom:1px solid #eee3c8;padding-bottom:10px}.n{font:20px C;color:#b38a35;width:26px}.g{display:flex;gap:6px}figure{margin:0;width:118px}img{width:100%;display:block}figcaption{font-size:8.5px;color:#7a7060}.x{flex:1}.x p{margin:3px 0}.KRITIS{color:#a01818}.PENTING{color:#9a6200}.POLES{color:#3f6b3a}table{border-collapse:collapse;width:100%;font-size:8.6px}th,td{border:1px solid #ddd0ac;padding:3px 4px;text-align:center}td:first-child{text-align:left}.no{background:#f6d4d0;font-weight:bold}th{background:#f3ead2}'
    note = (L / "catatan.html").read_text() if (L / "catatan.html").exists() else ""
    (L / "lap.html").write_text(f"<meta charset=utf-8><style>{css}</style><h1>Audit dan QC Episode 1</h1><p>UMUR 20-AN, TAPI TUNTUTAN HIDUP SUDAH SEPERTI USIA 40. Kiri: versi 1. Kanan: versi perbaikan, momen yang sama.</p><h2>Temuan dan perbaikan</h2>{rows}<h2>Nilai per shot (1 sampai 10)</h2>{tb}{note}"); print(len(T), "temuan")
