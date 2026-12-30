import sys; sys.path.insert(0, '../../.claude/skills/ruang-genesis/scripts')
from PIL import Image
from character import draw_character, resolve
from animate import Pose
ids = ["rg_dimas", "rg_raka", "rg_riki", "rg_andre", "rg_risky", "rg_teman_a", "rg_teman_b"]
S = Image.new("RGB", (len(ids) * 260, 6 * 250), (40, 40, 46))
for i, c in enumerate(ids):
    for r, (v, f, tilt) in enumerate((("three_quarter", -1, 0), ("side", -1, 0), ("three_quarter", 1, 0), ("front", 1, 8), ("three_quarter", -1, -8), ("side", 1, 0))):
        im, h = draw_character(Pose(view=v, facing=f, head_tilt=tilt), resolve(c), px_per_unit=8, ss=1)
        bb = im.getbbox(); cr = im.crop((bb[0], bb[1], bb[2], bb[1] + 240))
        S.paste(cr, (i * 260 + (260 - cr.width) // 2, r * 250), cr)
S.save("cek_arah.png")
