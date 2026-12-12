"""Independent binary32 path-length reference and real connected key helper.

This first suite covers ordinary disjoint arrays and finite signed-key data.
It does not qualify a normalization, private aliases, all faults or adoption.
"""
from tools.experiments.game_path_lengths_15020388_match import *
from dataclasses import dataclass
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x15020388;CHILD=0x1501FFE8
COUNTS=0x120000;RECORDS=0x122000;KEYS=0x128000;ITEMS=0x12C000
REGIONS=((0x800C3500,0x600),(0x800969D0,0x30),(COUNTS,0x80),(RECORDS,0x400),(KEYS,0x100),(ITEMS,0x100))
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
def fp(a,b,op):
    x,y=floating(a),floating(b)
    return bits(x+y if op=='+'else x-y if op=='-'else x*y)
add=lambda a,b:fp(a,b,'+')
sub=lambda a,b:fp(a,b,'-')
mul=lambda a,b:fp(a,b,'*')
F=lambda n:bits(float(n))
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-768,512)}
    for base,n in REGIONS:m.update({base+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for g in range(2):
        put(m,0x800C35C8+4*g,COUNTS+0x40*g);put(m,0x800C3A50+4*g,RECORDS+0x200*g)
    put(m,COUNTS+0x40*c.group+2*c.index,c.count,2)
    runtime=RECORDS+0x200*c.group+64*c.index;put(m,runtime+4,ITEMS)
    put(m,0x800C3868+120*c.group+4*c.index,KEYS)
    for k in range(24):
        for axis in range(3):
            value=PALETTE[(k*3+axis+c.seed)%len(PALETTE)]if c.pattern==0 else 0 if c.pattern==1 else (k*17-axis*29-101)if c.pattern==2 else PALETTE[(k+axis*2+c.seed)%len(PALETTE)]
            put(m,KEYS+8*k+2*axis,value,2)
        put(m,KEYS+8*k+6,0 if c.flags==0 else 1 if c.flags==1 else (k+c.seed)&1,2)
    for p in(0x800969E0,0x800969E4,0x800969E8):put(m,p,0x3C23D70A)
    return m
def public(m):return{p:v for p,v in m.items()if not STACK-768<=p<STACK+512}
def wire(m):return b''.join(bytes(m[p+i]for i in range(n))for p,n in REGIONS)
def point(m,k):return[F(float(((read(m,KEYS+8*k+2*a,2)^32768)-32768)))for a in range(3)]
def reference(initial,c):
    m=dict(initial);calls=[];count=read(m,COUNTS+0x40*c.group+2*c.index,2)
    if count<2:return m,calls
    runtime=RECORDS+0x200*c.group+64*c.index;m[runtime+60]=255;total=0;sample=0;frame=0;count=read(m,COUNTS+0x40*c.group+2*c.index,2)
    while frame<count-1:
        flag=read(m,KEYS+8*frame+6,2)
        rows=[point(m,max(0,frame-1)),point(m,frame),point(m,frame+1),point(m,min(count-1,frame+2))]
        calls.append((CHILD,(STACK+c.phase-352+0x128,KEYS,frame,count)))
        put(m,read(m,runtime+4)+4*frame,total)
        if not flag:
            cubic=[];quad=[];tangent=[];base=[]
            for axis in range(3):
                p0,p1,p2,p3=[p[axis]for p in rows]
                cubic.append(add(mul(p3,F(.5)),add(add(mul(F(-.5),p0),mul(F(1.5),p1)),mul(F(-1.5),p2))))
                quad.append(add(mul(p3,F(-.5)),add(add(p0,mul(F(-2.5),p1)),add(p2,p2))))
                tangent.append(add(mul(p2,F(.5)),mul(F(-.5),p0)));base.append(p1)
            previous=base[:];parameter=0x3C23D70A
            while floating(parameter)<=1.0:
                current=[add(base[a],mul(add(mul(add(mul(cubic[a],parameter),quad[a]),parameter),tangent[a]),parameter))for a in range(3)]
                dx,dy,dz=[sub(current[a],previous[a])for a in range(3)]
                squared=add(mul(dx,dx),add(mul(dy,dy),mul(dz,dz)))
                if floating(squared)!=0:total=add(total,bits(math.sqrt(floating(squared))))
                parameter=add(parameter,0x3C23D70A);sample^=1;previous=current
        else:
            dz=sub(rows[2][2],rows[1][2]);dx=sub(rows[2][0],rows[1][0]);dy=sub(rows[2][1],rows[1][1])
            squared=add(mul(dz,dz),add(mul(dx,dx),mul(dy,dy)));total=add(total,bits(math.sqrt(floating(squared))))
        frame+=1;count=read(m,COUNTS+0x40*c.group+2*c.index,2)
    put(m,read(m,runtime+4)+4*frame,total);put(m,runtime,total);m[runtime+60]=255
    return m,calls
class Oracle(FactoryOracle):
    def __init__(self,words,memory,c):
        helper=tuple(bound_blob(*payload(B/'conker/build/src/game/generated_49D30.c.o',HELPER),SYMBOLS))
        connected=dict(zip(range(CHILD,CHILD+4*len(helper),4),helper))
        super().__init__(words,memory,c,entry=ENTRY,s={},connected=connected,arguments=(c.index,c.group))
        self.before=self.r[:];self.before_f=self.f[:]
    def execute(self,w):
        if w>>26==17 and(w>>21&31)==16 and(w&63)==4:
            x=floating(self.f[w>>11&31]);assert x>=0 and math.isfinite(x)
            self.f[w>>6&31]=bits(math.sqrt(x));self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        assert t==CHILD,hex(t);args=tuple(self.arguments(4));self.calls.append((t,args));self.events.append(('CALL',t,args))
    def hook(self,t):raise AssertionError(('Unexpected disconnected call',hex(t)))
def roots(label='candidate-v29'):
    truth=struct.unpack('>316I',(O/'original-target.bin').read_bytes());syms=dict(SYMBOLS,**{'.rodata':0x800969E0});raw=tuple(bound_blob(*payload(O/(label+'-owner.o'),FN),syms));return truth,raw
def run(words,c):
    initial=fixture(c);expected,calls=reference(initial,c);m=Oracle(words,initial,c);m.run()
    a,b=public(m.memory),public(expected)
    assert a==b,(c,'public mismatch',[(hex(p),a.get(p),b.get(p))for p in set(a)|set(b)if a.get(p)!=b.get(p)][:20])
    assert m.calls==calls,(c,'calls',m.calls,calls)
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:],(c,'saved ABI')
    return m
def cases():
    for seed,(count,pattern,flags,group,index,phase)in enumerate(itertools.product((0,1,2,3,5),range(4),range(3),range(2),(0,2),(0,8))):
        yield Case(seed,count,pattern,flags,group,index,phase)
def main():
    dest=O/'model-smoke-v24.json';assert not dest.exists();truth,raw=roots();checked=0
    selected=[Case(0,0),Case(1,1),Case(2,2),Case(3,3,0,2,1,2,8),Case(4,5,1,0),Case(5,3,2,1),Case(6,3,3,0)]
    for c in selected:
        a,b=run(truth,c),run(raw,c);assert wire(a.memory)==wire(b.memory);checked+=1
    row=dict(passed=True,cases=checked,runs=2*checked,connected_child_words=232,raw_words=len(raw),original_words=len(truth),frame=352,all_public_bytes_model_and_saved_ABI_equal=True,all_float_bits_compared_without_tolerance=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
