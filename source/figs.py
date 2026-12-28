# Hand-coded SVG diagrams. Fixed light palette so they print and work in dark mode.
INK='#22302a';W='#8a5a33';G='#5f8a55';S='#dfe9ee';E_='#c9ab82';R='#c0392b';O='#e08a1e';B='#4a86a8';P='#f1c9a5';GR='#9aa39c'
def svg(w,h,b,title): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}"><rect width="{w}" height="{h}" fill="#fbfaf5"/>{b}</svg>'
def T(x,y,t,s=13,a='start',c=INK,b=0):
    weight = ' font-weight="bold"' if b else ''
    return f'<text x="{x}" y="{y}" font-family="Helvetica,Arial,sans-serif" font-size="{s}" text-anchor="{a}" fill="{c}"{weight}>{t}</text>'
def L(*p,c=INK,w=2,d='',f='none',cap='round'):
    dash = f' stroke-dasharray="{d}"' if d else ''
    pts=' '.join(f'{x},{y}' for x,y in p); return f'<polyline points="{pts}" fill="{f}" stroke="{c}" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"{dash}/>'
def PG(*p,f=GR,c=INK,w=1.5): return f'<polygon points="{" ".join(f"{x},{y}" for x,y in p)}" fill="{f}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>'
def C(x,y,r,f='none',c=INK,w=2): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{c}" stroke-width="{w}"/>'
def RC(x,y,w,h,f='none',c=INK,sw=1.5,r=0,t=''):
    extra = f' transform="{t}"' if t else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{c}" stroke-width="{sw}"{extra}/>'
def PA(d,f='none',c=INK,w=2,da=''):
    extra = f' stroke-dasharray="{da}"' if da else ''
    return f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{extra}/>'
def A(x1,y1,x2,y2,c=INK,w=2):
    import math
    a=math.atan2(y2-y1,x2-x1);h=9
    q=[(x2-h*math.cos(a+s*.45),y2-h*math.sin(a+s*.45)) for s in(1,-1)]
    q=[(round(x,1),round(y,1)) for x,y in q]
    return L((x1,y1),(x2,y2),c=c,w=w)+PG((x2,y2),*q,f=c,c=c,w=1)
def FL(x,y,s=1): # flame
    f=lambda a:round(a*s,1)
    return PA(f'M{x} {y} C{x-f(22)} {y-f(8)} {x-f(16)} {y-f(30)} {x-f(4)} {y-f(48)} C{x-f(4)} {y-f(34)} {x+f(6)} {y-f(36)} {x+f(6)} {y-f(26)} C{x+f(20)} {y-f(16)} {x+f(14)} {y-f(2)} {x} {y}Z',O,R,1.5)
F={}
def man(x,y,arms):
    o=C(x,y,11,P)+L((x,y+11),(x,y+55),w=5)+L((x,y+55),(x-14,y+90),w=5)+L((x,y+55),(x+14,y+90),w=5)
    for dx,dy in arms:o+=L((x,y+20),(x+dx,y+20+dy),w=5)
    return o
b=''
for i,(s,t) in enumerate([('V','Need help'),('X','Need medical help'),('N','No'),('Y','Yes'),('↑','Going this way')]):
    x=60+i*120
    b+=RC(x-42,16,84,72,'#e8efe0',G)
    b+={'V':L((x-20,28),(x,74),(x+20,28),w=9),'X':L((x-20,28),(x+20,74),w=9)+L((x+20,28),(x-20,74),w=9),'N':L((x-18,74),(x-18,28),(x+18,74),(x+18,28),w=9),'Y':L((x-20,28),(x,50),(x+20,28),w=9)+L((x,50),(x,74),w=9),'↑':L((x,76),(x,32),w=9)+L((x-16,48),(x,30),(x+16,48),w=9)}[s]
    b+=T(x,106,t,12,'middle')
b+=man(180,140,[(-30,-34),(30,-34)])+T(180,250,'YES, I need help',13,'middle',b=1)+man(430,140,[(-30,-34),(30,34)])+T(430,250,'NO, I do not need help',13,'middle',b=1)
F['signals']=svg(610,262,b,'Ground signals and body signals')
# tourniquet
b=''
def limb(x):
    return PA(f'M{x} 60 C{x+60} 50 {x+110} 54 {x+170} 66 L{x+170} 122 C{x+110} 130 {x+60} 134 {x} 128Z',P)
