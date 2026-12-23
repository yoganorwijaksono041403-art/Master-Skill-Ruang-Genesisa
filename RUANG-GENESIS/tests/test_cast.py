"""Character Recognition & Multi-Character Scene lintas jenis narasi (cast_director.py + auto_project.py).

Setiap kasus: naskah pendek dari satu jenis narasi -> karakter yang WAJIB muncul di shot tertentu (Stickman 2.5D dari
Character Bible), plus aturan yang tidak boleh dilanggar (nabi tanpa figur, negasi/kiasan bukan tokoh, konsistensi)."""
import pytest

import render as R
from auto_project import build_project, split_segments
from cast_director import CastDirector

G = R.genres()["genres"]
CHARS = R.char_registry()
NARR = {"char": "rg-main", "stage": "center", "action": "talk", "speaking": True, "expression": "serius"}


def plan_script(genre, text, env="don_study"):
    cd = CastDirector(genre, G[genre], CHARS, R.action_registry(), R.expression_registry(), "rg-main", None, [])
    segs = split_segments(text)
    cd.understand(segs)
    out = []
    for i, s in enumerate(segs):
        beat = "hook" if i == 0 else ("penutup" if i == len(segs) - 1 else "konteks")
        out.append(cd.plan(s, beat, i, env, "vertical", dict(NARR)))
    return out


def chars_of(p):
    if p is None:
        return ["rg-main"]
    return [c["char"] for c in p["cast"]] + [x for f in p.get("formation", []) for x in (f.get("chars") or [f["char"]])]


# (jenis narasi, genre, naskah, {indeks shot: karakter yang wajib ada})
CASES = [
    ("sejarah", "world_history",
     "Pada abad ketiga belas, pasukan Mongol bergerak ke barat dengan cepat.\n"
     "Raja Hongaria mengumpulkan para bangsawan untuk bertahan.",
     {0: ["pemanah_berkuda_mongol"], 1: ["raja_abad_pertengahan"]}),
    ("perang", "warfare_history",
     "Jenderal Sudirman memimpin pasukan gerilya dari atas tandu.\nTentara Belanda tidak pernah menyangka serangan itu.",
     {0: ["jenderal", "prajurit"], 1: ["opsir_kolonial"]}),
    ("bisnis", "business",
     "Pak Hendra, seorang pengusaha muda, membuka usaha kopi di garasi rumahnya.\n"
     "Ia mempekerjakan tiga orang barista pertama.\nSetahun kemudian, para investor mulai berdatangan.",
     {0: ["pengusaha"], 1: ["pengusaha", "kasir"], 2: ["investor"]}),
    ("korporat", "business",
     "CEO perusahaan itu memarahi seorang karyawan di depan rapat.\nPara direksi berkumpul di ruang rapat dengan wajah tegang.",
     {0: ["ceo", "pegawai_kantoran"], 1: ["direktur"]}),
    ("konstruksi", "business",
     "Mandor memeriksa pekerjaan para tukang di lokasi proyek.\nKontraktor dan mandor berdebat soal anggaran proyek.",
     {0: ["mandor", "tukang_bangunan"], 1: ["kontraktor", "mandor"]}),
    ("ekonomi", "economics",
     "Harga cabai naik dua kali lipat minggu ini.\nPedagang pasar mengeluh karena pembeli semakin sedikit.\n"
     "Seorang ibu rumah tangga menawar harga dengan wajah cemas.",
     {1: ["pedagang", "konsumen"], 2: ["ibu_rumah_tangga"]}),
    ("politik", "politics",
     "Menjelang pemilu, para politisi berkampanye di desa-desa.\nBupati Rahman menandatangani peraturan baru di kantornya.",
     {0: ["politisi"], 1: ["pejabat"]}),
    ("berita", "politics",
     "Polisi menangkap tiga tersangka penipuan online di Jakarta.\nPara korban mengalami kerugian hingga miliaran rupiah.",
     {0: ["polisi", "tahanan"]}),
    ("psikologi", "psychology",
     "Rina selalu meminta maaf, bahkan ketika ia tidak bersalah.\nAtasannya memanfaatkan sifat itu untuk menekannya.",
     {1: ["direktur", "wanita_modern"]}),
    ("motivasi", "motivation",
     "Setiap pagi, seorang pelari tua berlatih di jalan yang sama.\nPenonton menertawakannya pada lomba pertama.\n"
     "Tiga tahun kemudian, ia berdiri di podium juara.",
     {0: ["atlet"], 2: ["atlet"]}),
    ("agama", "islamic_history",
     "Para pedagang Makkah melihat perubahan besar di jalur dagang.\n"
     "Ibnu Sina, seorang ilmuwan, menulis kitab kedokteran yang dipakai berabad-abad.",
     {0: ["pedagang_kafilah"], 1: ["ilmuwan_klasik"]}),
    ("pendidikan", "education",
     "Bu Siti mengajar di sebuah sekolah kecil di pelosok.\nMurid-muridnya berjalan dua jam untuk sampai ke kelas.",
     {0: ["guru_perempuan"], 1: ["pelajar"]}),
    ("storytelling dialog", "storytelling",
     "Budi, seorang nelayan, menatap laut yang mulai mengamuk.\n"
     "\"Kita harus pulang sekarang,\" kata Budi kepada anaknya.\nMereka akhirnya berpelukan di tengah badai.",
     {0: ["nelayan"], 1: ["nelayan", "anak_laki"], 2: ["nelayan", "anak_laki"]}),
    ("iklan produk", "product_marketing",
     "Dewi selalu kehabisan waktu setiap pagi.\nDengan blender praktis ini, ia menyiapkan sarapan hanya dalam dua menit.",
     {1: ["wanita_modern"]}),
    ("orang pertama", "storytelling",
     "Saya seorang perawat di rumah sakit daerah.\n"
     "Seorang dokter senior menepuk bahu saya dan berkata semua akan baik-baik saja.",
     {0: ["perawat"], 1: ["dokter", "perawat"]}),
    ("horor/misteri", "mystery",
     "Pukul dua dini hari, penjaga gedung tua itu mendengar langkah kaki di lantai atas.\nIa naik perlahan membawa senter.",
     {0: ["satpam"], 1: ["satpam"]}),
    ("naskah dialog", "storytelling",
     "ANDI: Kamu yakin ini jalan yang benar?\nSARI: Percayalah, aku sudah dua kali ke sini.",
     {1: ["wanita_modern", "pria_modern"]}),
]


