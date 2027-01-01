"""Penyutradaraan gerak: gerak beralasan, tidak berulang/serempak seperti robot, sinkron dengan kata yang diucapkan,
diam alami saat tidak ada tindakan. Disimulasikan lewat jalur yang sama dengan renderer (render_video._cast_setup)."""
import numpy as np
import pytest

import render as R
import render_video as RV
from animate import pose_at
from cast_director import LOCOMOTION, CastDirector
from auto_project import split_segments

G = R.genres()["genres"]
NARR = {"char": "rg-main", "stage": "center", "action": "talk", "speaking": True, "expression": "serius"}
STAGES = {"center": {"foot_px": [540, 1500], "height_px": 900}, "left": {"foot_px": [300, 1500], "height_px": 900},
          "right": {"foot_px": [780, 1500], "height_px": 900}}


def plan(genre, text, env="don_study"):
    cd = CastDirector(genre, G[genre], R.char_registry(), R.action_registry(), R.expression_registry(), "rg-main", None, [])
    segs = split_segments(text)
    cd.understand(segs)
    return [cd.plan(s, "konteks", i, env, "vertical", dict(NARR)) for i, s in enumerate(segs)]


def fake_shot(cast, text, words, dur=4.0, formation=None):
    sh = {"id": "s1", "start": 10.0, "end": 10.0 + dur, "cast": cast, "text": text,
          "words": [{"word": w, "start": 10.0 + a, "end": 10.0 + b} for w, a, b in words]}
    if formation:
        sh["formation"] = formation
    return sh


def simulate(sh, fps=15):
    plan_ = {"genre_motion": 0.6, "prosody_drive": False}
    dur = sh["end"] - sh["start"]
    out = []
    for c, prm in RV._cast_setup(sh, plan_, STAGES):
        ts = np.arange(0, dur, 1 / fps)
        ps = [pose_at(c.get("action", "idle"), float(t) + float(c.get("t_offset", 0)), dur, dict(prm)) for t in ts]
        out.append((c, np.array([[*(p.arm3_R or p.hand_R)[:2], *(p.arm3_L or p.hand_L)[:2], p.head_tilt] for p in ps])))
    return out


def test_non_social_group_stays_still_not_nodding():
    p = plan("storytelling", "Para ksatria Eropa menunggu di tepi sungai dengan zirah lengkap.")[0]
    acts = [c["action"] for c in p["cast"]]
    assert "nod" not in acts and acts.count("diam") == len(acts) - 1


def test_repeated_members_are_staggered_not_in_unison():
    p = plan("storytelling", "Pagi itu, para direksi berkumpul di ruang rapat dengan wajah tegang.")[0]
    listeners = [c for c in p["cast"] if c["action"] == "listen_to"]
    assert len(listeners) == 2 and listeners[0].get("t_offset", 0) != listeners[1].get("t_offset", 0)


def test_verb_action_starts_when_verb_is_spoken():
    p = plan("storytelling", "CEO perusahaan itu kemudian memarahi seorang karyawan di depan rapat.")[0]
    ceo = next(c for c in p["cast"] if c["char"] == "ceo")
    assert ceo["action"] == "point_at" and ceo["at_word"] == "memarahi"
    words = [("CEO", 0.0, 0.3), ("perusahaan", 0.3, 0.8), ("itu", 0.8, 1.0), ("kemudian", 1.0, 1.5),
             ("memarahi", 1.6, 2.1), ("seorang", 2.1, 2.5), ("karyawan", 2.5, 3.0)]
    sh = fake_shot([dict(c) for c in p["cast"]], "CEO … memarahi …", words)
    (c0, x0), _ = simulate(sh)
    assert c0["t_offset"] == pytest.approx(-(1.6 - 0.25))
    before, after = x0[: int(1.2 * 15)], x0[int(2.2 * 15):]
    assert np.ptp(before[:, 1]) < 1.0                    # sebelum kata diucapkan: belum menunjuk
    assert abs(after[:, 1].mean() - before[:, 1].mean()) > 8   # sesudah: tangan terangkat menunjuk


def test_locomotion_is_not_delayed():
    p = plan("product_marketing", "Dewi selalu sibuk setiap pagi.\nIa harus menyiapkan bekal untuk anak-anaknya sebelum "
                                  "berangkat kerja.")[1]
    for c in p["cast"]:
        if c["action"] in LOCOMOTION:
            assert "at_word" not in c


def test_marching_formation_not_identical():
    p = plan("strategy", "Tahun 1241, pasukan Mongol menyeberangi pegunungan menuju Eropa.")[0]
    sh = fake_shot([], "…", [("Tahun", 0, 0.4)], dur=5.0, formation=p["formation"])
    sims = simulate(sh)
    sig = [x[:, 1] for _, x in sims]
    r = [np.corrcoef(sig[0], s)[0, 1] for s in sig[1:] if s.std() > 0.3]
    assert r and max(r) < 0.97, f"anggota formasi bergerak identik (r={max(r):.3f})"


def test_idle_bystander_has_natural_still_pose():
    sh = fake_shot([{"char": "pria_modern", "stage": "center", "action": "diam", "expression": "serius"}], "…",
                   [("Harga", 0, 0.4)])
    (_, x), = simulate(sh)
    hand_speed = np.abs(np.diff(x[:, :4], axis=0)).sum(1).mean() * 15
    assert hand_speed < 5                                # diam alami: hanya napas, tanpa gerak tangan


def test_fact_sentence_without_people_is_narrator_only():
    assert plan("economics", "Inflasi tahunan tercatat naik dalam tiga bulan terakhir.")[0] is None