for i,t in enumerate(['1  Wide band, 5 to 7 cm above','2  Rod in the knot, twist until bleeding stops','3  Tie the rod down, write time']):
    x=15+i*215
    b+=limb(x)+PA(f'M{x+128} 84 q12 8 4 20 q-12 2 -10 -10Z',R,R)+RC(x+50,52,24,82,'#3d5a80')
    if i==0: b+=L((x+76,146),(x+122,146),c=B)+L((x+76,140),(x+76,152),c=B)+L((x+122,140),(x+122,152),c=B)+T(x+99,164,'5 to 7 cm',12,'middle',B)
    if i==1: b+=RC(x+22,86,80,9,W)+PA(f'M{x+30} 76 A36 36 0 0 1 {x+94} 72',c=R,w=2.5)+PG((x+98,80),(x+86,74),(x+97,68),f=R,c=R)+T(x+62,164,'pulse beyond is gone',12,'middle',B)
    if i==2: b+=RC(x+57,54,9,80,W)+RC(x+46,62,30,7,'#fff')+RC(x+46,118,30,7,'#fff')+T(x+62,40,'T 14:35',15,'middle',R,1)
    b+=T(x+85,22 if i!=2 else 22,t,12,'middle',b=1)
b=b.replace('2  Rod in the knot, twist until bleeding stops','2  Rod in the knot, twist')
F['tourniquet']=svg(640,176,b,'Tourniquet steps')
# cpr
b=L((20,190),(620,190),c=GR,w=3)
b+=C(70,166,18,P)+RC(90,150,150,34,'#7fa3b8',r=14)+RC(236,156,130,22,'#54636b',r=10) # lying
# rescuer kneeling, seen from side
b+=C(150,34,16,P)+PA('M152 52 C190 60 214 84 222 116',w=22,c='#b5563c')+PA('M222 116 L206 178 L262 182',w=16,c='#54636b')
b+=L((154,58),(150,146),w=10,c=P)+RC(136,140,28,10,P,r=4)
b+=A(112,70,112,140,c=R,w=3)+T(104,100,'5 to 6 cm',13,'end',R,1)+T(104,117,'100 to 120/min',12,'end',R)
b+=T(270,70,'Shoulders above hands',13)+L((266,66),(172,62),c=GR,w=1)+T(270,92,'Elbows locked',13)+L((266,88),(158,96),c=GR,w=1)
b+=C(480,120,24,P)+RC(445,146,70,46,'#7fa3b8',r=10)
b=b.replace(C(480,120,24,P)+RC(445,146,70,46,'#7fa3b8',r=10),'')
b+=RC(430,20,190,176,'#fff',GR,r=8)+C(525,46,15,P)+PA('M480 160 L484 78 Q525 62 566 78 L570 160Z','#7fa3b8')+L((525,76),(525,122),c='#fff',w=5)+C(525,108,11,R,R)+T(430+95,88+44+50,'',12)+T(525,186,'centre of the chest',12,'middle',INK,1)
F['cpr']=svg(640,204,b,'CPR hand position')
# recovery (view from above)
b=C(90,80,22,P)+PA('M112 86 C150 70 210 70 260 84',w=42,c='#7fa3b8')+PA('M260 86 L420 96',w=20,c='#3f4c53')+PA('M262 92 L330 138 L400 140',w=20,c='#54636b')
b+=PA('M132 100 L118 142 L78 142',w=12,c=P)+PA('M140 88 L112 112 L92 102',w=11,c=P)
b+=T(90,36,'Head tilted back, mouth down',12,'middle')+T(60,166,'Lower arm out in front',12)+T(330,176,'Top knee bent: stops rolling',12,'middle')+T(470,66,'Check breathing',13,'start',R,1)+T(470,84,'continuously',13,'start',R,1)+L((160,102),(172,150),c=GR,w=1)+T(150,166+18,'',12)
b+=T(232,30,'Hand under the cheek',12)+L((230,34),(100,100),c=GR,w=1)
F['recovery']=svg(600,192,b,'Recovery position')
# splint
b=PA('M30 70 C120 60 200 62 270 74 C360 66 470 70 540 78 L556 40 L590 44 L580 130 L540 128 C450 134 360 134 270 122 C200 134 120 138 30 132Z',P)
b+=RC(110,48,440,12,W)+RC(110,136,440,12,W)+PA('M112 64 h436',c='#eee3c8',w=7)+PA('M112 132 h436',c='#eee3c8',w=7)
for x in(140,215,320,390,500): b+=RC(x,40,16,116,'#fff',INK,1.5,3)
b+=L((352,84),(362,94),(352,102),(364,114),c=R,w=4)+T(358,30,'injury: no tie over it',12,'middle',R,1)+T(268,178,'knee',12,'middle')+T(560,178,'ankle',12,'middle')+T(60,178,'hip side',12,'middle')
F['splint']=svg(620,188,b,'Splint for a lower leg')
# latrine
b=PA('M0 90 L640 150 L640 300 L0 300Z',E_,'none',0)+PA('M0 90 L640 150',w=3,c=G)
b+=PA('M0 256 L640 270 L640 300 L0 300Z','#9cc3d8','none',0)+T(300,290,'groundwater',13,'middle','#1d4e6b',1)
b+=RC(60,70,44,200,'#e4eef3')+RC(52,62,60,12,W)+PA('M62 200 h40 v68 h-40z','#9cc3d8','none',0)+PG((44,30),(82,8),(120,30),f=W)+L((52,30),(52,62),w=4,c=W)+L((112,30),(112,62),w=4,c=W)+T(130,30,'well, uphill',13,b=1)
b+=RC(484,136,56,76,'#7a5b3a')+RC(476,58,72,80,'#d8b98b')+PG((466,62),(512,30),(558,62),f=W)+RC(500,78,24,58,'#a67c4d')+T(512,22,'latrine, downhill',13,'middle',b=1)
b+=A(300,84,116,66,c=B)+A(300,84,474,100,c=B)+T(296,72,'at least 30 m',14,'middle',B,1)
b+=A(560,190,560,214,c=R)+L((560,214),(560,264),c=R)+A(560,240,560,264,c=R)+T(570,244,'1.5 m',13,'start',R,1)+T(446,180,'1.5 to',12,'end')+T(446,196,'2 m deep',12,'end')
F['latrine']=svg(640,300,b,'Pit latrine distances')
# leanto
b=L((0,230),(640,230),c=G,w=3)+PG((90,226),(300,60),(318,66),(130,226),f=G)
for i in range(7): b+=L((104+i*30,216-i*24),(122+i*30,224-i*24),c='#3f6238',w=3)
b+=L((308,60),(308,230),c=W,w=9)+C(308,56,8,W)
b+=RC(150,206,150,22,'#7fa86f',r=8)+PA('M165 200 h110',c='#b5563c',w=16)+C(288,196,11,P)
b+=PA('M388 224 h60',c=W,w=12)+FL(405,218,1)+FL(428,218,.8)
b+=L((500,230),(480,120),c=W,w=6)
for i in range(6): b+=C(486+i*3-6,214-i*17,8,W)
b+=A(560,110,470,110,c=B)
b=b.replace(A(560,110,470,110,c=B),'')
b+=A(30,120,92,150,c=B)+A(30,150,86,180,c=B)+T(14,106,'wind',13,'start',B,1)+T(395,120,'long fire',13,'middle')+T(395,136,'one step away',13,'middle')+T(505,96,'reflector wall',13,'middle')+T(200,250,'bed 20 to 30 cm',13,'middle')+T(150,60,'branches 20 to 30 cm,',12,'middle')+T(150,76,'laid from the bottom up',12,'middle')+A(376,180,330,176,c=O)+A(470,150,440,172,c=O)
F['leanto']=svg(640,262,b,'Lean-to with long fire')
# debris hut
b=L((0,210),(640,210),c=G,w=3)+PA('M60 210 C120 170 330 50 430 44 C470 60 486 150 490 210Z','#a98f5a')
import random
random.seed(1)
for i in range(120):
    x=random.randint(100,470);top=210-(x-60)*.42 if x<440 else 60+(x-440)*2.4
    y=random.randint(int(max(top,60)),206);b+=L((x,y),(x+7,y-3),c=random.choice(['#8a6f3c','#c4a866','#6f7f45']),w=2)