@pytest.mark.parametrize("kind,genre,text,expect", CASES, ids=[c[0] for c in CASES])
def test_characters_recognized_across_narratives(kind, genre, text, expect):
    plans = plan_script(genre, text)
    for idx, need in expect.items():
        got = chars_of(plans[idx])
        for ch in need:
            assert ch in got, f"{kind} shot {idx}: '{ch}' tidak muncul (dapat {got})"
        assert all(c in CHARS for c in got), "karakter di luar Character Bible"


def test_narrator_not_always_on_screen():
    plans = plan_script("storytelling", "Budi, seorang nelayan, menatap laut.\nIa menarik jaring dengan sekuat tenaga.")
    assert all("rg-main" not in chars_of(p) for p in plans)


def test_narrator_kept_for_analysis():
    plans = plan_script("psychology", "Kamu harus ingat, seorang manipulator selalu tahu kelemahan korbannya.")
    assert plans[0]["mode"] == "campuran" and "rg-main" in chars_of(plans[0]) and "manipulator" in chars_of(plans[0])


def test_sentence_without_people_keeps_old_narrator_behavior():
    assert plan_script("economics", "Harga cabai naik dua kali lipat minggu ini.")[0] is None


def test_prophets_never_visualized():
    p = plan_script("islamic_history", "Nabi Muhammad hijrah ke Madinah bersama para sahabat.", "islamic_library")[0]
    assert p["mode"] == "simbolis" and p["cast"] == []
    p = plan_script("islamic_history", "Musa membelah lautan dengan tongkatnya.", "islamic_library")[0]
    assert p is not None and p["cast"] == []


@pytest.mark.parametrize("text", ["Ia bukan dokter, tapi warga mempercayainya.", "Ia memimpin seperti seorang raja."])
def test_negation_and_simile_are_not_characters(text):
    p = plan_script("storytelling", text)[0]
    got = chars_of(p)
    assert "dokter" not in got and "penguasa" not in got and "raja_jawa" not in got


