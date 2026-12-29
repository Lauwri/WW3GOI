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
# leanto
b=RC(0,194,640,12,'#d7e2c9','none',0)+L((0,194),(640,194),c=G,w=3)
b+=L((94,191),(390,44),w=7,c='#386c63')+C(390,44,7,W)
b+=L((390,51),(390,194),c=W,w=6)+L((92,192),(87,174),w=5)
b+=RC(204,171,163,21,'#7fa86f',r=6)+PA('M222 160 h111',c='#b5563c',w=17)+C(352,155,12,P)
b+=A(28,85,144,85,c=B)+A(28,112,112,112,c=B)+T(28,65,'Wind',15,c=B,b=1)
b+=T(230,40,'Tarp',15,b=1)+L((247,48),(267,96),c=INK,w=1)
b+=T(415,76,'Keep the exit clear',14,b=1)+A(419,110,559,110,c=G,w=3)
b+=T(415,156,'No fires or stoves',14,c=R,b=1)+T(415,174,'near the shelter',14,c=R,b=1)
b+=T(284,224,'Dry insulation under the whole body',14,'middle',b=1)
F['leanto']=svg(640,238,b,'Side view of a tarp shelter with the low edge facing the wind and an insulated bed')
# debris hut
b=L((0,196),(640,196),c=G,w=3)
b+=PG((48,194),(401,26),(463,49),(463,76),(408,64),(126,194),f='#bd9d6c')
for i in range(10):
    x=62+34*i
    y=190-16*i
    b+=L((x,y),(x+34,y-13),c='#79562d',w=2)
b+=L((110,193),(406,58),(457,69),c=W,w=8)+L((420,62),(420,192),c=W,w=8)
b+=RC(200,172,212,22,'#7fa86f',r=6)+PA('M220 161 h144',c='#b5563c',w=15)+C(386,155,12,P)
b+=T(32,44,'Light, dry insulation',14,b=1)+L((169,50),(225,121),w=1)
b+=T(502,94,'Open exit',14,b=1)+A(451,120,577,120,c=G,w=3)
b+=T(300,222,'Dry bed, feet at the narrow end',14,'middle',b=1)
F['debris']=svg(640,236,b,'Section through a debris hut showing insulation and an unobstructed exit')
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
# firelays
b=L((56,118),(584,118),c=G,w=2)
for dx in (-43,-22,22,43):
    b+=L((170+dx,114),(170-dx*.12,28),c=W,w=7)
b+=FL(170,114,1.1)+T(170,147,'Tepee',15,'middle',b=1)
for k in range(4):
    y=109-k*18
    b+=RC(408,y-8,104,15,W,r=7) if k%2 else C(420,y,8,W)+C(500,y,8,W)
b+=FL(460,107,1.5)+T(460,147,'Log cabin',15,'middle',b=1)
F['firelays']=svg(640,162,b,'Tepee and low log cabin arrangements for kindling')
# fishtrap
b=RC(0,20,410,150,'#dcebf1','none',0)+PA('M60 50 L300 50 Q350 95 300 140 L60 140',c=W,w=4)+L((60,50),(170,84),c=W,w=4)+L((60,140),(170,106),c=W,w=4)
for x in(110,150,190,230,270): b+=L((x,50),(x,140),c=W,w=1.2)
b+=A(10,95,150,95,c=B)
def fish(x,y,s=1): return PA(f'M{x} {y} q{22*s} {-16*s} {44*s} 0 q{-22*s} {16*s} {-44*s} 0z M{x} {y} l{-12*s} {-9*s} v{18*s}z','#8fa9a0',INK,1.5)+C(x+36*s,y-2*s,1.5,INK)
b+=fish(220,84)+fish(240,116)+T(180,40,'funnel: easy in, hard out',13,'middle')+T(200,164,'opening towards the shore, stones inside as weight',12,'middle')
F['fishtrap']=svg(410,176,b,'Fish trap')
# compass
b=RC(16,18,266,188,'#ecf1e0',G)
for x in range(52,282,48):
    b+=L((x,19),(x,205),c='#b1c8b3',w=1)
