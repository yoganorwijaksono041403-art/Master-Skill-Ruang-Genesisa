# render semua klip yang belum lengkap (frame yang sudah ada dilewati), lalu proses akhir tiap klip
cd /tmp/claude-0/s/483400124632/scratchpad/engine/RUANG-GENESIS; N=../../natal3d
for n in retak sakit kintsugi undang sajadah yerusalem gulungan harta patung iringan lilin papan madinah kendi bayangan gembok pedang bertetangga simpul akidah mushaf perisai rumah adil kata pelita neraca; do
  .venv-blender/bin/python $N/b.py final $n 2>&1 | grep -E "^##|Error|error"; python3 $N/pasca.py $n; done
.venv-blender/bin/python $N/c.py final desember,domino 2>&1 | grep -E "^##|Error|error"; python3 $N/pasca.py desember domino; echo SEMUA-SELESAI