def test_director_never_assigns_unmotivated_nod():
    texts = ["Para ksatria Eropa menunggu di tepi sungai.", "Pekerja-pekerja masih menyelesaikan lambung kapal baru.",
             "Para politisi turun ke pasar tradisional.", "Murid-muridnya berjalan dua jam untuk sampai ke kelas."]
    for t in texts:
        p = plan("storytelling", t)[0]
        assert all(c["action"] != "nod" for c in p["cast"]), t


@pytest.mark.parametrize("text,char,action,expr", [
    ("Karyawan itu kecewa dengan keputusan atasannya.", "pegawai_kantoran", "menunduk", "kecewa"),
    ("Pedagang itu marah karena harga cabai naik.", "pedagang", "berkacak", "marah"),
    ("Seorang mahasiswa bingung dengan tugas akhirnya.", "mahasiswa", "tilt_curious", "bingung"),
    ("Pengusaha muda itu sangat percaya diri.", "pengusaha", "tangan_saku", "percaya_diri"),
    ("Petani itu bahagia melihat panennya.", "petani", "diam", "bahagia"),
])
def test_emotion_has_its_own_body_language(text, char, action, expr):
    c = next(c for c in plan("storytelling", text)[0]["cast"] if c["char"] == char)
    assert (c["action"], c["expression"]) == (action, expr)


def test_non_subject_without_action_stays_still():
    p = plan("storytelling", "Karyawan itu kecewa dengan keputusan atasannya.")[0]
    assert next(c for c in p["cast"] if c["char"] == "direktur")["action"] == "diam"


def test_non_subject_working_context_keeps_activity():
    p = plan("storytelling", "Mandor memeriksa pekerjaan para tukang di lokasi proyek.")[0]
    assert next(c for c in p["cast"] if c["char"] == "tukang_bangunan")["action"] == "hammer"


@pytest.mark.parametrize("text,absent", [("Seorang ibu cemas menunggu kabar anaknya.", "anak_laki"),
                                         ("Nenek itu menatap foto suaminya.", "pria_modern")])
def test_absent_people_are_not_shown(text, absent):
    assert absent not in [c["char"] for c in plan("storytelling", text)[0]["cast"]]


def test_non_contact_interaction_keeps_distance():
    p = plan("storytelling", "CEO perusahaan itu memarahi seorang karyawan di depan rapat.", env="ceo_office")[0]
    ceo = next(c for c in p["cast"] if c["char"] == "ceo")
    assert ceo["action"] == "point_at" and abs(ceo["dx"]) >= 0.34 and p["framing"] == "wide"


def test_contact_interaction_stays_close():
    p = plan("storytelling", "Kontraktor dan mandor berjabat tangan tanda sepakat.")[0]
    assert all(abs(c["dx"]) == 0.24 for c in p["cast"]) and p["framing"] == "medium"


def test_continued_emotion_varies_pose_instead_of_repeating():
    plans = plan("storytelling", "CEO perusahaan memarahi seorang karyawan di depan semua orang.\n"
                                 "Seorang rekan kerja kemudian menghiburnya di depan kantor.")
    first = next(c for c in plans[0]["cast"] if c["char"] == "pegawai_kantoran")["action"]
    second = next(c for c in plans[1]["cast"] if c["char"] == "pegawai_kantoran")["action"]
    assert first == "menunduk" and second != "menunduk"


def test_explicit_repeated_verb_is_respected():
    plans = plan("storytelling", "CEO perusahaan memarahi seorang karyawan di depan semua orang.\n"
                                 "Karyawan itu hanya menunduk dan tidak berani menjawab.")
    assert next(c for c in plans[1]["cast"] if c["char"] == "pegawai_kantoran")["action"] == "menunduk"


def test_story_continuation_keeps_location():
    from auto_project import build_project
    text = ("Pernahkah kamu merasa bersalah padahal tidak melakukan kesalahan apa pun?\n"
            "Rina, seorang karyawati muda, selalu meminta maaf kepada atasannya di kantor.\n"
            "Suatu hari, manajernya membentak Rina di depan rekan-rekan kerjanya.\n"
            "Rina hanya menunduk dan menahan air mata.\n"
            "Psikolog menyebut pola ini sebagai rasa bersalah yang dipelajari.")
    proj, _ = build_project("uji-kontinu", "Uji Kontinuitas Tempat", text, "storytelling", partner=None)
    envs = [s["shot"]["env"] for s in proj["segments"]]
    assert envs[3] == envs[2]                 # Rina masih di tempat ia dibentak


def test_dialog_speaker_talks_even_with_emotion_word():
    p = plan("storytelling", "Andi dan Sari tersesat di hutan.\nANDI: Kamu yakin ini jalan yang benar?")[1]
    sp = [c for c in p["cast"] if c.get("speaking")]
    assert sp and sp[0]["action"] in ("talk", "talk_to"), p["cast"]


def test_surprise_phrase_gives_reaction_not_default_salute():
    p = plan("warfare_history", "Tentara Belanda tidak pernah menyangka serangan itu.")[0]
    acts = [c["action"] for c in p["cast"]]
    assert "salute" not in acts and "gasp" in acts, acts


def test_named_character_pose_varies_across_consecutive_shots():
    ps = plan("storytelling", "Rina, seorang karyawati muda, selalu meminta maaf kepada atasannya.\n"
                              "Suatu hari, manajernya membentak Rina di depan rekan-rekan kerjanya.")
    rina = [next(c["action"] for c in p["cast"] if c["char"] == "karyawati") for p in ps]
    assert rina[0] != rina[1], rina
