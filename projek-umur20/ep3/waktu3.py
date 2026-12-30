import re, json, numpy as np, soundfile as sf
G='Masalahnya,@.28,1.36 sekarang@1.44,1.76 banyak@1.8,2.08 orang@2.16,2.4 cuma@2.48,2.64 melihat@2.72,2.96 hasil@3.12,3.28 akhirnya,@3.48,3.84 Bro.@4,4.187|Mereka@5.573,5.84 melihat@5.92,6.16 rumah,@6.24,7.04 tapi@7.08,7.28 nggak@7.32,7.44 melihat@7.52,7.84 berapa@8,8.16 lama@8.24,8.56 seseorang@8.6,9.04 mengumpulkan@9.093,9.6 uang@9.68,9.92 untuk@10,10.16 membelinya.@10.213,10.74|Melihat@12.08,12.32 kendaraan,@12.36,13.44 tapi@13.48,13.68 nggak@13.72,13.92 tahu@14,14.24 berapa@14.4,14.56 banyak@14.64,14.96 pengorbanan@15.04,15.52 di@15.56,15.6 baliknya.@15.68,16.32|Melihat@17.568,17.76 seseorang@17.84,18.24 sukses,@18.32,19.2 tapi@19.24,19.44 lupa@19.52,19.84 bahwa@20.08,20.32 orang@20.44,20.56 itu@20.72,20.88 juga@20.96,21.12 pernah@21.2,21.52 menjadi@21.6,21.84 pemula.@21.893,22.347|Dan@23.573,23.6 siapa@23.68,24 yang@24.04,24.08 menyuruh@24.16,24.48 lu@24.52,24.56 ikut@24.68,24.8 perlombaan@24.88,25.2 itu?@25.28,25.6|Bukan.@26.48,27.04 Terkadang,@27.52,28.16 bukan@28.4,28.64 keadaan@28.72,29.2 yang@29.24,29.28 memaksa@29.36,29.68 kita@29.76,29.84 berlari.@29.92,30.72 Tapi@31.2,31.28 kita@31.32,31.44 sendiri,@31.52,32.32 yang@32.4,32.48 terlalu@32.56,32.96 sibuk@33.04,33.36 membandingkan@33.44,33.92 kehidupan@34,34.48 dengan@34.52,34.72 orang@34.8,34.88 lain.@34.96,35.36|Tapi@36.393,36.72 gua@36.96,37.04 juga@37.12,37.28 mau@37.32,37.44 tanya@37.493,37.6 sesuatu.@37.68,38.24 Selama@38.944,39.12 dua@39.2,39.36 tahun@39.44,39.6 lu@39.64,39.68 kerja,@39.76,40.48 apa@40.6,40.72 yang@40.76,40.8 sudah@40.84,41 lu@41.04,41.12 bangun?@41.24,42|Penghasilan@42.6,42.96 lu@43.04,43.2 berkembang?@43.28,43.84 Kemampuan@44.667,45.04 lu@45.16,45.28 bertambah?@45.36,45.92 Ada@46.688,46.72 tabungan?@46.8,47.28 Ada@48.048,48.08 rencana@48.16,48.48 karier?@48.6,48.96 Lu@49.6,49.68 punya@49.76,49.92 target@50.08,50.24 yang@50.28,50.32 jelas?@50.4,50.88|Atau@51.84,52 jangan-jangan,@52.08,53.04 selama@53.12,53.36 ini@53.44,53.6 lu@53.64,53.68 cuma@53.76,53.92 bekerja,@53.96,54.8 menerima@54.84,55.2 gaji,@55.28,56 bayar@56.08,56.24 tagihan,@56.32,57.12 lalu@57.16,57.36 mengulang@57.413,57.76 semuanya@57.84,58.16 bulan@58.28,58.4 depan?@58.48,59.04'
R='Iya,@.16,.44 Gen.@.48,.88 Kadang@1.36,1.6 gua@1.68,1.76 merasa,@1.84,2.4 kayak@2.64,2.88 sedang@2.96,3.12 berlomba@3.2,3.6 dengan@3.64,3.84 orang@3.92,4.16 yang@4.2,4.24 garis@4.32,4.56 start-nya@4.68,4.96 aja,@5.16,5.68 udah@5.76,5.92 jauh@5.96,6.107 di@6.133,6.16 depan.@6.24,6.8|Ya...@8,8.96 keadaan.@9.04,9.92|Maksudnya?@11.027,11.76'
O={}
for k,S in (("G",G),("R",R)):
    x,sr=sf.read(f"ep3/{k.lower()}.wav"); h=sr//100; e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1)); th=.035*np.percentile(e,97); O[k]=[]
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
json.dump(O,open("ep3/kata.json","w"))