def test_place_names_and_ignored_phrases_are_not_people():
    p = plan_script("politics", "Ibu kota dipindahkan dari Jakarta tahun ini.")[0]
    assert p is None


def test_unknown_profession_via_morphology():
    p = plan_script("storytelling", "Seorang penari muda berlatih sendirian di studio.")[0]
    assert p and p["cast"] and p["cast"][0]["action"] == "dance"


def test_bible_index_recognizes_any_catalog_character():
    p = plan_script("storytelling", "Seorang pemadam kebakaran menyelamatkan kucing dari atap.")[0]
    assert "pemadam_kebakaran" in chars_of(p)
    p = plan_script("science", "Seorang astronot melayang di luar stasiun luar angkasa.")[0]
    assert "astronot" in chars_of(p)


def test_named_characters_are_consistent_and_distinct():
    text = ("Andi dan Budi berdebat di warung kopi.\nAndi akhirnya pergi meninggalkan warung.\n"
            "Budi menatap kopinya yang mulai dingin.")
    plans = plan_script("storytelling", text)
    a0, b0 = plans[0]["cast"][0]["char"], plans[0]["cast"][1]["char"]
    assert a0 != b0
    assert chars_of(plans[1]) == [a0] and chars_of(plans[2]) == [b0]


def test_role_binding_consistent_across_scenes():
    plans = plan_script("business", "Seorang dokter datang ke kantor.\nDokter itu memeriksa pasien.\nDokter itu pulang.")
    firsts = {chars_of(p)[0] for p in plans}
    assert firsts == {"dokter"}


def test_weapon_free_actions_outside_history():
    plans = plan_script("politics", "Tentara berbaris di depan gedung parlemen.\nPolisi menangkap para demonstran.")
    for p in plans:
        for c in (p or {}).get("cast", []):
            assert c["action"] not in R.WEAPON_ACTIONS


def test_auto_project_multi_character_end_to_end():
    text = ("Pagi itu, para direksi berkumpul di ruang rapat dengan wajah tegang.\n"
            "CEO perusahaan memarahi seorang karyawan.\nKeputusan besar selalu menguji ketenangan seorang pemimpin.")
    proj, info = build_project("uji-cast", "Uji Pemeran Otomatis", text, "storytelling", partner=None)
    errors, _ = R.validate_project(proj)
    assert errors == []
    casts = [[c["char"] for c in s["shot"]["cast"]] for s in proj["segments"]]
    assert "direktur" in casts[0] and "ceo" in casts[1] and "pegawai_kantoran" in casts[1]
    assert info["pemahaman"]["sudut_pandang"] == "orang ketiga"
    assert [c["mode"] for c in info["cast"]][:2] == ["ilustrasi", "ilustrasi"]


def test_auto_project_narrator_mode_is_old_behavior():
    text = "Para direksi berkumpul di ruang rapat.\nCEO memarahi karyawan."
    proj, _ = build_project("uji-cast2", "Uji Mode Narator", text, "storytelling", partner=None, casting="narrator")
    assert all([c["char"] for c in s["shot"]["cast"]] == ["rg-main"] for s in proj["segments"])


# ---------------------------------------------------------------- relevansi konteks: kata peran BUKAN tokoh
NOT_CHARACTERS = [
    ("psychology", "Pikiranmu adalah raja dalam hidupmu."),               # kiasan kopula
    ("motivation", "Jangan jadi budak uang dan gengsi."),
    ("economics", "Pasar saham anjlok tiga persen hari ini."),
    ("economics", "Ekonomi rakyat terus melemah sejak awal tahun."),      # pewatas kata benda abstrak
    ("economics", "Daya beli konsumen menurun tajam."),
    ("psychology", "Otak manusia dirancang untuk bertahan hidup."),
    ("politics", "Polisi tidur dipasang di setiap gang kampung."),        # idiom
    ("storytelling", "Ibu jari kakinya terluka saat bermain bola."),
    ("psychology", "Ia selalu dijadikan kambing hitam oleh timnya."),
    ("politics", "Partai itu kehilangan banyak suara."),                  # institusi
    ("business", "Rumah makan itu ramai setiap malam."),
    ("business", "Strategi pemasaran yang buruk menghancurkan merek itu."),
    ("motivation", "Mental juara dibentuk dari kebiasaan kecil."),
]