b+=PG((130,206),(424,92),(440,206),f='#f6ecd2')+L((120,208),(446,86),c=W,w=8)+L((440,86),(440,210),c=W,w=9)
for i in range(6): b+=L((180+i*42,186-i*16),(190+i*42,208),c=W,w=3)
b+=RC(190,186,240,20,'#7fa86f',r=8)+PA('M215 178 h160',c='#b5563c',w=15)+C(395,174,11,P)
b+=T(530,60,'ridge pole at',12)+T(530,76,'hip height',12)+L((526,62),(446,88),c=GR,w=1)+T(110,70,'leaves or branches',12)+T(110,86,'60 to 100 cm thick',12,b=1)+L((190,94),(230,130),c=GR,w=1)+T(310,234,'filled bed, feet at the narrow end, door plugged with a bag of leaves',12,'middle')
F['debris']=svg(640,246,b,'Debris hut cut open')
# quinzhee
b=RC(0,200,640,50,S,'none',0)+PA('M90 200 C120 50 420 30 480 200Z',S,'#7b98a6',2.5)+PA('M150 200 L150 160 C190 80 360 76 396 160 L396 200 L420 200 L420 178 L472 178','none','none',0)
b+=PA('M150 168 C170 88 350 80 388 172 L470 176 L478 200 L370 200 L364 168Z','#fff','#7b98a6',2)+RC(160,152,200,16,'#7fa86f',r=6)+PA('M185 144 h120',c='#b5563c',w=15)+C(325,140,11,P)
b+=L((300,40),(294,112),c=W,w=4)+T(310,36,'air hole, stick kept in it',13,'start',R,1)
for x1,y1,x2,y2 in[(150,110,178,128),(210,72,226,102),(390,84,368,112)]: b+=L((x1,y1),(x2,y2),c=W,w=3)
b+=T(100,60,'30 cm sticks',12)+T(100,75,'show wall thickness',12)+L((170,80),(208,76),c=GR,w=1)+T(498,170,'door low, away',12)+T(498,186,'from the wind',12)+T(250,226,'sleeping platform higher than the door: cold air flows out',12,'middle')
F['quinzhee']=svg(640,250,b,'Quinzhee snow shelter')
# filter
b=PA('M200 20 L200 190 L236 226 L236 246 L264 246 L264 226 L300 190 L300 20',f='#fff',w=3)
for y,h,c in[(44,34,'#b9d3df'),(78,28,'#a9a69c'),(106,52,'#e7cf9c'),(158,32,'#3b3b3b')]: b+=RC(202,y,96,h,c,'none',0)
b+=PG((202,190),(298,190),(264,224),(236,224),f='#fff')+T(330,66,'cloudy water, already settled',13)+T(330,96,'gravel 5 cm',13)+T(330,136,'fine washed sand 15 cm',13)+T(330,178,'crushed charcoal 10 cm',13)+T(330,212,'cloth, several layers',13)
for y,x in[(62,298),(92,298),(132,298),(174,298),(208,282)]: b+=L((x,y),(324,y),c=GR,w=1)
b+=L((250,250),(250,266),c=B,w=3)+RC(214,268,72,46,'#e4eef3',r=6)+RC(217,288,66,23,'#9cc3d8','none',0)+T(330,298,'then BOIL or chlorinate',14,'start',R,1)
F['filter']=svg(600,326,b,'Layered water filter')
# feather
b=PG((40,70),(560,62),(560,84),(40,92),f='#d9b27c')
for i in range(11):
    x=300+i*22;b+=PA(f'M{x} 66 c-14 -8 -26 -34 -10 -44 c12 -6 20 8 10 14',c='#a8742f',w=2.5)
    b+=PA(f'M{x+6} 84 c-14 8 -26 34 -10 42 c12 6 20 -8 10 -14',c='#a8742f',w=2.5)
