from tools.experiments import game_record_actor_spawn_150130b4_packet as target_packet
"""Private independent callback contracts; no matching credit or installation."""
from pathlib import Path
from dataclasses import dataclass
from functools import cache
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_record_column_effect_15013778_reference import FactoryOracle,STACK,put,get,store,data,public,bits,floating,rounded,short,u32,payload,bound_blob
ENTRY=0x150130b4;ROTATE=0x150a8050;TRANSFORM=0x150a7960;SET=0x1510f800;QUERY=0x1510fd20;FIND=0x151149ac;FACTORY=0x151407d0;COPY=0x10022ec0
RECORD=0x30000;OUTPUT=0x50000;FOLLOW=0x60000;TABLE=0x80096580;IDS=0x80082e98;COUNT=0x800dc9f0
@cache
def bindings():return json.loads((O/'caller-audit.json').read_bytes())['bindings']
@cache
def rom_bytes():return(R/'conker/conker.us.bin').read_bytes()
@dataclass(frozen=True)
class Case:
 kind:int=1;spatial:int=1;option:int=1;selector:int=0;outcome:int=1;found:int=1;mutation:int=0;phase:int=0;seed:int=0
 dims:tuple=(23,-17,31,-32768,32767);flag:int=0xa5;alias:int=0
 @property
 def record(self):return RECORD
 @property
 def output(self):return RECORD-0x110 if self.alias==1 else TABLE-0x110 if self.alias==2 else FOLLOW-0x110 if self.alias==3 else OUTPUT
def fixture(c):
 m={STACK+c.phase+i:(i*17+165+c.seed*29)&255 for i in range(-2048,2048)}
 for p,n in((TABLE-32,1400),(IDS-16,48),(RECORD-64,320),(OUTPUT-32,640),(FOLLOW-32,256),(COUNT-16,48)):m.update({p+i:(i*29+90)&255 for i in range(n)})
 rom=rom_bytes()
 for address,off,size in((TABLE,0x23b040,1280),(IDS,0x227958,8)):
  for i,v in enumerate(rom[off:off+size]):m[address+i]=v
 for i,v in enumerate(c.dims):put(m,RECORD+2*i,v,2)
 for i,v in enumerate((11,-22,33)):put(m,FOLLOW+16+2*i,v,2)
 put(m,RECORD+12,bits(1.25));put(m,RECORD+16,bits(-0.75));put(m,RECORD+24,(c.selector<<24)|0xabcdef);put(m,RECORD+28,c.kind);put(m,RECORD+32,(c.spatial<<24)|(c.option<<16)|0x8040)
 m[RECORD+21]=17<<2;m[RECORD+22]=c.flag;put(m,COUNT,0x12345678)
 return m
def mutate(m,c,stage):
 if c.mutation&stage:
  for i,v in enumerate((-32768,32767,-1,123,-234)):store(m,RECORD+2*i,v,2)
  store(m,RECORD+24,0x01fedcba);store(m,RECORD+28,19);store(m,RECORD+32,0xff001020)
def matrix_values():return[bits(float(i+1))for i in range(16)]
def endpoint_values():return(bits(100.0),bits(-50.0),bits(25.0))
def factory(m,c,p,n,d):
 store(m,d+1,3,1);store(m,d+64,get(m,d+64)|0x40400000)
 if not c.outcome:return 0
 result=c.output;copied=data(m,p,n)
 for i,v in enumerate(copied):store(m,result+0x110+i,v,1)
 store(m,result+0x154,0);store(m,result+0x169,255,1);store(m,COUNT,get(m,COUNT)+1)
 return result
