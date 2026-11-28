"""Independent finite integer overlap fixtures and provider effects."""
from dataclasses import dataclass,replace
import random
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
H=lambda n:((n&65535)^32768)-32768
@dataclass(frozen=True)
class Case:
 x:int=0;z:int=0;half:int=4;before:int=16;after:int=16;pattern:int=0;mutation:int=0;bank:int=0;out_count:int=1;delta:int=3;matrix:int=0;limit:int=96;seed:int=0;phase:int=0;realm:int=0;alias:int=0;caller:int=0

def record(c,b,i,context=False):
 p=c.pattern;w=(0,1,3,32767,32768,65535)[(i+p+b)%6];d=(0,2,7,32767,32769,65535)[(3*i+p+b)%6]
 if p%8==3:w,d=65535,1
 if p%8==4:w,d=1,65535
 if p%8 in(5,7):w=d=3
 extent=max(w,d);x,z=c.x+b*11+i*3,c.z-b*7-i*2
 if p%8 in(1,2):
  edge=c.half+extent+(p%8==2);x,z=c.x+b*11,c.z-b*7
  if i%4==0:x+=edge
  elif i%4==1:x-=edge
  elif i%4==2:z+=edge
  else:z-=edge
 elif p%8==5:x,z=c.x+b*11,c.z-b*7
 elif p%8==6:x,z=(-32768,32767)[i%2],(32767,-32768)[i%2]
 elif p%8==7:x,z=(30000,-30000)[i%2],(-30000,30000)[i%2]
 flags=(0,32,64,96,128,255,0,0)[(i+p)%8]if p>=8 else 0
 disabled=(255 if p==15 else int((i+p)%3==0))if p>=12 else int(i==15)
 x,z=H(x),H(z)
 if context and c.mutation&1 and b==c.bank and i==0:x,z,w,d,flags,disabled=H(-x),H(-z),1,2,0,0
 return x,z,w,d,flags,disabled

def selected(c):
 if not c.before:return []
 lowx,highx,lowz,highz=map(S,(c.x-c.half,c.x+c.half,c.z-c.half,c.z+c.half));result=[]
 for i in range(max(0,c.after)):
  x,z,w,d,flags,disabled=record(c,c.bank,i,True);r=max(w,d)
  # Test both separating intervals, retaining retail's behavior even for
  # reversed query bounds (negative or wrapped half sizes).
  if not disabled and not flags&96 and x-r<=highx and lowx<=x+r and z-r<=highz and lowz<=z+r:result.append(i)
 return result

def expected(c):
 initial=[U(c.seed^(0x11000000+4*i))for i in range(4)];bounds=initial[:];context=U(0x13570000^c.seed);copied=U(0x24680000^c.seed);published=U(0x35790000^c.seed)
 count=c.before;bank=0;calls=0;chosen=selected(c);indices=[H(0x5500+i+c.seed)for i in range(32)];indices[:len(chosen)]=chosen
 if c.before:
  calls=1;count=c.after;bank=c.bank;bounds=list(map(U,(c.x-c.half,c.x+c.half,c.z-c.half,c.z+c.half)))
  if c.mutation&1:context=U(0xa1000000^c.seed)
  if chosen:
   calls=3
   if c.mutation&2:context=U(0xb2000000^c.seed);count=-7;indices[0]=H(indices[0]^0x4000)
   if c.mutation&4:bounds=[U(0x76543210+i)for i in range(4)];bank=1-c.bank
   copied=context;published=len(chosen)
   if c.mutation&4:context=U(0xc3000000^c.seed);published=0x51415141;indices[len(chosen)]=-12345
 return dict(selected=chosen,bounds=bounds,context=context,copied=copied,published=published,count=U(count),bank=bank,calls=calls,indices=indices,answer=U(c.out_count+(c.delta if chosen else 0)))

def corpus():
 rows=[];rng=random.Random(0x151873e4)
 for p in range(16):
  for before,after in[(0,16),(-1,16),(16,-1),(16,0),(1,1),(2,2),(8,8),(16,16)]:
   for mutation in range(8):rows.append(Case(x=0,z=0,half=(0,4,230,-1)[p%4],before=before,after=after,pattern=p,mutation=mutation,bank=mutation%2,out_count=(-4,0,1,7)[mutation%4],delta=(-3,-1,0,1,4,11)[(p+mutation)%6],matrix=(p+mutation)%2,limit=(80,96,112)[p%3],seed=len(rows)))
 for _ in range(1024):
  values=(0,1,-1,32767,-32768,0x7fffffff,-0x80000000)
  rows.append(Case(x=rng.choice(values),z=rng.choice(values),half=rng.choice((0,1,4,230,-1,32768,0x7fffffff,-0x80000000)),before=rng.choice((0,-1,1,2,8,16)),after=rng.choice((-1,0,1,2,8,16)),pattern=rng.randrange(16),mutation=rng.randrange(8),bank=rng.randrange(2),out_count=rng.choice((-4,0,1,7)),delta=rng.choice((-3,-1,0,1,4,11)),matrix=rng.randrange(2),limit=rng.choice((80,96,112)),seed=len(rows)))
 return rows
