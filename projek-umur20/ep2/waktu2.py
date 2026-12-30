import re, json, numpy as np, soundfile as sf
G="Hmm.@.48,.64 Jadi,@1.2,1.84 lu@2.24,2.4 merasa@2.48,2.8 sedang@2.88,3.04 diminta@3.12,3.52 memanen@3.64,3.92 sesuatu...@4,5.2 yang@5.28,5.36 bahkan@5.44,5.84 belum@5.96,6.08 selesai@6.12,6.4 lu@6.48,6.56 tanam?@6.68,7.04|Hahaha.@8.773,9.36 Pelan-pelan,@10.011,10.693 Bro.@10.827,11.04 Kopi@11.44,11.68 gua@11.76,11.84 aja@11.96,12.08 belum@12.16,12.24 datang,@12.32,13.04 masalah@13.16,13.52 lu@13.6,13.68 udah@13.72,13.84 satu@13.88,14.08 truk.@14.16,14.64|Menurut@15.745,15.92 gua,@16,16.4 ada@16.72,16.88 dua@17.04,17.28 hal@17.36,17.52 yang@17.6,17.76 harus@17.84,18.08 lu@18.12,18.16 pisahkan.@18.24,18.88|Pertama,@20.043,20.6 keinginan@20.8,21.2 seseorang@21.28,21.84 untuk@21.92,22.08 memiliki@22.16,22.48 pasangan@22.56,22.96 yang@23.04,23.12 bertanggung@23.24,23.52 jawab.@23.6,24.08 Itu@24.4,24.64 wajar.@24.68,25.2|Kedua,@26.153,26.84 menuntut@27.04,27.44 seseorang@27.52,28 yang@28.08,28.16 baru@28.32,28.56 memulai@28.64,28.96 hidup,@29.08,29.6 agar@29.72,29.84 punya@29.92,30.16 pencapaian@30.2,30.72 seperti@30.8,31.12 orang@31.2,31.44 yang@31.48,31.52 sudah@31.6,31.92 puluhan@31.96,32.4 tahun@32.56,32.88 membangun@32.933,33.28 kariernya.@33.32,33.84 Itu@34.592,34.72 perlu@34.88,35.2 dipertanyakan.@35.24,36.52|Gua@37.12,37.2 nggak@37.28,37.413 bilang@37.44,37.6 begitu.@37.68,38.72|Orang@39.28,39.44 tua@39.52,39.76 pasti@39.92,40.28 ingin@40.32,40.56 anaknya@40.6,40.88 hidup@40.92,41.12 nyaman.@41.16,42 Mereka@42.04,42.32 mungkin@42.4,42.64 punya@42.72,42.88 kekhawatiran@42.92,43.44 sendiri.@43.56,44.4|Tapi@44.953,45.2 keamanan@45.28,45.68 finansial@45.76,46.4 nggak@46.56,46.72 bisa@46.88,47.12 dibangun@47.2,47.68 hanya@47.76,48.08 dengan@48.16,48.32 tuntutan.@48.36,48.96|Harus@49.92,50.08 ada@50.16,50.32 proses,@50.44,51.52 kemampuan,@51.587,52.8 kesempatan,@52.933,54.08 dan@54.16,54.24 perencanaan.@54.32,55.28"
R="Nah!@.16,.72 Itu@.88,1.2 maksud@1.24,1.52 gua!@1.6,2.04|Serius,@3.84,4.28 Gen.@4.32,4.84 Kadang@5.184,5.44 gua@5.48,5.52 sampai@5.6,5.84 mikir,@5.88,6.72 apa@6.84,6.96 gua@7.04,7.12 yang@7.16,7.2 terlalu@7.28,7.52 lambat,@7.6,8.4 atau@8.54,8.6 memang@8.64,8.8 ekspektasi@8.88,9.36 orang@9.48,9.6 sekarang@9.68,10 yang@10.08,10.16 terlalu@10.2,10.4 tinggi?@10.48,10.82|Berarti,@12.36,13.2 menurut@13.36,13.76 lu@13.84,13.92 mereka@14,14.24 salah?@14.32,14.88"
O={}
for k,S in (("G",G),("R",R)):
    x,sr=sf.read(f"ep2/{k.lower()}.wav"); h=sr//100; e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1)); th=.035*np.percentile(e,97); O[k]=[]
    L=[[(w.split("@")[0],*map(float,w.split("@")[1].split(","))) for w in l.split()] for l in S.split("|")]
    for i,l in enumerate(L):
        lo=L[i-1][-1][2] if i else 0; hi=L[i+1][0][1] if i+1<len(L) else len(x)/sr
        # batas nyata dari energi: mulai sebelum kata pertama, akhir sesudah kata terakhir
        a=l[0][1]; j=int(a*100)
        if e[min(j,len(e)-1)]>th:
            while j>int(lo*100) and e[j-1]>th: j-=1
        else:
            while j<int(l[0][2]*100) and e[j]<th: j+=1
        b=int(l[-1][2]*100)-1; b=min(b,len(e)-1)
        if e[b]>th:
            while b<min(len(e)-1,int(hi*100)-2) and e[b+1]>th: b+=1
        else:
            while e[b]<th: b-=1
        A,B=max(0,j/100-.04),min(len(x)/sr,b/100+.10); w=[[q,max(s,j/100)-A,min(t,b/100+.03)-A] for q,s,t in l]
        # celah nyata: akhir kata bertanda baca dipotong ke titik diam
        for q in w:
            if q[0][-1] in ",.?!":
                m=int((q[2]+A)*100)-1
                while m>int((q[1]+A)*100)+8 and e[min(m,len(e)-1)]<th: m-=1
                q[2]=m/100+.02-A
        w[0][1]=j/100-A; O[k].append(dict(seg=[A,B],w=w)); print(k,i,round(A,2),round(B,2)," ".join(f"{q}@{s:.2f}-{t:.2f}" for q,s,t in w)[:200])
json.dump(O,open("ep2/kata.json","w"))
