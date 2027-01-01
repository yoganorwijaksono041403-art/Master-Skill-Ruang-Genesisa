"""RUANG GENESIS — Character Sheet Generator.

Membuat lembar referensi dari Character Bible (data -> gambar), untuk QC konsistensi:
  turnaround_<id>.png, expressions.png, poses.png, cast_<kategori>.png, props.png, motion_preview.mp4

Pakai:  python character_sheets.py [output_dir] [--only turnaround,expressions,...]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

from PIL import Image, ImageDraw

from animate import ACTIONS, POSES, SIDE_POSES, Pose, pose_at
from character import EXPRESSIONS, PROPS, Pen, bible, draw_character, draw_prop, resolve
from common import REPO_ROOT, color, font
from generate_assets import crown, vgrad

BG_TOP, BG_BOT = (26, 22, 20), (8, 8, 10)


def canvas(w, h, title, subtitle=""):
    img = vgrad(w, h, [(0, BG_TOP), (1, BG_BOT)])
    d = ImageDraw.Draw(img)
    crown(d, 70, 62, 26, color("gold") + (255,))
    d.text((120, 44), "RUANG GENESIS", font=font("title", 40), fill=color("gold") + (255,))
    d.text((122, 92), title, font=font("subtitle", 30), fill=color("white") + (255,))
    if subtitle:
        d.text((w - 30, 60), subtitle, font=font("body", 22), fill=color("gold_light") + (255,), anchor="rm")
    d.line([(30, 134), (w - 30, 134)], fill=color("gold") + (255,), width=2)
    return img


def label(img, xy, text, size=20):
    d = ImageDraw.Draw(img)
    x, y = xy
    f = font("subtitle", size)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x - tw / 2 - 10, y - size * 0.7, x + tw / 2 + 10, y + size * 0.7], radius=6,
                        fill=(10, 10, 12, 230), outline=color("gold") + (255,), width=2)
    d.text((x, y), text, font=f, fill=color("gold_light") + (255,), anchor="mm")


def paste_char(img, pose, char, ppu, foot_xy, outfit=None):
    ch, (ax, ay) = draw_character(pose, char, ppu, outfit_override=outfit)
    fx, fy = foot_xy
    from animate import FOOT_Y
    img.alpha_composite(ch, (int(fx - ax), int(fy - ay - FOOT_Y * ppu)))


def turnaround(char_id, out):
    views = [("DEPAN", "front", 1), ("TIGA-PEREMPAT", "three_quarter", 1), ("SAMPING", "side", 1), ("BELAKANG", "back", 1)]
    c = resolve(char_id)
    img = canvas(1800, 1000, f"TURNAROUND — {c['name'].upper()}", c.get("role", ""))
    for i, (lab, v, f) in enumerate(views):
        x = 225 + i * 450
        paste_char(img, replace(Pose(), view=v, facing=f, expression=c.get("default_expression", "netral")), char_id, 7.4,
                   (x, 900))
        label(img, (x, 950), lab)
    p = out / f"turnaround_{char_id}.png"
    img.convert("RGB").save(p)
    return p


def expressions(out, char_id="rg-main"):
    names = list(EXPRESSIONS)
    cols = 10
    rows = (len(names) + cols - 1) // cols
    cw, chh = 180, 250
    img = canvas(cols * cw + 40, rows * chh + 170, "EKSPRESI WAJAH (EMOSI, PSIKOLOGIS, VARIASI MATA)", f"{len(names)} ekspresi")
    for i, n in enumerate(names):
        x0, y0 = 20 + (i % cols) * cw, 160 + (i // cols) * chh
        ch, (ax, ay) = draw_character(replace(Pose(), expression=n), char_id, 7.0)
        head = ch.crop((int(ax - 85), int(ay - 395), int(ax + 85), int(ay - 180)))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([x0 + 4, y0 + 2, x0 + cw - 4, y0 + chh - 6], radius=10, fill=(16, 14, 14, 255),
                            outline=color("gold_dark") + (255,), width=2)
        img.alpha_composite(head, (x0 + 5, y0 - 4))
        d.text((x0 + cw / 2, y0 + chh - 22), n.replace("_", " ").title(), font=font("subtitle", 19),
               fill=color("gold_light") + (255,), anchor="mm")
    p = out / "expressions.png"
    img.convert("RGB").save(p)
    return p


def poses(out, char_id="rg-main"):
    entries = [(n, "pose") for n in POSES] + [(n, "side") for n in SIDE_POSES]
    sample = {"walk": 0.25, "run": 0.15, "jump": 0.55, "slash": 0.5, "punch": 0.15, "throw": 0.75, "dodge": 0.35,
              "fall": 1.2, "power": 0.8, "wave": 0.5, "bow": 0.8, "shoot": 0.7}
    entries += [(n, "action") for n in sample]
    cols = 9
    rows = (len(entries) + cols - 1) // cols
    cw, chh = 230, 330
    img = canvas(cols * cw + 40, rows * chh + 170, "POSE, GESTUR & AKSI (RIG BERGERAK)", f"{len(entries)} pose/aksi")
    for i, (n, kind) in enumerate(entries):
        x0, y0 = 20 + (i % cols) * cw, 150 + (i // cols) * chh
        if kind == "pose":
            p = POSES[n]
        elif kind == "side":
            p = replace(SIDE_POSES[n], facing=1)
        else:
            p = pose_at(n, sample[n], 2.0, {"seed": 1})
            p = replace(p, root_dx=0 if n in ("walk", "run") else p.root_dx, eye_open=1)
        paste_char(img, p, char_id, 3.1, (x0 + cw / 2, y0 + chh - 40))
        label(img, (x0 + cw / 2, y0 + chh - 18), n.replace("_", " "), 17)
    pth = out / "poses.png"
    img.convert("RGB").save(pth)
    return pth


CATEGORY_TITLES = {
    "utama": "KARAKTER UTAMA", "utama_variasi": "VARIASI KOSTUM KARAKTER UTAMA",
    "profesional": "PROFESIONAL & INTELEKTUAL", "politik": "POLITIK & KEKUASAAN",
    "masyarakat": "MASYARAKAT & KEHIDUPAN NYATA", "bisnis": "BISNIS & EKONOMI", "militer": "MILITER & AKSI",
    "religi": "RELIGI & SPIRITUAL", "kreatif": "KREATIF & DIGITAL", "konten": "KONTEN & PEMASARAN",
    "manipulasi": "MANIPULASI & PENGARUH", "fantasi": "FANTASI & SEJARAH", "figuran": "FIGURAN",
    "sejarah": "SEJARAH DUNIA & NUSANTARA", "profesi": "PROFESI SEHARI-HARI", "keluarga": "KELUARGA & USIA",
    "kriminal": "ANTAGONIS & KRIMINAL",
}


def cast(out):
    chars = bible()["characters"]
    by = {}
    for cid, c in chars.items():
        by.setdefault(c["category"], []).append(cid)
    paths = []
    for cat, ids in by.items():
        cols = min(len(ids), 6)
        rows = (len(ids) + cols - 1) // cols
        cw, chh = 290, 470
        img = canvas(cols * cw + 40, rows * chh + 170, CATEGORY_TITLES.get(cat, cat.upper()), f"{len(ids)} karakter")
        for i, cid in enumerate(ids):
            c = resolve(cid)
            x0, y0 = 20 + (i % cols) * cw, 150 + (i // cols) * chh
            props = c.get("signature_props", [])
            pose = Pose(expression=c.get("default_expression", "netral"))
            if c.get("default_pose") == "bersila":
                pose = replace(POSES["bersila"])
            elif props:
                pr = props[0]
                if pr in ("book", "tablet", "laptop", "notepad", "rifle"):
                    pose = replace(POSES["tablet"], prop_both=pr, expression=pose.expression, look_y=0.4)
                    if pr == "rifle":
                        pose = replace(Pose(hand_L=(-4, -18), hand_R=(7, -14)), prop_both=None, prop_R="rifle")
                elif pr in ("staff", "staff_gold", "flag", "spear", "hoe"):
                    pose = replace(pose, hand_R=(12, -12), prop_R=pr)
                elif pr == "shield":
                    pose = replace(pose, hand_L=(-10, -14), prop_L="shield")
                else:
                    pose = replace(pose, hand_R=(13, -14), prop_R=pr)
                if len(props) > 1 and props[1] == "shield":
                    pose = replace(pose, hand_L=(-11, -14), prop_L="shield", hand_R=(12, -12))
            paste_char(img, pose, cid, 4.2, (x0 + cw / 2, y0 + chh - 70))
            label(img, (x0 + cw / 2, y0 + chh - 44), c["name"].split(" (")[0][:24], 17)
            if "(" in c["name"]:
                ImageDraw.Draw(img).text((x0 + cw / 2, y0 + chh - 16), "(" + c["name"].split(" (")[1], font=font("body", 15),
                                         fill=(200, 196, 186, 255), anchor="mm")
        p = out / f"cast_{cat}.png"
        img.convert("RGB").save(p)
        paths.append(p)
    return paths


def props_sheet(out):
    cols = 10
    rows = (len(PROPS) + cols - 1) // cols
    cw, chh = 150, 170
    img = canvas(cols * cw + 40, rows * chh + 170, "AKSESORIS & PROPERTI", f"{len(PROPS)} properti")
    for i, n in enumerate(PROPS):
        x0, y0 = 20 + (i % cols) * cw, 150 + (i // cols) * chh
        big = Image.new("RGBA", (1600, 1600), (0, 0, 0, 0))
        draw_prop(Pen(big, 18.0, (800, 800)), n, (0, 0), -0.6, 1, (70, 58, 34, 255))
        art = big.crop(big.getbbox())                       # auto-fit: potong ke isi, skala ke sel
        art.thumbnail((cw - 40, chh - 60), Image.LANCZOS)
        tile = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
        tile.alpha_composite(art, ((cw - art.width) // 2, 24 + (chh - 60 - art.height) // 2))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([x0 + 4, y0 + 4, x0 + cw - 4, y0 + chh - 4], radius=10, fill=(16, 14, 14, 255),
                            outline=color("gold_dark") + (255,), width=2)
        img.alpha_composite(tile, (x0, y0))
        d.text((x0 + cw / 2, y0 + chh - 20), n.replace("_", " "), font=font("subtitle", 16), fill=color("gold_light") + (255,),
               anchor="mm")
    p = out / "props.png"
    img.convert("RGB").save(p)
    return p


_MP = {}


def _mp_frame(job):
    """Render satu frame uji gerak (dipanggil paralel)."""
    name, t, dur, prm, char_id, W, H, ppu = job
    from animate import FOOT_Y
    if "bg" not in _MP:
        bg = vgrad(W, H, [(0, (30, 24, 20)), (0.78, (12, 10, 10)), (1, (6, 6, 8))])
        ImageDraw.Draw(bg).line([(0, int(H * 0.86)), (W, int(H * 0.86))], fill=color("gold_dark") + (255,), width=3)
        _MP["bg"] = bg
    pose = pose_at(name, t, dur, {"seed": 0.7, **prm})
    if name == "walk":     # pusatkan lintasan jalan di layar (telapak tetap menapak)
        sh = -pose_at(name, prm.get("stop_at", dur), dur, {"seed": 0.7, **prm}).root_dx / 2
        pose = replace(pose, root_dx=pose.root_dx + sh,
                       foot_L=(pose.foot_L[0] + sh, pose.foot_L[1]) if pose.foot_L else None,
                       foot_R=(pose.foot_R[0] + sh, pose.foot_R[1]) if pose.foot_R else None)
    frame = _MP["bg"].copy()
    ch, (ax, ay) = draw_character(pose, char_id, ppu)
    frame.alpha_composite(ch, (int(W / 2 - ax), int(H * 0.86 - ay - FOOT_Y * ppu)))
    fd = ImageDraw.Draw(frame)
    fd.text((40, 40), "RUANG GENESIS — MOTION TEST", font=font("title", 30), fill=color("gold") + (255,))
    label = name + (f"  ({prm['expression_from']} → {prm['expression']})" if prm.get("expression_from") else "")
    fd.text((40, 84), f"aksi: {label}", font=font("subtitle", 30), fill=color("white") + (255,))
    return frame.convert("RGB").tobytes()


def motion_preview(out, char_id="rg-main", fps=30):
    """Klip uji gerak nyata: rangkaian aksi karakter utama (bukan gambar statis)."""
    from multiprocessing import Pool
    from common import worker_count
    W, H = 1080, 1080
    seq = [("idle", 3.0, {}), ("wave", 2.0, {}), ("walk", 2.6, {"direction": 1, "stop_at": 2.0}),
           ("talk", 4.0, {}), ("idle", 2.0, {"expression": "marah", "expression_from": "netral", "expr_t0": 0.5}),
           ("think", 2.2, {}), ("point", 1.6, {}), ("shocked", 1.4, {}), ("look_around", 2.4, {}),
           ("puppeteer", 2.2, {}), ("run", 1.6, {"direction": -1, "in_place": True}), ("jump", 1.6, {}),
           ("slash", 2.2, {"direction": 1}), ("power", 2.0, {}), ("fall", 1.4, {}), ("rise", 1.6, {}),
           ("duduk_santai", 2.0, {"direction": 1}), ("bow", 1.8, {})]
    jobs = [(name, k / fps, dur, prm, char_id, W, H, 6.0) for name, dur, prm in seq for k in range(int(dur * fps))]
    p = out / f"motion_preview_{char_id}.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(p)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(worker_count()) as pool:
        for buf in pool.imap(_mp_frame, jobs, chunksize=4):
            proc.stdin.write(buf)
    proc.stdin.close()
    proc.wait()
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default=str(REPO_ROOT / "assets" / "characters" / "sheets"))
    ap.add_argument("--only", default="turnaround,expressions,poses,cast,props,motion")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    only = set(a.only.split(","))
    made = []
    if "turnaround" in only:
        for cid in ("rg-main", "rg-main-classic", "rg-main-cloak", "rg-partner"):
            made.append(turnaround(cid, out))
    if "expressions" in only:
        made.append(expressions(out))
    if "poses" in only:
        made.append(poses(out))
    if "cast" in only:
        made += cast(out)
    if "props" in only:
        made.append(props_sheet(out))
    if "motion" in only:
        made.append(motion_preview(out))
    for m in made:
        print(m)


if __name__ == "__main__":
    sys.exit(main())