b+=A(52,170,52,54,c=INK)+T(52,43,'Grid N',12,'middle',b=1)
b+=C(52,170,5,R,R)+T(40,190,'A',14,b=1)
b+=A(52,170,244,118.55,c=R,w=3)+C(244,118.55,4,R,R)+T(254,111,'B',14,b=1)
b+=PA('M52 105 A65 65 0 0 1 114.8 153.2',c=B)+T(111,113,'75°',16,c=B,b=1)
b+=T(149,229,'Grid bearing from A to B',13,'middle',b=1)
b+=T(323,38,'Example only',15,b=1)
b+=T(323,66,'Magnetic north is 12° east of grid north.',14)
b+=T(323,92,'Subtract 12° from the grid bearing.',14)
b+=RC(323,110,300,51,'#e1eef2',B,r=5)+T(473,144,'75° − 12° = 63°',23,'middle',b=1)
b+=T(323,189,'Set the magnetic bearing to 63°.',14,b=1)
b+=T(323,215,'Use your map’s local correction.',13)
F['compass']=svg(650,246,b,'Example grid bearing of 75 degrees adjusted for magnetic north 12 degrees east of grid north')
# polaris
b=RC(0,0,650,246,'#1f2f46','none',0)
# Merak to Dubhe is (4, -26). Extend that vector exactly five times.
pl=[(35,135),(71,131),(107,147),(138,159),(145,186),(192,188),(196,162)]
b+=L(*pl,pl[3],c='#8fb0d8',w=1.5)
for x,y in pl:
    b+=C(x,y,3.8,'#fff','#fff',0)
b+=L((196,162),(216,32),c=O,w=2,d='4 4')
for i in range(1,5):
    x,y=196+4*i,162-26*i
    b+=L((x-5,y),(x+5,y),c=O,w=1.5)
b+=C(216,32,5,'#fff','#fff',0)+T(232,37,'Polaris',15,c='#fff',b=1)
b+=T(211,166,'Dubhe',13,c='#fff')+T(207,193,'Merak',13,c='#fff')
b+=T(35,222,'The Plough (Big Dipper)',14,c='#fff',b=1)
b+=T(321,77,'Follow the outer edge',16,c='#fff',b=1)
b+=T(321,103,'From Merak, look through Dubhe.',14,c='#fff')
b+=T(321,126,'Continue about five more such gaps.',14,c='#fff')
b+=T(321,166,'The point on the horizon below',14,c='#fff')
b+=T(321,187,'Polaris is close to true north.',14,c='#fff')
F['polaris']=svg(650,246,b,'Merak to Dubhe, then about five times that distance to Polaris')
# fallout
b=RC(0,186,650,80,'#ebdfce','none',0)+L((0,186),(650,186),c=W,w=2)
b+=RC(50,27,246,159,'#e3e5e3',sw=3)+RC(50,186,246,61,'#d0d5d3',sw=3)
for y in (80,133):
    b+=L((50,y),(296,y),w=2)
for x in (119,227):
    b+=L((x,27),(x,247),w=1.5)
for y,label in ((106,'Centre'),(216,'Cellar')):
    b+=RC(125,y-19,96,38,'#316650','none',0,3)+T(173,y+5,label,14,'middle','#fff',1)
b+=T(330,44,'Fallout shelter',17,b=1)
b+=T(330,77,'Use a substantial building.',14)
b+=T(330,101,'Get away from windows, the roof',14)
b+=T(330,122,'and outside walls.',14)
b+=T(330,161,'Choose a safe cellar or interior room.',14,b=1)
b+=T(330,212,'Follow official instructions.',14,b=1)
b+=T(330,235,'Protection varies by building.',14)
F['fallout']=svg(650,266,b,'Fallout shelter options in the centre or cellar of a substantial building')
if __name__=='__main__':
    from pathlib import Path
    import argparse
    parser=argparse.ArgumentParser(description='Write a local preview of guide figures.')
    parser.add_argument('output', type=Path, nargs='?', default=Path('build/figs.html'))
    output=parser.parse_args().output
    output.parent.mkdir(parents=True,exist_ok=True)
    h='<!doctype html><meta charset="utf-8"><title>Guide figures</title><style>svg {max-width:100%;height:auto}</style>'
    h+='<body style="columns:680px;margin:8px">'+''.join(f'<div style="break-inside:avoid;margin:6px"><b>{k}</b><br>{v}</div>' for k,v in F.items())+'</body>'
    output.write_text(h,encoding='utf-8')
