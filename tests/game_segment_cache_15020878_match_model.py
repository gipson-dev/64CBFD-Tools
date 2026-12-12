"""Independent bitwise segment-cache reference with the real coordinate child."""
from tools.experiments.game_segment_cache_15020878_match import *
from dataclasses import dataclass
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x15020878;CHILD=0x1501FFE8
COUNTS=0x120000;RECORDS=0x122000;KEYS=0x128000;ITEMS=0x12C000;SAMPLES=0x12E000
REGIONS=((0x800C3500,0x600),(0x800969D0,0x30),(COUNTS,0x80),(RECORDS,0x1000),(KEYS,0x100),(ITEMS,0x100),(SAMPLES,0x200))
PALETTE=(-32768,-32767,-257,-1,0,1,257,32766,32767)
@dataclass(frozen=True)
class Case:
    seed:int=0
    count:int=2
    pattern:int=0
    flags:int=0
    group:int=0
    index:int=0
    phase:int=0
    frame:int=0
def fp(a,b,op):
    x,y=floating(a),floating(b)
    return bits(x+y if op=='+'else x-y if op=='-'else x*y if op=='*'else x/y)
add=lambda a,b:fp(a,b,'+')
sub=lambda a,b:fp(a,b,'-')
mul=lambda a,b:fp(a,b,'*')
div=lambda a,b:fp(a,b,'/')
F=lambda n:bits(float(n))
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-768,512)}
    for base,n in REGIONS:m.update({base+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for g in range(2):
        put(m,0x800C35C8+4*g,COUNTS+0x40*g);put(m,0x800C3A50+4*g,RECORDS+0x800*g)
    put(m,COUNTS+0x40*c.group+2*c.index,c.count,2)
    runtime=RECORDS+0x800*c.group+64*c.index;put(m,runtime+4,ITEMS);put(m,runtime+56,SAMPLES)
    put(m,0x800C3868+120*c.group+4*c.index,KEYS)
    for k in range(24):
        for axis in range(3):
            value=PALETTE[(k*3+axis+c.seed)%len(PALETTE)]if c.pattern==0 else 0 if c.pattern==1 else (k*17-axis*29-101)if c.pattern==2 else PALETTE[(k+axis*2+c.seed)%len(PALETTE)]
            put(m,KEYS+8*k+2*axis,value,2)
        put(m,KEYS+8*k+6,0 if c.flags==0 else 1 if c.flags==1 else (k+c.seed)&1,2)
    for k in range(64):put(m,ITEMS+4*k,F((k*k*23-700)*(1 if c.seed%2 else -1)))
    for p in(0x800969E0,0x800969E4,0x800969E8,0x800969EC):put(m,p,0x3C23D70A)
    return m
def public(m):return{p:v for p,v in m.items()if not STACK-768<=p<STACK+512}
def wire(m):return b''.join(bytes(m[p+i]for i in range(n))for p,n in REGIONS)
def point(m,k):return[F(float(((read(m,KEYS+8*k+2*a,2)^32768)-32768)))for a in range(3)]
def reference(initial,c):
    m=dict(initial);calls=[];count=read(m,COUNTS+0x40*c.group+2*c.index,2);frame=c.frame
    if frame>=count-1:return m,calls
    runtime=RECORDS+0x800*c.group+64*c.index;total=read(m,ITEMS+4*frame);flag=read(m,KEYS+8*frame+6,2)
    rows=[point(m,max(0,frame-1)),point(m,frame),point(m,frame+1),point(m,min(count-1,frame+2))]
    calls.append((CHILD,(STACK+c.phase-56,KEYS,frame,count)))
    if not flag:
        cubic=[];quad=[];tangent=[];base=[]
        for axis in range(3):
            p0,p1,p2,p3=[p[axis]for p in rows]
            cubic.append(add(mul(p3,F(.5)),add(add(mul(F(-.5),p0),mul(F(1.5),p1)),mul(F(-1.5),p2))))
            quad.append(add(mul(p3,F(-.5)),add(add(p0,mul(F(-2.5),p1)),add(p2,p2))))
            tangent.append(add(mul(p2,F(.5)),mul(F(-.5),p0)));base.append(p1)
            for row,value in enumerate((base[-1],tangent[-1],quad[-1],cubic[-1])):put(m,runtime+8+row*12+4*axis,value)
        put(m,SAMPLES,total);previous=base[:];parameter=0x3C23D70A;step=1
        while floating(parameter)<=1.0:
            current=[add(base[a],mul(add(mul(add(mul(cubic[a],parameter),quad[a]),parameter),tangent[a]),parameter))for a in range(3)]
            dx,dy,dz=[sub(current[a],previous[a])for a in range(3)]
            squared=add(mul(dx,dx),add(mul(dy,dy),mul(dz,dz)))
            if floating(squared)!=0:total=add(total,bits(math.sqrt(floating(squared))))
            put(m,SAMPLES+4*step,total);step+=1;parameter=add(parameter,0x3C23D70A);previous=current
        assert step==101
    else:
        length=sub(read(m,ITEMS+4*(frame+1)),total)
        for step in range(101):put(m,SAMPLES+4*step,div(mul(F(step),length),F(101)))
    m[runtime+60]=frame&255
    return m,calls
_CHILD_OBJECT=B/'conker/build/src/game/generated_49D30.c.o'
assert sha(_CHILD_OBJECT)==MANIFEST['frozen_inputs']['conker/build/src/game/generated_49D30.c.o']
_CHILD_WORDS=tuple(bound_blob(*payload(_CHILD_OBJECT,HELPER),SYMBOLS));assert len(_CHILD_WORDS)==232
class Oracle(FactoryOracle):
    def __init__(self,words,memory,c):
        helper=_CHILD_WORDS
        connected=dict(zip(range(CHILD,CHILD+4*len(helper),4),helper))
        super().__init__(words,memory,c,entry=ENTRY,s={},connected=connected,arguments=(c.index,c.frame,c.group))
        self.before=self.r[:];self.before_f=self.f[:]
    def execute(self,w):
        op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and rs==16 and fn in(3,4):
            a=floating(self.f[fs]);assert math.isfinite(a)
            self.f[fd]=div(self.f[fs],self.f[rt])if fn==3 else bits(math.sqrt(a));self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        assert t==CHILD,hex(t);args=tuple(self.arguments(4));self.calls.append((t,args));self.events.append(('CALL',t,args))
    def hook(self,t):raise AssertionError(('Unexpected disconnected call',hex(t)))
def roots(label='selected-full-v20-unrolled'):
    truth=struct.unpack('>403I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/(label+'-owner.o'),FN),dict(SYMBOLS,**{'.rodata':0x800969E0})));return truth,raw
def run(words,c):
    initial=fixture(c);expected,calls=reference(initial,c);m=Oracle(words,initial,c);m.run()
    a,b=public(m.memory),public(expected)
    assert a==b,(c,'public mismatch',[(hex(p),a.get(p),b.get(p))for p in set(a)|set(b)if a.get(p)!=b.get(p)][:20])
    assert m.calls==calls,(c,'calls',m.calls,calls)
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:],(c,'saved ABI')
    return m
def cases():
    for seed,(count,pattern,flags,group,index,phase,frame)in enumerate(itertools.product((0,1,2,3,5),range(4),range(3),range(2),(0,2,29),(0,8),(0,1,3,4))):
        yield Case(seed,count,pattern,flags,group,index,phase,frame)
def main():
    dest=O/'model-smoke-v22.json';assert not dest.exists();truth,raw=roots();visited=set();checked=0
    selected=[Case(0,0),Case(1,1),Case(2,2),Case(3,3,0,2,1,2,8,1),Case(4,5,1,0),Case(5,3,2,1),Case(6,5,3,0,1,2,8,3),Case(7,5,0,1,0,0,0,4)]
    for c in selected:
        a,b=run(truth,c),run(raw,c);assert wire(a.memory)==wire(b.memory);visited.update(a.visits);checked+=1
    row=dict(passed=True,cases=checked,runs=2*checked,connected_child_words=232,raw_words=len(raw),original_words=len(truth),frame=288,retail_words_visited=len([p for p in visited if ENTRY<=p<ENTRY+1612]),all_public_bytes_model_and_saved_ABI_equal=True,all_float_bits_compared_without_tolerance=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
