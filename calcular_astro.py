import swisseph as s, json, datetime as dt
from scipy.optimize import brentq
F=s.FLG_MOSEPH|s.FLG_SPEED
names=['Sol','Luna','Mercurio','Venus','Marte','Júpiter','Saturno','Urano','Neptuno','Plutón','Nodo norte','Nodo sur']
ids=list(range(10))+[s.MEAN_NODE,-1]
signs='Aries Tauro Géminis Cáncer Leo Virgo Libra Escorpio Sagitario Capricornio Acuario Piscis'.split()
areas=['identidad','recursos y dinero','comunicación y aprendizaje','hogar y familia','creatividad','rutinas y bienestar','alianzas','recursos compartidos','estudios y horizontes','profesión','redes y proyectos','descanso e introspección']
themes=['identidad','emociones','comunicación','afecto y valores','acción','crecimiento','estructura','innovación','imaginación','transformación','dirección vital','patrones adquiridos']
asp={0:'conjunción',60:'sextil',90:'cuadratura',120:'trígono',180:'oposición'}
def pos(j,i):
 if i==-1:
  x=list(s.calc_ut(j,s.MEAN_NODE,F)[0]);x[0]=(x[0]+180)%360;return x
 return s.calc_ut(j,i,F)[0]
def angle(x):return (x+180)%360-180
def stamp(j):
 y,m,d,h=s.revjul(j-0.25);return (dt.datetime(y,m,d)+dt.timedelta(hours=h)).strftime('%Y-%m-%d %H:%M')
def chart(j):
 c,a=s.houses(j,9.93,-84.09,b'P')
 p=[pos(j,i)[0] for i in ids]
 return c,a,p
def house(x,c):return next(k+1 for k in range(12) if (x-c[k])%360 < (c[(k+1)%12]-c[k])%360)
def zodiac(x):return f'{signs[int(x//30)]} {x%30:.2f}°'
n=s.julday(1967,12,23,22.5);c,a,p=chart(n);targets=p+[a[0],a[1]];tn=names+['Ascendente','Medio Cielo']
def aspects(p):
 out=[]
 for i in range(len(p)):
  for k in range(i):
   v=abs(angle(p[i]-p[k]));q=min(asp,key=lambda x:abs(x-v))
   if abs(v-q)<=5:out.append(f'{tn[i]} {asp[q]} {tn[k]} (orbe {abs(v-q):.2f}°)')
 return out
def describe(j):
 cc,aa,pp=chart(j)
 return {'fecha':stamp(j),'asc':zodiac(aa[0]),'mc':zodiac(aa[1]),'casas':[f'{k+1}. {zodiac(x)} · {areas[k]}' for k,x in enumerate(cc)],'planetas':[f'{names[k]} {zodiac(x)} · casa {house(x,cc)}: {themes[k]} en {areas[house(x,cc)-1]}' for k,x in enumerate(pp)],'aspectos':aspects(pp+[aa[0],aa[1]])}
returns=[]
for y in [2026,2027]:
 j=s.julday(y,12,23,12);r=brentq(lambda t:angle(pos(t,0)[0]-p[0]),j-3,j+3);returns.append(describe(r))
start=s.julday(2026,12,1,6);end=s.julday(2028,1,1,6)
days={}
def add(j,t):
 k=stamp(j)[:10]
 if k in days:days[k].append(stamp(j)[11:]+' · '+t)
for k in range(int(end-start)):
 j=start+k;key=stamp(j+.01)[:10];days[key]=[]
for k in range(int(end-start)):
 j=start+k;key=stamp(j+.01)[:10];mid=j+.5
 for i,body in enumerate(ids):
  x=pos(mid,body);h=house(x[0],c)
  if i==1:days[key].append(f'Luna en {zodiac(x[0])} · casa {h}: {areas[h-1]}')
  for step in range(4):
   l=j+step/4;r=l+.25;v=pos(l,body);w=pos(r,body)
   for z,t in enumerate(targets):
    for q in [0,60,-60,90,-90,120,-120,180]:
     f=angle(v[0]-t-q);g=angle(w[0]-t-q)
     if f*g<0 and abs(f-g)<30:
      root=brentq(lambda u:angle(pos(u,body)[0]-t-q),l,r)
      add(root,f'{names[i]} {asp[abs(q)]} {tn[z]} natal · {themes[i]} y {themes[z] if z<len(names) else ("identidad" if z==len(names) else "profesión")}; '+('revisar tensiones y ajustar' if abs(q) in [90,180] else 'integrar y explorar posibilidades'))
   if v[3]*w[3]<0:
    root=brentq(lambda u:pos(u,body)[3],l,r);add(root,names[i]+(' inicia retrogradación' if w[3]<0 else ' retoma movimiento directo'))
   if int(v[0]//30)!=int(w[0]//30):
    boundary=(int(w[0]//30)*30 if w[3]>0 else int(v[0]//30)*30);root=brentq(lambda u:angle(pos(u,body)[0]-boundary),l,r);add(root,names[i]+' entra en '+signs[int(w[0]//30)])
  if i==1:
   for step in range(4):
    l=j+step/4;r=l+.25
    for q,label in [(0,'Luna nueva'),(90,'Cuarto creciente'),(180,'Luna llena'),(270,'Cuarto menguante')]:
     fun=lambda u:angle(pos(u,1)[0]-pos(u,0)[0]-q)
     if fun(l)*fun(r)<0 and abs(fun(l)-fun(r))<30:
      root=brentq(fun,l,r);h=house(pos(root,1)[0],c);add(root,f'{label} · casa {h}: {areas[h-1]}')
for fn,label in [(s.sol_eclipse_when_glob,'Eclipse solar'),(s.lun_eclipse_when,'Eclipse lunar')]:
 j=start-1
 while True:
  typ,times=fn(j,s.FLG_MOSEPH);j=times[0]
  if j>=end:break
  x=pos(j,0 if label=='Eclipse solar' else 1)[0];h=house(x,c)
  close=[]
  for k,t in enumerate(targets):
   v=abs(angle(x-t));q=min(asp,key=lambda q:abs(v-q))
   if abs(v-q)<=3:close.append(f'{asp[q]} {tn[k]} natal')
  add(j,f'{label} · {zodiac(x)} · casa {h}: {areas[h-1]}'+(' · '+', '.join(close) if close else ' · sin aspecto mayor natal dentro de 3°'));j+=1
for k in days:
 y,m,d=map(int,k.split('-'));j=s.julday(y,m,d,18)
 for i,body in enumerate(ids):
  x=pos(j,body)[0];h=house(x,c)
  if i!=1:days[k].append(f'{names[i]} en casa natal {h} · {themes[i]} en {areas[h-1]}')
  if i==1:continue
  for z,t in enumerate(targets):
   v=abs(angle(x-t));q=min(asp,key=lambda q:abs(v-q));orb=abs(v-q)
   if orb<=1:
    days[k].append(f'Activo · {names[i]} {asp[q]} {tn[z]} natal · orbe {orb:.2f}° · {areas[h-1]}')
 days[k].sort()
assert len(days)==396
assert len(returns)==2
assert all(days.values())
with open('astro-data.js','w',encoding='utf8') as f:f.write('window.ASTRO_DATA='+json.dumps({'natal':describe(n),'retornos':returns,'dias':days},ensure_ascii=False,separators=(',',':'))+';')
print(len(days),sum(map(len,days.values())))