b+=T(150,116,'dry split stick, thumb-thick',13,'middle')+T(420,150,'thin curls still attached: light them from below',13,'middle')
F['feather']=svg(600,160,b,'Feather stick')
# bowdrill
b=RC(120,220,330,20,'#d9b27c')+PG((300,220),(292,240),(314,240),f='#5a4326')+PA('M286 246 q16 -10 34 0z','#3b2b17','none',0)+RC(292,70,18,150,W,r=5)+RC(262,52,78,20,'#777',r=8)
b+=PA('M120 170 Q300 226 500 150',c=W,w=7)+L((124,170),(292,146),c='#444',w=3)+L((310,142),(496,152),c='#444',w=3)
for y in(140,146,152): b+=L((290,y),(312,y-4),c='#444',w=3)
b+=A(400,110,480,110,c=R)+A(400,110,330,110,c=R)+T(410,98,'long even strokes',12,'middle',R)
b+=T(350,56,'hand hold, greased hole',13)+T(280,100,'drill 2 × 20 cm',13,'end')+T(500,184,'bow, slightly flexible',13,'middle')+T(130,214,'board 1.5 to 2 cm',13)+T(330,262,'notch, 1/8 of the circle: dust collects here',13)
F['bowdrill']=svg(640,276,b,'Bow drill')
# firelays
b=''
names=['Tepee','Log cabin','Long log fire','Swedish torch','Dakota hole'];use=['quick, boiling','coals, cooking','heat all night','cook on top','wind, low light']
for i,n in enumerate(names): b+=T(64+i*128,150,n,13,'middle',b=1)+T(64+i*128,167,use[i],12,'middle')
b+=L((0,128),(640,128),c=G,w=2)
for dx in(-34,-18,18,34): b+=L((64+dx,126),(64-dx*.12,44),c=W,w=7)
b+=FL(66,124,.9)
for k in range(4):
    y=120-k*17
    b+=(RC(152,y-8,80,13,W,r=6) if k%2 else C(160,y,8,W)+C(224,y,8,W))
