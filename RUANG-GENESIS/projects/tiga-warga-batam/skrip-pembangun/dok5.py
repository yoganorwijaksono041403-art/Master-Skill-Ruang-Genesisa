import yaml,json
from pathlib import Path
P=Path('projects/tiga-warga-batam');D=yaml.safe_load(open(P/'project.yaml'));tl=json.load(open(P/'build/timeline.json'))
seg=tl['segments'] if isinstance(tl,dict) else tl
(P/'dokumen').mkdir(exist_ok=True)
g=json.load(open('../../batam/foto/ambil.json'))
A={'bpbatam':('Mr.henry yansyah','CC BY-SA 4.0'),'batuaji':('Fredrik Moeladi','CC BY-SA 3.0'),'centre':('musnahterinjak','CC BY-SA 3.0'),'perumahan':('musnahterinjak','CC BY-SA 3.0'),'highrise':('musnahterinjak','CC BY-SA 3.0')}
f=lambda x:f"{int(x//60)}:{x%60:05.2f}"
o=['# Storyboard: '+D['project']['title'],'','Suara: Bambang (ElevenLabs). Adegan berlabel ILUSTRASI adalah rekonstruksi, bukan rekaman kejadian.','']
for i,(s,t) in enumerate(zip(D['segments'],seg)):
    h=s['shot'];ov=h.get('overlay',[]);im=[Path(q.get('path') or q['items'][0]['path']).name for q in ov if q['type'] in('arsip','photo')]
    gr=[q.get('text') or q.get('value') or ', '.join(z.get('text','') for z in q.get('items',[])) for q in ov if q['type'] in('kinetic','stat','list')]
    fx=[z['type'] for z in h.get('sfx',[])]
    a,b=t['start'],t['end']
    o+=[f"## {i+1}. {f(a)} – {f(b)} ({b-a:.1f} dtk)",f"- **Narasi:** {s['text']}",f"- **Visual:** {s['meaning']}",f"- **Gambar:** {', '.join(im) or 'animasi RUANG GENESIS, latar '+h['env']}",f"- **Kamera / transisi:** {h['camera']['move']} / {h['transition']}",f"- **Motion graphics:** {'; '.join(gr) or '-'}","- **Subtitle:** narasi, tanpa kata yang sudah tampil di grafis",f"- **SFX:** {', '.join(fx) or 'otomatis (transisi, ambience)'}",'']
open(P/'dokumen/storyboard.md','w').write('\n'.join(o))
o=['# Sumber fakta dan gambar','','## Fakta','',D['research']['notes'],'']
for c in D['research']['claims']: o+=[f"- **{c['claim']}** ({c['type']})"]+[f"  - {z}" for z in c['sources']]
o+=['','## Gambar','','Seluruh gambar adalah animasi buatan mesin RUANG GENESIS (karakter, lingkungan 3D, grafis). Tidak ada foto dalam video. Adegan rekaan berlabel ILUSTRASI; wajah para pemohon tidak ditiru. Tekstur dan model lingkungan: Poly Haven (CC0).']
open(P/'dokumen/sumber.md','w').write('\n'.join(o)); open(P/'dokumen/naskah-vo.md','w').write('# Naskah voice over\n\n'+open('../../batam/naskah.txt').read()); print('ok')
