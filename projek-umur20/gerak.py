"""daftar akting tiap tokoh (detik lokal). Dipakai preview & uji."""
from akting import *
T_MUKA = {}
def adegan(ch):
    k = lambda **a: a
    return dict(
      fg_genesis=k(view="front", berat=(.35,), toleh=(-20, (.95, .9, 0)), mata=((-.5, 0), (.85, .16, (.15, 0)), (1.15, .6, (0, 0))), kedipan=(.88, 2.7), ekspresi=((0, "g"),), seed=1),
      sb_riki=k(berat=(-.5, (2.3, .9, .3)), toleh=(20, (.75, .55, 6), (2.35, .6, 14)), tunduk=(0, (.72, .5, 15), (2.3, .6, 0)), mata=((.3, 0), (.6, .14, (-.5, .8)), (2.2, .16, (0, 0))),
               kiri=(REHAT, (.85, .75, (1.2, -15.0, 12.5, 16)), (2.45, .85, REHAT)), kedipan=(.64, 2.24), ekspresi=((0, "tenang"), (2.4, "b")), seed=2),
      sb_dimas=k(berat=(.5,), toleh=(24, (1.9, .7, 12)), tunduk=(3, (.55, .5, 9), (1.75, .6, 0)), mata=((.1, .3), (1.78, .16, (0, 0))),
                kiri=(REHAT, (.4, .95, (.6, -33.4, 12.8, 14)), (1.6, .95, REHAT)), kedipan=(1.0, 1.82), ekspresi=((0, "tenang"), (2.0, "b")), seed=3),
      sb_raka=k(berat=(0, (1.55, .8, .6)), toleh=(26, (1.35, .55, 10)), mata=((.2, 0), (1.25, .15, (0, 0))), kanan=(REHAT, (1.62, .62, (15.5, -15.5, 8.5, 12)), (2.65, .85, REHAT)),
               kedipan=(1.3, 2.9), ekspresi=((0, "tenang"), (1.45, "b")), langkah=Jalan(1.45), seed=4),
      sb_andre=k(berat=(.7, (.7, .9, -.7)), toleh=(-14, (.9, .8, 18), (2.2, .6, 12)), miring=(0, (1.0, .9, -1.6)), mata=((-.4, 0), (.75, .16, (.3, 0)), (1.6, .4, (0, 0))), kanan=(SAKU,), saku_R=(0, 99),
                kiri=(REHAT, (.75, .5, (12.2, -5.5, 2.0, 40)), (1.2, .55, SAKU)), saku_L=(1.62, 99), kedipan=(.78, 2.5), seed=5),
      sb_risky=k(berat=(.55,), toleh=(16, (1.55, .6, 10)), tunduk=(15, (1.5, .55, 0)), mata=((.1, .85), (1.42, .15, (0, 0))), kanan=((-.6, -17.5, 12.0, 12), (1.75, .9, REHAT)), prop_R="ponsel", kiri=(SAKU,), saku_L=(0, 99),
                kedipan=(1.45, 2.8), seed=6),
      sb_temana=k(berat=(-.6, (1.1, 1.0, .5)), toleh=(-30, (.75, .75, 14)), mata=((-.5, 0), (.62, .15, (.35, 0)), (1.2, .5, (0, 0))), kiri=(SAKU_HOODIE,), kanan=(SAKU_HOODIE,), saku_L=(0, 99), saku_R=(0, 99),
                 kedipan=(.66, 2.6), ekspresi=((0, "tenang"), (1.5, "b")), seed=7),
      sb_temanb=k(berat=(.5,), toleh=(18, (.8, .5, 12), (2.1, .6, 14)), tunduk=(0, (.85, .5, 5), (2.0, .6, 0)), mata=((0, 0), (.7, .2, (-.1, .5)), (1.95, .2, (0, 0))), prop_R="gelas_kertas",
                 kanan=((3.0, -14.5, 11.5, 8), (.6, .8, (-1.6, -25.6, 13.5, 26)), (1.95, .85, (3.0, -14.5, 11.5, 8))), kiri=(SAKU,), saku_L=(0, 99), kedipan=(1.6, 2.6), ekspresi=((0, "tenang"), (2.3, "b")), seed=8))[ch]
MAIN = ["fg_genesis", "sb_dimas", "sb_raka", "sb_riki", "sb_andre", "sb_risky", "sb_temana", "sb_temanb"]
D_ = 3.4
def pose_adegan(ch, t): return tokoh(t, **adegan(ch))

# sikap diam khas (foto bersama & figuran): beda tumpuan, arah kepala, posisi tangan
SIKAP = dict(
  sb_temana=dict(berat=(.6,), toleh=(22,), kiri=(SAKU_HOODIE,), kanan=(SAKU_HOODIE,), saku_L=(0, 99), saku_R=(0, 99), ekspresi=((0, "b"),), kedipan=(1.1, 4.0), seed=7),
  sb_barista=dict(berat=(-.4,), toleh=(14,), kanan=((2.6, -14.0, 11.5, 8),), prop_R="gelas_kertas", ekspresi=((0, "b"),), kedipan=(2.3,), seed=9),
  sb_mentor=dict(berat=(.3,), toleh=(8,), kiri=(SAKU,), saku_L=(0, 99), ekspresi=((0, "b"),), kedipan=(.6, 3.1), seed=10),
  sb_relasi=dict(facing=-1, berat=(-.6,), toleh=(-14,), kiri=((-.2, -16.5, 12.0, 12),), prop_L="ponsel", ekspresi=((0, "b"),), kedipan=(1.7,), seed=11),
  sb_temanb=dict(facing=-1, berat=(.5,), toleh=(-20,), kanan=(SAKU,), saku_R=(0, 99), ekspresi=((0, "b"),), kedipan=(2.0,), seed=8),
  sb_andre=dict(berat=(-.7,), toleh=(14,), miring=(-1.6,), kiri=(SAKU,), kanan=(SAKU,), saku_L=(0, 99), saku_R=(0, 99), kedipan=(1.4,), seed=5),
  sb_raka=dict(berat=(.6,), toleh=(16,), ekspresi=((0, "b"),), kedipan=(.9, 3.4), seed=4),
  sb_riki=dict(berat=(-.5, (1.0, 1.2, .3)), toleh=(12, (1.1, .8, 4)), mata=((.3, 0), (1.0, .15, (0, 0))), ekspresi=((0, "b"),), kedipan=(1.02,), seed=2),
  fg_genesis=dict(view="front", berat=(.35,), toleh=(0,), ekspresi=((0, "g"),), kedipan=(1.9,), seed=1),
  sb_risky=dict(facing=-1, berat=(-.6,), toleh=(-10,), kanan=(SAKU,), saku_R=(0, 99), kedipan=(2.6,), seed=6),
  sb_dimas=dict(facing=-1, berat=(.5,), toleh=(-18,), ekspresi=((0, "b"),), kedipan=(.5, 3.0), seed=3))
