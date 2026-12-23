exec(open('../prop5.py').read().split('# pasal')[0])
import math
# meja hakim berukir
q=kayu(1300,560,(120,66,36));d=ImageDraw.Draw(q)
d.rectangle([0,0,1300,58],fill=(12,74,50));d.rectangle([0,50,1300,64],fill=(8,48,33));d.line([(0,3),(1300,3)],fill=(60,140,104),width=5)
for i in range(4):
    x=34+i*312;d.rounded_rectangle([x,120,x+296,520],18,fill=(142,80,44),outline=(70,34,18),width=9);d.rounded_rectangle([x+22,142,x+274,498],12,outline=(188,118,68),width=5)
    cx,cy=x+148,320
    for k in range(12):
        a=k*math.tau/12;d.polygon([(cx+math.cos(a-.2)*34,cy+math.sin(a-.2)*34),(cx+math.cos(a)*104,cy+math.sin(a)*104),(cx+math.cos(a+.2)*34,cy+math.sin(a+.2)*34)],fill=(176,106,60),outline=(84,42,22))
    d.ellipse([cx-32,cy-32,cx+32,cy+32],fill=(196,128,74),outline=(84,42,22),width=5)
d.rounded_rectangle([500,70,800,132],6,fill=(238,236,228),outline=(120,116,108),width=3);d.text((650,101),'HAKIM',font=b(40),fill=(24,22,24),anchor='mm')
q.save(D/'meja.png')
# kartu hak
p=kertas(1000,800,(243,238,226));d=ImageDraw.Draw(p);d.text((500,88),'HAK WARGA MISKIN',font=t(66),fill=(38,30,26),anchor='mm');d.line([(110,150),(890,150)],fill=(170,130,60),width=5)
for i,s in enumerate(('Tempat tinggal','Kebutuhan dasar','Perlindungan sosial')):
    y=250+i*120;d.rounded_rectangle([120,y-38,196,y+38],10,outline=(60,50,44),width=7);d.text((240,y),s,font=b(56),fill=(38,30,26),anchor='lm')
d.text((500,740),'Ilustrasi pernyataan pemohon',font=b(30),fill=(110,96,80),anchor='mm')
c=Image.new('RGBA',(820,190),(0,0,0,0));e=ImageDraw.Draw(c);e.rounded_rectangle([6,6,813,183],20,outline=(196,30,38,255),fill=(250,240,232,238),width=13);e.text((410,95),'BELUM DITERIMA',font=t(84),fill=(196,30,38,235),anchor='mm')
c=c.rotate(13,expand=True,resample=Image.BICUBIC);p=p.convert('RGBA');p.save(D/'hak0.png');p.alpha_composite(c,(75,360));p.save(D/'hak.png')
