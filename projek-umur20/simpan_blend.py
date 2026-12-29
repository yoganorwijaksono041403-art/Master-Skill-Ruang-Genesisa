import sets as SS, sets_ll as S, sys
from sets_ll import *
OUT = "/home/user/Master-Skill-Ruang-Genesisa/projek-umur20/blend/"; import os; os.makedirs(OUT, exist_ok=True)
def sv(n): bpy.ops.file.make_paths_relative() if 0 else None; bpy.ops.wm.save_as_mainfile(filepath=OUT + n + ".blend", compress=True); print("[blend]", n, round(os.path.getsize(OUT + n + ".blend") / 1e6, 1), "MB", flush=True)
for n, f in (("kafe", lambda: SS._k(False)()), ("luar_kafe", SS.s_luar), ("tangga_tuntutan", lambda: SS.s_tuntutan(3)), ("ruang_belajar", SS.s_belajar), ("mobil_sedan", lambda: SS.mobil((.016, .020, .030), 0, True))): K.reset(); K.setup_render(1080, 1920, samples=20); f(); sv(n)
