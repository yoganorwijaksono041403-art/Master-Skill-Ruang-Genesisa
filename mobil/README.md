# Sistem kendaraan (29-12-2026)

Model: **"Car Concept"** dari Khronos glTF Sample Assets — lisensi **CC-BY-4.0**, Eric Chadwick / Darmstadt Graphics Group GmbH (2024), berbasis model domain publik "Unity Fan".
Sumber: https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept
**Kredit wajib** di deskripsi video: `Model mobil: "Car Concept" oleh Eric Chadwick / Darmstadt Graphics Group, CC BY 4.0`.

Catatan jujur: model ini berbentuk mobil konsep sport dua pintu, bukan sedan empat pintu BMW M3 seperti referensi. Model BMW yang realistis tidak tersedia dengan lisensi bebas di jaringan yang bisa diakses dari sini.

`mobil_glb.py`
- Hierarki: MOBIL (lintasan) -> SUSPENSI (anggukan bodi) -> bodi. Roda dan kaliper ada di bawah MOBIL, jadi roda tidak terangkat saat bodi menukik dan kaliper tidak ikut berputar. Roda depan model yang tersimpan berbelok diluruskan.
- Gaya: cat hitam metalik ber-clearcoat, aksen hitam piano, interior kulit hitam, velg gelap + bibir krom, kaliper merah, lampu LED putih-biru, lampu rem merah. Logo Khronos di plat dan setir dihapus.
- Gerak: roda berputar = jarak / jari-jari (0,385 m); profil pengereman halus; suspensi pegas teredam digerakkan percepatan; pintu berayun pada engsel.

QC gerak (`uji_gerak_mobil.py`, data `gerak.json`):

| Ukuran | Putaran 1 | Putaran 2 | Status |
|---|---|---|---|
| Selip roda vs jarak | 0,00 mm | 0,00 mm | LULUS |
| Perlambatan puncak | 0,70 g, langsung maksimum | 0,35 g, naik-turun halus | LULUS |
| Menukik saat mengerem | 5,45° | 0,80° | LULUS |
| Lonjakan frame pertama | -13,5° (mulai dari diam) | tidak ada (masuk sudah melaju 30 km/j) | LULUS |
| Tenang setelah berhenti | - | ±0,07° lalu 0 dalam ~1 dtk | LULUS |

Uji gaya: `gaya_eksterior.jpg` (tiga perempat, samping, belakang di jalan malam film kafe), `gaya_interior.png`.