@pytest.mark.parametrize("genre,text", NOT_CHARACTERS, ids=[t[:30] for _, t in NOT_CHARACTERS])
def test_keyword_alone_does_not_create_character(genre, text):
    p = plan_script(genre, text)[0]
    got = [c for c in chars_of(p) if c != "rg-main"]
    assert got == [], f"tokoh tidak relevan muncul: {got}"


STILL_CHARACTERS = [
    ("business", "Anak perusahaan itu dijual kepada investor asing.", ["investor"]),
    ("education", "Kepala sekolah menegur dua siswa yang terlambat.", ["guru", "pelajar"]),
    ("politics", "Kepala negara menyampaikan pidato kenegaraan.", ["presiden"]),
    ("business", "Perusahaan itu memecat lima ratus karyawan dalam sehari.", ["pegawai_kantoran"]),
    ("storytelling", "Orang tuanya menunggu di depan pintu.", ["ayah", "ibu"]),
    ("storytelling", "Dokter itu bukan orang yang mudah menyerah.", ["dokter"]),
    ("politics", "Kedatangan presiden disambut ribuan warga.", ["presiden"]),
]


@pytest.mark.parametrize("genre,text,need", STILL_CHARACTERS, ids=[t[:30] for _, t, _ in STILL_CHARACTERS])
def test_real_participants_still_recognized(genre, text, need):
    got = chars_of(plan_script(genre, text)[0])
    for ch in need:
        assert ch in got, f"'{ch}' hilang (dapat {got})"


def test_generalization_is_narrator_explanation_with_demonstration():
    p = plan_script("psychology", "Setiap pemimpin pasti pernah gagal.")[0]
    assert p["mode"] == "campuran" and "rg-main" in chars_of(p)
    assert p["cast"][1]["expression"] == "kecewa"


# ---------------------------------------------------------------- konteks lintas kalimat & ketepatan peran
WAR = ("Tahun 1241, pasukan Mongol menyeberangi pegunungan menuju Eropa.\n"
       "Para ksatria Eropa menunggu di tepi sungai dengan zirah lengkap.\n"
       "Komandan Mongol memerintahkan pasukannya berpura-pura mundur.\n"
       "Ksatria yang terlalu percaya diri mengejar mereka ke lembah.\n"
       "Di sanalah pemanah berkuda Mongol menutup jalan keluar.")


def test_war_story_keeps_civilizations_consistent():
    p = plan_script("warfare_history", WAR)
    assert set(chars_of(p[0])) == {"pemanah_berkuda_mongol"}
    assert set(chars_of(p[1])) == {"ksatria_norman"}
    assert "komandan_mongol" in chars_of(p[2]) and "pemanah_berkuda_mongol" in chars_of(p[2])   # pasukannya = Mongol
    assert "prajurit" not in chars_of(p[2])                                                     # bukan tentara modern
    assert set(chars_of(p[3])) == {"ksatria_norman", "pemanah_berkuda_mongol"}                  # ksatria tadi + mereka
    assert chars_of(p[4]) == ["pemanah_berkuda_mongol"]                                         # frasa katalog utuh


def test_no_modern_actions_for_historical_characters():
    for p in plan_script("warfare_history", WAR):
        for c in (p or {}).get("cast", []):
            assert c["action"] not in ("check_watch", "laptop", "tablet", "scroll_phone", "selfie", "telepon")


def test_call_to_action_is_narrator():
    assert plan_script("product_marketing", "Coba sekarang dan rasakan pagi yang lebih tenang.")[0] is None


def test_event_nouns_are_not_people():
    assert plan_script("politics", "Setelah pemilu selesai, janji itu tidak pernah kembali.")[0] is None
    assert plan_script("psychology", "Pernahkah kamu merasa bersalah tanpa alasan?")[0] is None


def test_candidate_shakes_hands_with_vendor():
    p = plan_script("politics", "Seorang calon legislatif menyalami para pedagang satu per satu.")[0]
    assert {c["action"] for c in p["cast"]} == {"handshake"} and "pedagang" in chars_of(p)


def test_narrative_emotion_not_applied_to_other_roles():
    p = plan_script("psychology", "Psikolog menyebut pola ini sebagai rasa bersalah yang dipelajari.")[0]
    assert p["cast"][-1]["expression"] != "malu"