class Contract:
 def __init__(self,c):self.c=c;self.m=fixture(c);self.calls=[];self.observed=[]
 def run(self):
  c=self.c;m=self.m;r=RECORD;f=STACK+c.phase-400;d=f+0xdc;p=f+0x134
  flag=get(m,r+22,1);options=get(m,r+32);store(m,r+22,flag|4,1);spatial=options>>24;kind=get(m,r+28)
  for i in range(3):store(m,d+28+4*i,bits(float(short(get(m,r+2*i,2)))))
  self.calls.append((ROTATE,('matrix',get(m,r+12),get(m,r+16),0)));mutate(m,c,1)
  self.calls.append((TRANSFORM,('matrix',0,0,bits(-500.0),'end0','end1','end2')));mutate(m,c,2)
  for i,v in enumerate(endpoint_values()):store(m,d+40+4*i,bits(floating(v)+floating(get(m,d+28+4*i))))
  for off,src in((0,6),(4,6),(8,8),(12,8)):store(m,p+off,bits(float(short(get(m,r+src,2)))))
  for off,shift in((24,8),(28,0)):store(m,p+off,bits(float((get(m,r+32)>>shift)&255)*floating(get(m,0x800965d4))))
  selector=(get(m,r+24)>>24)&255
  store(m,d+2,get(m,0x800965a0+selector*4)+3,2);store(m,d+4,300,2);store(m,d+8,0);store(m,d+12,0);store(m,d,get(m,0x8009658c+selector*4),1)
  for i,shift in enumerate((0,8,16)):store(m,d+16+i,get(m,r+24)>>shift,1)
  store(m,d+19,255,1)
  for off in(20,24):store(m,d+off,0)
  for off in(52,56,60):store(m,d+off,bits(1.0))
  for off,v in((68,255),(69,255),(70,0),(71,6),(1,3)):store(m,d+off,v,1)
  for off in range(84,88):store(m,p+off,0,1)
  store(m,p+72,bits(1.0))
  for off,a in((16,0x800965d8),(20,0x800965dc),(32,0x800965e0)):store(m,p+off,get(m,a))
  if spatial:
   self.calls.append((SET,(0,)));mutate(m,c,4);self.calls.append((QUERY,(u32(int(floating(get(m,d+28)))),u32(int(floating(get(m,d+36)))))));mutate(m,c,8);store(m,d+72,FOLLOW)
  else:store(m,d+72,0)
  store(m,p+88,0,1);flags=0x4d2006|(0x10 if(get(m,r+32)>>16)&255 else 0)|(0x1000000 if spatial else 0);store(m,d+64,flags)
  n=96;kindarg=0;mode=0;extra=None
  if kind==8:
   n=112;mode=41;extra=b''.join(struct.pack('>I',v)for v in(get(m,0x80096630),get(m,0x80096634),0,get(m,0x80096638)))
  elif 1<=kind<=4:store(m,p+88,get(m,0x800965b0+kind*4),1)
  elif 9<=kind<=12:store(m,p+88,get(m,0x800965a0+kind*4),1)
  elif 5<=kind<=7:store(m,p+88,get(m,TABLE+(kind-5)*4),1)
  elif 13<=kind<=18:
   key=get(m,IDS+kind-13,1);self.calls.append((FIND,(key,)));mutate(m,c,16)
   if not c.found:return
   n=120;kindarg=37;extra=b''.join(struct.pack('>I',v)for v in(bits(-80.0),get(m,0x8009663c)&0x7fffffff,FOLLOW,*[bits(float(short(get(m,FOLLOW+16+i*2,2))))for i in range(3)]))
  elif kind==19:store(m,p+88,17,1);store(m,d+64,get(m,d+64)&~2)
  self.calls.append((FACTORY,('source',n,'descriptor',kindarg,mode,0,0,0xffffffff,255,1)))
  self.observed.append(('descriptor',data(m,d,76)));self.observed.append(('source',data(m,p,n)));mutate(m,c,32);out=factory(m,c,p,n,d)
  if extra is not None and out:
   self.calls.append((COPY,(out+0x170,'extra',len(extra))));self.observed.append(('extra',extra))
   for i,v in enumerate(extra):store(m,out+0x170+i,v,1)