b+=FL(192,122,1.1)
b+=RC(272,104,96,20,W,r=10)+RC(272,70,96,20,W,r=10)+FL(300,106,.45)+FL(322,106,.5)+FL(346,106,.45)+L((282,126),(282,50),c=W,w=4)+L((358,126),(358,50),c=W,w=4)
b+=RC(424,54,48,72,W,r=4)+L((440,54),(440,108),w=3)+L((456,54),(456,108),w=3)+FL(448,58,.8)
b+=PA('M520 128 h112 v18 h-112z','#fbfaf5','none',0)
b=b.replace(T(64+4*128,150,names[4],13,'middle',b=1)+T(64+4*128,167,use[4],12,'middle'),'').replace(PA('M520 128 h112 v18 h-112z','#fbfaf5','none',0),'')
b+=PA('M516 60 h124 v68 h-124z',E_,'none',0)+PA('M536 60 h30 v50 h28 l14 -50 h16 l-20 66 h-68z','#fbfaf5',INK,1.5)+FL(552,122,.75)+L((516,60),(640,60),c=G,w=3)+A(630,40,618,62,c=B)+T(612,32,'air',12,'middle',B)+T(576,150,names[4],13,'middle',b=1)+T(576,167,use[4],12,'middle')
F['firelays']=svg(644,176,b,'Five fire lays')
# fishtrap
b=RC(0,20,410,150,'#dcebf1','none',0)+PA('M60 50 L300 50 Q350 95 300 140 L60 140',c=W,w=4)+L((60,50),(170,84),c=W,w=4)+L((60,140),(170,106),c=W,w=4)
for x in(110,150,190,230,270): b+=L((x,50),(x,140),c=W,w=1.2)
b+=A(10,95,150,95,c=B)
def fish(x,y,s=1): return PA(f'M{x} {y} q{22*s} {-16*s} {44*s} 0 q{-22*s} {16*s} {-44*s} 0z M{x} {y} l{-12*s} {-9*s} v{18*s}z','#8fa9a0',INK,1.5)+C(x+36*s,y-2*s,1.5,INK)
b+=fish(220,84)+fish(240,116)+T(180,40,'funnel: easy in, hard out',13,'middle')+T(200,164,'opening towards the shore, stones inside as weight',12,'middle')
b+=L((520,20),(520,90),c='#444',w=2)+PG((484,86),(520,92),(560,84),(520,98),f='#eee3c8')+T(520,124,'gorge hook',13,'middle',b=1)+T(520,141,'bone or hard wood, 3 cm,',12,'middle')+T(520,156,'tied in the middle, hidden in bait',12,'middle')
F['fishtrap']=svg(640,176,b,'Fish trap and gorge hook')
# deadfall figure-4
b=L((0,226),(640,226),c=G,w=3)
b+=PG((110,214),(330,72),(352,104),(134,226),f='#a9a9a0')
b+=L((318,226),(318,70),c=W,w=9)
b+=L((250,170),(420,170),c='#b98049',w=8)
b+=L((302,62),(402,166),c='#6e4524',w=8)
b+=C(250,170,6,R,R)+T(238,196,'bait',13,'middle',R,1)
b+=T(440,60,'1  upright post',13)+L((436,56),(324,90),c=GR,w=1)+T(440,112,'2  diagonal: holds up the weight',13)+L((436,108),(368,130),c=GR,w=1)+T(440,164,'3  trigger bar with bait, notched',13)+T(440,180,'into both the post and diagonal',13)+T(150,100,'flat stone, 5 times',12,'middle')+T(150,116,'the prey weight',12,'middle')
F['deadfall']=svg(660,236,b,'Figure-four deadfall')
# felling
b=L((0,250),(640,250),c=G,w=3)+RC(120,20,110,230,'#d9b27c')+PG((230,160),(230,206),(200,206),f='#fbfaf5')
b=b.replace(PG((230,160),(230,206),(200,206),f='#fbfaf5'),PG((231,168),(231,206),(200,206),f='#fbfaf5'))
b+=PG((119,190),(188,190),(188,196),(119,196),f='#fbfaf5')+RC(189,188,11,20,R,R)
b+=A(270,60,370,60,c=R,w=4)+T(380,65,'falls this way',14,'start',R,1)+T(270,176,'notch: 1/4 of the diameter',13)+L((266,176),(224,190),c=GR,w=1)+T(270,214,'hinge: 1/10, never cut through',13,'start',R,1)+L((266,210),(196,200),c=GR,w=1)+T(20,170,'back cut',13)+T(20,186,'2 to 5 cm',13)+T(20,202,'higher',13)
b+=C(540,150,10,W)+A(531,143,490,104,c=B)+A(531,157,490,196,c=B)+A(552,150,612,150,c=R)+T(540,92,'escape paths',12,'middle',B)+T(540,216,'45° backwards',12,'middle',B)
F['felling']=svg(640,262,b,'Felling cut')
# compass
b=RC(20,20,240,200,'#eaf0dd',G)+PA('M20 170 C80 130 140 190 260 130',c=B,w=3)
for x in(70,120,170,220): b+=L((x,20),(x,220),c='#b9c6a5',w=1)
b+=C(70,180,5,R,R)+T(58,200,'A',14,b=1)+C(200,60,5,R,R)+T(210,58,'B',14,b=1)+L((70,180),(200,60),c=R,w=2,d='6 4')
b+='<g transform="translate(150,128) rotate(47)">'+RC(-26,-62,52,120,'#ffffff',INK,1.5,5).replace('fill="#ffffff"','fill="#ffffff" fill-opacity="0.75"')+A(0,-30,0,-56)+C(0,14,22,'#fff')+'<g transform="rotate(-47 0 14)">'+L((0,28),(0,0),c=R,w=4)+L((-7,28),(-7,2),c=GR,w=1)+L((7,28),(7,2),c=GR,w=1)+'</g></g>'
b+=T(140,240,'1  Edge from A to B.  2  Turn housing',12,'middle')+T(140,255,'until its lines match north on the map',12,'middle')
b+=C(430,120,62,'#fff')+T(430,50,'N',14,'middle',b=1)
b+='<g transform="rotate(12 430 120)">'+PG((430,68),(422,120),(438,120),f=R)+PG((430,172),(422,120),(438,120),f='#fff')+'</g>'+L((430,120),(430,62),c=B,w=2,d='5 4')+T(520,70,'red needle points to',12)+T(520,85,'magnetic north, in',12)+T(520,100,'Finland 8 to 15° east',12)+T(430,214,'3  Subtract east declination, hold level, turn',12,'middle')+T(430,229,'your body until the needle is in its arrow, walk',12,'middle')
F['compass']=svg(660,264,b,'Compass bearing')
# polaris
b=RC(0,0,330,240,'#1f2f46','none',0)
pl=[(60,190),(108,178),(134,160),(160,140),(170,100+30),(222,140),(224,100)]
pl=[(30,120),(66,112),(92,126),(122,140),(126,176),(178,178),(186,138)]
def st(x,y,r=3.2): return C(x,y,r,'#fff','#fff',0)
b+=L(*pl,(122,140),c='#8fb0d8',w=1.5)
for p in pl:b+=st(*p)
b+=L((178,178),(186,138),(222,-42+0+0) if 0 else (186,138),c='#fff',w=1)
b+=L((186,138),(214,28),c=O,w=1.5,d='5 5')+st(214,28,5)+T(226,32,'North Star',13,'start','#fff',1)+T(212,96,'5 × this distance',12,'start',O)+T(192,176,'outer edge',12,'start','#fff')+T(90,206,'The Plough (Big Dipper)',12,'middle','#fff')+T(214,232,'straight down to horizon = north',12,'middle','#fff')+L((214,40),(214,216),c='#8fb0d8',w=1,d='2 5')
b+=RC(334,0,316,240,'#efe6cf','none',0)+L((490,150),(490,60),c=W,w=7)+L((490,150),(420,106),c='#777',w=5)+L((490,150),(556,106),c='#777',w=5)+C(420,106,5,R,R)+C(556,106,5,R,R)+L((380,106),(592,106),c=B,w=2)+T(368,111,'W',15,'middle',B,1)+T(606,111,'E',15,'middle',B,1)+T(414,130,'1st mark',12,'middle')+T(566,130,'after 30 min',12,'middle')+C(520,206,13,O,O)+T(546,211,'sun',13)+T(492,24,'Shadow stick',14,'middle',b=1)+T(492,42,'N',15,'middle',B,1)+T(420,211,'S',15,'middle',B,1)
F['polaris']=svg(650,240,b,'North Star and shadow stick')
# fallout
b=L((0,220),(660,220),c=G,w=3)
def pc(x,y,t,c): return RC(x-24,y-15,48,21,c,INK,1,5)+T(x,y,t,12,'middle','#fff',1)
b+=RC(40,120,110,100,'#ead9b8')+PG((30,120),(95,70),(160,120),f=W)+RC(50,221,90,44,'#cfc8ba')+pc(95,176,'50 %','#c0392b')+pc(95,250,'10 %','#d98324')+T(95,290,'wooden house, cellar',12,'middle')
b+=RC(230,30,180,190,'#c9c9c4')+RC(240,221,160,44,'#b5b2a8')
for y in(68,106,144,182): b+=L((230,y),(410,y),w=1.5)
b+=pc(320,54,'10 %','#d98324')+pc(256,130,'10 %','#d98324')+pc(330,130,'1 %','#3f7d4a')+pc(330,250,'0.5 %','#3f7d4a')+pc(320,206,'5 %','#d98324')+T(320,290,'block of flats: middle floors, centre, cellar',12,'middle')
b+=RC(470,120,150,100,'#fbfaf5','none',0)+PA('M460 220 Q545 150 636 220',f=E_,w=1.5)+RC(505,222,84,44,'#e4e0d5')+pc(547,250,'0.1 %','#3f7d4a')+T(547,290,'90 cm of earth above',12,'middle')+T(547,140,'100 % outside',13,'middle',R,1)
F['fallout']=svg(660,300,b,'Radiation protection of buildings')
if __name__=='__main__':
    import os;os.makedirs('/root/g/build/f',exist_ok=True)
    h='<body style="columns:2;margin:8px">'+''.join(f'<div style="break-inside:avoid;margin:6px"><b>{k}</b><br>{v}</div>' for k,v in F.items())
    open('/root/g/build/figs.html','w').write(h)