def test_locative_place_beats_topic_place():
    proj, _ = build_project("uji-lok", "Uji Tempat Lokatif",
                            "Menjelang pemilu, para politisi turun ke pasar tradisional.\nMereka menyapa warga.",
                            "politics", partner=None)
    assert proj["segments"][0]["shot"]["env"] == "pasar_tradisional"


@pytest.mark.parametrize("text,is_year", [("Tahun 1241, pasukan Mongol menyeberang.", True),
                                          ("Pada 1998 krisis datang.", True), ("Pada abad 13, Mongol menyerang.", True),
                                          ("Harga naik 70 persen.", False), ("Ia bekerja selama 20 tahun.", False),
                                          ("Sebanyak 1500 pekerja dipecat.", False)])
def test_years_are_not_statistics(text, is_year):
    from auto_project import NUM, _is_year
    assert _is_year(text, NUM.search(text)) is is_year


def test_walker_moves_away_from_partner():
    p = plan_script("product_marketing",
                    "Dewi selalu sibuk setiap pagi.\nIa harus menyiapkan bekal untuk anak-anaknya sebelum berangkat kerja.")[1]
    walkers = [c for c in p["cast"] if c["action"] == "walk"]
    assert walkers and all(c["params"]["direction"] == (-1 if c.get("dx", 0) < 0 else 1) for c in walkers)


def test_marching_army_is_in_place_formation():
    p = plan_script("strategy", "Tahun 1241, pasukan Mongol menyeberangi pegunungan menuju Eropa.")[0]
    f = p["formation"][0]
    assert p["framing"] == "wide" and p["cast"] == []
    assert "pemanah_berkuda_mongol" in (f.get("chars") or [f.get("char")])
    assert f["action"] == "march" and f["params"]["in_place"] is True


@pytest.mark.parametrize("text", ["Waktu adalah satu-satunya aset yang tidak bisa dibeli kembali.",
                                  "Disiplin adalah jembatan antara tujuan dan hasil.",
                                  "Uang bukan tujuan, melainkan alat."])
def test_capitalized_abstract_noun_is_not_a_name(text):
    p = plan_script("motivation", text)[0]
    assert p is None or p["mode"] == "narator", p


def test_known_name_at_sentence_start_is_still_a_character():
    p = plan_script("storytelling", "Budi berlari ke sekolah setiap pagi.\nIa tidak pernah terlambat.")[0]
    assert p is not None and p["mode"] != "narator" and len(p["cast"]) >= 1, p


def test_contrasting_modifier_makes_a_new_individual():
    plans = plan_script("finance", "Seorang investor muda panik dan menjual seluruh sahamnya.\n"
                                   "Sementara itu, investor senior hanya duduk tenang membaca laporan keuangan.")
    a, b = chars_of(plans[0]), chars_of(plans[1])
    assert "investor" in a and b and b[0] not in a, (a, b)


def test_ambiguous_market_word_follows_script_domain():
    from auto_project import _context, _scene_env
    ctx = _context()
    allowed = list(R.env_registry())
    finance = "Harga saham anjlok dan para investor panik. Pasar selalu menghukum keputusan yang diambil karena takut."
    assert _scene_env("Pasar selalu menghukum keputusan yang diambil karena takut.", allowed, [], None, ctx,
                      finance) == "trading_room"
    assert _scene_env("Ibu pergi ke pasar membeli sayur.", allowed, [], None, ctx,
                      "Ibu pergi ke pasar membeli sayur.") == "pasar_tradisional"


@pytest.mark.parametrize("text,expect", [
    ("Itulah sebabnya disiplin lebih kuat daripada motivasi.", ("disiplin", "motivasi", "left")),
    ("Kebiasaan jauh lebih penting dibanding bakat.", ("kebiasaan", "bakat", "left")),
    ("Harga emas lebih murah daripada tahun lalu.", None),
    ("Ia berlari lebih cepat dari biasanya.", None),
])
def test_abstract_comparison_becomes_versus_graphic(text, expect):
    from auto_project import _comparison
    ov = _comparison(text)
    assert (ov and (ov["left"], ov["right"], ov["heavier"])) == (expect or None) or (ov is None and expect is None), ov