class Oracle(FactoryOracle):
 def __init__(self,w,c):
  self.c=c;self.observed=[];super().__init__(w,fixture(c),c,entry=ENTRY,arguments=(RECORD,));self.visited=set()
 def get(self,p,n):get(self.memory,p,n);return super().get(p,n)
 def put(self,p,v,n):
  if self.recording and(p%n or any(u32(p+i)not in self.memory for i in range(n))):raise ValueError(('write boundary',hex(p),n))
  super().put(p,v,n)
 def execute(self,w):
  self.visited.add(self.current_pc)
  if w>>26==17 and w>>21&31==16 and w&63==5:self.f[w>>6&31]=self.f[w>>11&31]&0x7fffffff
  else:super().execute(w)
 def record_call(self,t):
  a=tuple(map(u32,self.arguments({ROTATE:4,TRANSFORM:7,SET:1,QUERY:2,FIND:1,FACTORY:10,COPY:3}[t])));self.actual=(t,a)
  if t==ROTATE:a=('matrix',*a[1:])
  elif t==TRANSFORM:a=('matrix',*a[1:4],'end0','end1','end2')
  elif t==FACTORY:
   self.observed.append(('descriptor',data(self.memory,a[2],76)));self.observed.append(('source',data(self.memory,a[0],a[1])));a=('source',a[1],'descriptor',*a[3:])
  elif t==COPY:self.observed.append(('extra',data(self.memory,a[1],a[2])));a=(a[0],'extra',a[2])
  self.calls.append((t,a))
 def hook(self,t):
  c=self.c;m=self.memory;a=self.actual[1];result=0xa5000002
  if t==ROTATE:
   for i,v in enumerate(matrix_values()):store(m,a[0]+4*i,v)
   mutate(m,c,1)
  elif t==TRANSFORM:
   for p,v in zip(a[4:],endpoint_values()):store(m,p,v)
   mutate(m,c,2)
  elif t in(SET,QUERY,FIND):
   mutate(m,c,{SET:4,QUERY:8,FIND:16}[t]);result=FOLLOW if t!=FIND or c.found else 0
  elif t==FACTORY:mutate(m,c,32);result=factory(m,c,a[0],a[1],a[2])
  else:
   copied=data(m,a[1],a[2])
   for i,v in enumerate(copied):store(m,a[0]+i,v,1)
   result=a[0]
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=u32(result)
def stream(label):
 if label=='original':return list(struct.unpack('>406I',(O/'original-function.bin').read_bytes()))
 d,refs=payload(O/(label+'-owner.o'),'func_150130B4');special={'memcpy':COPY,'.rodata':0x800965e4};syms={n:special[n]if n in special else int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};return bound_blob(d,refs,syms)
def cases():
 corpus=[Case(kind=k,spatial=s,outcome=o,found=f,selector=(k%5))for k,s,o,f in itertools.product((0,*range(1,20),20,0xffffffff),(0,255),(0,1),(0,1))]
 corpus +=[Case(kind=k,mutation=mut,phase=phase,seed=mut,selector=2)for k,mut,phase in itertools.product((1,5,8,9,13,18,19,20),(1,2,4,8,16,32,63),(0,8))]
 for field in('flag','option','spatial','selector'):
  corpus +=[Case(kind=8 if v%3==0 else 13 if v%3==1 else 19,seed=v,**{field:v})for v in range(256)]
 corpus +=[Case(kind=k,alias=alias,mutation=mut,outcome=o,selector=4)for k,alias,mut,o in itertools.product((1,5,8,9,13,18,19,20),(1,2,3),(0,63),(0,1))]
 for i,value in itertools.product(range(5),(-32768,-1,0,1,32767)):
  dims=list(Case().dims);dims[i]=value;corpus.append(Case(kind=8,dims=tuple(dims)))
 return corpus
def differences(w,c):
 ref=Contract(c);ref.run();m=Oracle(w,c);m.run()
 return m,ref,dict(result=m.r[2]!=1,calls=m.calls!=ref.calls,observed=m.observed!=ref.observed,public=public(m.memory)!=public(ref.m),stack=m.r[29]!=STACK+c.phase)
def controls():
 w=stream('original');rows=[]
 substitutions=[('mark',0x35cf0004,0x35cf0000),('factory-size',0x24050060,0x2405005c),('follow-index',0x9184fff3,0x9184fff4),('return',0x24020001,0x24020000),('case19-mask',0x2401fffd,0x2401ffff),('color-order',0x00185202,0x00185402),('default-behavior',0xa3a0018c,0x240c0001)]
 for name,old,new in substitutions:
  indexes=[i for i,v in enumerate(w)if v==old];assert indexes,(name,hex(old));candidate=w[:];candidate[indexes[0]]=new;rejected=None
  for c in [Case(kind=k,flag=0)for k in(0,1,8,13,19)]+cases()[:288]:
   try:
    m,ref,bad=differences(candidate,c)
    if any(bad.values()):rejected=dict(kind=c.kind,spatial=c.spatial,failed=[k for k,v in bad.items()if v]);break
   except(Exception)as error:rejected=dict(kind=c.kind,error=repr(error));break
  assert rejected,name;rows.append(dict(name=name,index=indexes[0],rejected=rejected))
 return rows
