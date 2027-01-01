# Pemecahan masalah produksi

Semua baris berasal dari cacat yang benar-benar terjadi di film RUANG GENESIS dan perbaikan yang terbukti.
Masalah pemasangan alat: `documentation/pemecahan-masalah.md`.

## Tokoh dan gerak

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Latar tembus lewat dahi (kepala "bolong") | kilau dahi ditulis langsung ke alpha | kilau dicampur di atas warna kepala; sudah benar di `character.py`, jangan memakai salinan lama |
| Siku terlipat ke atas atau membalik | target tangan di luar jangkauan, solusi IK 2D melompat | IK 3D berkutub tetap (`akting.ke3d`); pindahkan target, jangan paksa |
| Kaki meluncur | kecepatan pindah ≠ panjang langkah | pakai `gerak` + `laju`; mesin mengunci langkah ke laju |
| Tubuh berputar dalam satu frame saat berhenti | pose jalan (samping) diganti pose berdiri (depan) | satu rencana langkah `Jalan` untuk berangkat, berjalan, dan berhenti |
| Orang tampak berjalan mundur | sosok tampak belakang tanpa wajah, atau badan samping yang bergerak ke kamera | tampak samping/depan, bergerak ke arah wajah |
| Motor/mobil jalan sendiri | pengendara tidak dibuat | setiap kendaraan bergerak punya pengendara |
| Seperti robot atau boneka | gestur seragam, semua bergerak bersamaan, pola berulang | `hidup.py` menjadwalkan bergantian; turunkan `hidup: .6`; perbaiki `ekspresi`, jangan menambah gestur |
| Tokoh membeku seperti patung | tidak ada gerak di antara kejadian | jangan pakai `hidup: 0` kecuali manekin; cek `ukur_gerak.py` |
| Gestur seperti berkacak pinggang | lengan sisi jauh diberi target tinggi | target rendah dan terbuka (sudah otomatis); tulis `tangan:` sisi dekat |
| Shot benda dekat terdorong berlebihan, bentuknya meleleh | dorongan kamera memakai jarak tokoh yang tidak tampak | `_cam` memakai tokoh yang tampak di bingkai, atau jarak benda di tengah bila tanpa tokoh |
| Garis-garis melingkar di latar | modulasi cahaya memakai noise halus sebagai fase | satu fase per lampu (komponen terhubung), langit tidak ikut |
| Tepi pintu/benda bergerak melengkung | kedalaman plat diam dipakai untuk benda yang bergerak | kedalaman per frame (`z####.npy`) seperti `urutan: pintu`, dan paralaks kamera dibatasi untuk plat `urutan` |
| Telapak bergeser saat pindah tumpuan | pinggul dipusatkan di kanvas tanpa menggeser gambar | `in_place: False` untuk pose berdiri/duduk; sudah benar di `adegan.py` |
| Ekspresi meloncat | keadaan wajah < 0,35 dtk | mode film melewatinya; di mode narasi pakai `expression_to` |
| Bibir diam saat bicara | id tokoh di dialog tidak sama dengan di adegan | QC "Bibir" menandainya; samakan kunci tokoh |
| Bibir seperti mengunyah | bukaan mengikuti volume saja | deret bunyi (`fonem.py`) di kedua mode |
| Wajah marah padahal ditulis sedih | nama ekspresi salah ketik jatuh ke wajah bawaan tanpa peringatan | kini ditolak di tahap `rencana` dengan saran nama yang mirip |
| Rambut seperti helm atau aneh | satu massa polos / helai vektor kasar | sprite `assets-rambut/v2`; jumput meruncing bergradasi |
| Tokoh kembar | rambut, mata, badan sama | beda rambut, bentuk mata, proporsi, busana; cek dengan `pratinjau_tokoh.py` |

## Gambar

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Tokoh kecil sekali di lingkungan `env:` | kamera bawaan dibuat untuk mode narasi | beri `kamera` sendiri (`film-mode.md` §3) |
| Tokoh terpotong tepi | bingkai plat tidak pas | `sx`, `zoom` di plat; lihat frame `uji` sebelum render |
| Satu tokoh menutupi yang lain | jarak x terlalu dekat atau y sama | geser `pos` ≥ .5 m; yang di belakang diberi y lebih besar |
| Jendela gedung menyala di siang hari | `city_blocks` dibuat untuk malam | parameter `terang` kecil untuk adegan siang |
| Lampu berkedip cepat | fungsi kedip acak | redupkan pelan; kedip cepat berisiko bagi penonton fotosensitif |
| Tepi jendela/gedung robek | interpolasi frame pada paralaks besar | render frame sungguhan, jangan interpolasi |
| Mobil seperti mainan | bodi kotak, material polos | model berdetail, cat berlapis, HDRI, bayangan ban, roda ikut laju |
| Shot terasa kosong | wide terlalu jauh | perbesar `zoom`; wajah minimal ±15% tinggi bingkai pada percakapan |
| Perubahan naskah tidak terlihat di hasil | frame/plat lama terpakai | sudah dijaga berkas kunci; bila ragu hapus folder `hasil/frame_<id>` |
| Video narasi pendek/bisu tetapi tahap render ditandai selesai | render terputus meninggalkan MP4 setengah jadi | kini ditulis ke `*.sebagian.mp4` dan baru diberi nama akhir setelah utuh; `--from render` selalu merender ulang |
| Posisi/kamera ditolak atau salah | YAML membaca `-.55` sebagai teks | sudah diubah menjadi angka saat dibaca; `-0.55` selalu aman |
| Tokoh hilang di plat `kota:` | matriks kamera tersimpan terbalik (dunia→kamera) | sudah benar di `kota.py`; `M` di `cam.json` selalu kamera→dunia |
| Sisa hijau di tepi layar set | ambang kunci hijau terlalu sempit | sudah disetel di `layar_set.py` |
| Shot mobil membeku di akhir | shot lebih panjang dari urutan mobil | kini ditolak di `rencana`; perpendek shot atau perpanjang urutan |
| `No module named scipy/skimage` di Blender | `.venv-blender` dipasang sebelum setup diperbarui | `bash setup.sh`; `audit_environment.py` kini memeriksanya |

## Teks

| Gejala | Perbaikan |
|---|---|
| Teks shot lama terbawa ke shot baru | teks diikat ke waktu kata, bukan ke shot |
| Kata sambung menggantung di ujung baris | pemenggal `naskah.potongan` |
| Dua kata menyala sekaligus | hanya kata terakhir yang sudah mulai |
| Subtitle bertumpuk saat dialog bersambung | teks lama berakhir sebelum kalimat baru |
| Subtitle mengulang grafis | sembunyikan kata yang sedang tampil di grafis |

## Suara dan berkas

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Mobil tidak terdengar di HP | energi hanya di bawah 150 Hz | pindahkan energi ke 200–3500 Hz (`suasana.bmw_datang`) |
| Puncak sejati > −1 dBTP | loudnorm + AAC meloloskan puncak antarsampel | limiter pada 192 kHz sesudah penyesuaian volume |
| Frame akhir hilang | mux memakai `-shortest` | samakan panjang audio, tanpa `-shortest` |
| Bibir meleset | waktu kata hanya perkiraan | rekaman + waktu kata, CTC, atau fonem MBROLA |
| Kehabisan memori | terlalu banyak proses, Blender bersamaan | potongan 120 frame, maks 4 proses, Blender dijalankan terpisah |
| Perintah menggantung | `cat >` tanpa sumber, atau proses menunggu masukan | jalankan pekerjaan panjang di latar dengan log |
