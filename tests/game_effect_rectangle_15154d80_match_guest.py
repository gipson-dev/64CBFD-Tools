"""Exercise both registered draw entries, the original visibility helpers and six RDP words."""
from tools.tests.game_effect_rectangle_15154d80_match_qualify import *
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
from itertools import product
from collections import Counter
ENTRY=0x15154D80;START=0x151677d8;END=0x15167800;LIVE=ENTRY+54*4
ACTIVE,TIME=0x15181cc8,0x1517ef00
NODE,OUT,SLOT=0x30000,0x60000,0x50000
ROM=(C/'conker.us.bin').read_bytes()
code=struct.unpack('>451I',(O/'original-target.bin').read_bytes())
window=struct.unpack_from('>10I',(O/'original-func_151674F8.bin').read_bytes(),START-0x151674f8)
def provider(va,n):
    p=va-0x15000000+0x2d4b0
    data=ROM[p:p+n]
    elf=(B/'conker/build/conker.us.elf').read_bytes()
    a=elf_slot_offset(elf,va,n);assert elf[a:a+n]==data
    return dict(zip(range(va,va+n,4),struct.unpack('>%dI'%(n//4),data)))
providers={**provider(ACTIVE,56),**provider(TIME,172)}

from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from dataclasses import dataclass,replace
U=lambda x:x&0xffffffff
S=lambda x:((x&65535)^32768)-32768
bits=lambda x:struct.unpack('>I',struct.pack('>f',x))[0]
F=lambda x:struct.unpack('>f',struct.pack('>f',x))[0]
assert code==struct.unpack_from('>451I',ROM,0x182230)
assert window==struct.unpack_from('>10I',ROM,START-0x15000000+0x2d4b0)
def streams():
    return code,tuple(bound_blob(*payload(RAW,FN),SYMBOLS)),tuple(bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS))
BIND,GEO,PRIM,ENV,SETENV,SETPRIM,MAT,MODE=0x15142e24,0x15142b7c,0x151441a4,0x151442fc,0x15142c10,0x15142cf0,0x1513f4e4,0x15142fbc
TEX,MODES,VP=0x80090b60,0x800a4ac8,0x81000000
SP=STACK-240
SYNC=SP+235
COUNTS={ENTRY:3,ACTIVE:1,TIME:1,BIND:11,GEO:3,PRIM:14,ENV:14,SETENV:6,SETPRIM:8,MAT:3,MODE:4}
COLORS={PRIM:(-13,123,256,32767),ENV:(-32768,-1,23,199)}
@dataclass(frozen=True)
class Case:
    kind:int=87
    view:int=2
    owner:int=2
    flags:int=0
    mode:int=0
    active:int=0
    progress:int=200
    tex:int=7
    mutate:int=0
    seed:int=1
    # x, y, half extents, viewport scales, center, scale multipliers, S/T offsets
    values:tuple=(-12.5,-7.25,3.125,8.75,1.25,0.75,-1.5,2.25,0.5,1.5,17.875,-4.75)
    dims:tuple=(31,19)
def cases():
    base=Case()
    for kind in (87,93):
        for v in range(4):
            for flags,owner,mode,active,progress in [(16,v^1,0,0,200),(80,v,1,0,200),(0x7800,v,0,0x3f800000,200),(0x7800,v,0,0,201),(0x7850,v,2,0x80000000,200),(1<<(11+(v^1)),v,1,0,201)]:
                yield Case(kind,v,owner,flags,mode,active,progress)
    # A clipped negative step whose fixed-point product truncates to zero.
    yield replace(base,flags=130,dims=(1,1),values=(-0.25,2,0,0,1,1,0,0,4096,1,0,0))
    shapes=[base.values,(32,27,6,5,1.5,2,75,43,0,-0.0,-3.5,3.5),
        (-2,11,4,1,1,1,1,2,-1.5,0.75,300.25,-87.25),
        (9,-23,1,4,0.5,1.25,30,15,0.625,-1.75,-7,4),
        (-8200,-8200,1,1,1,1,0,0,1,1,0,0),
        (8198,8198,1,1,1,1,0,0,1,1,0,0),
        (-0.25,-0.25,0,0,1,1,0,0,1,1,3.125,-7.75),
        (0,0,-0.125,-0.125,1,1,0,0,1,1,0,0)]
    for k,values in enumerate(shapes):
        for j in range(32):
            flags=(j&3)*2|((j>>2)&3)*128|((j+k)%4)*512
            yield replace(base,kind=(87,93)[j%2],view=(k+j)%4,flags=flags,tex=(0,7,254,255)[(k+j//2)%4],
                mutate=int(j%7==4),values=values,dims=((31,19),(64,128),(0,0),(65535,13),(7,9))[j%5],seed=3*k+j)
def rectangle(c):
    x,y,w,h,sx,sy,cx,cy,mx,my,os,ot=c.values
    if c.mutate:x=6.75
    x=F(cx+F(x*sx));y=F(cy+F(y*sy))
    def axis(center,radius,mult,n,off,flip,vertical):
        lo=F(4*F(center-radius));hi=F(4*F(center+radius))
        span=F(F(hi-lo)+1)
        if c.flags&128:span=F(span*mult)
        delta=int(F(4096*n/span)) if span else 0
        start=0
        if c.flags&flip:start=(n-1)*32;delta=(-delta)&65535
        if c.flags&256:start=int(F(start+off))
        if (int(lo) if vertical else S(int(lo)))<0:
            adjust=(S(int(lo))*S(delta))>>7
            start-=max(adjust,0) if S(delta)<0 else min(adjust,0)
        clamp=lambda a:max(S(int(a)),0)&4095
        return clamp(lo),clamp(hi),start&65535,delta&65535
    tw,th=(27,45) if c.mutate else c.dims
    xl,xh,s,ds=axis(x,F(w*sx),mx,tw,os,2,False)
    yl,yh,t,dt=axis(y,F(h*sy),my,th,ot,4,True)
    return [0xe4000000|(xh<<12)|yh,(xl<<12)|yl,0xe1000000,(s<<16)|t,0xf1000000,(ds<<16)|dt]

def fixture(c):
    desc=0x8008b4a8+c.kind*52;off=desc-0x80089320+0x22dde0
    addr=struct.unpack_from('>I',ROM,off+8)[0];assert addr==ENTRY and ROM[off+48]==1
    m={STACK+i:(i*17+c.seed+1)&255 for i in range(-640,512)}
    for base in (NODE,OUT):m.update({base+i:0xcd for i in range(-16,160)})
    v=c.view;idx=(v+1)%4;row=c.seed%8
    for p,x in [(desc+8,addr),(NODE+8,0x73456780),(SLOT,0),(0x80082fa4,idx),(0x800be628,VP),(0x800dddc8+v*4,c.active),
            (NODE+52,0x10000),(NODE+56,0x401),(NODE+60,0x402),(NODE+64,row),(NODE+72,0x80000),(NODE+76,0x80),
            (0x800d2c9c,0x400000),(MODES+8*row,0x1122),(MODES+8*row+4,0x80200004)]:put(m,p,x)
    for base,offs,values in [(NODE,[16,20,24,28,88,92,96,100],c.values[:4]+c.values[8:]),(VP+idx*384,[20,24,52,56],c.values[4:8])]:
        for a,n in zip(offs,values):put(m,base+a,bits(n))
    for i,n in enumerate(c.dims):put(m,TEX+c.tex*12+6+i*2,n,2)
    for i,n in enumerate((82,133,255,71,16,78,190,213,243)):m[NODE+43+i]=n
    for p,x in [(NODE+32,c.tex),(NODE+71,0xe5),(NODE+80,0x80),(NODE+81,0xff),(NODE+84,c.owner),(0x800c35ea,c.mode),(0x800dddc0+v,c.progress)]:m[p]=x
    put(m,NODE+36,c.flags,2)
    return desc,m
class Watch(WindowCode):
    def __getitem__(self,pc):
        if ENTRY<=pc<ENTRY+1804:self.owner.visited.add((pc-ENTRY)//4)
        return super().__getitem__(pc)
class Draw(FactoryOracle):
    def record_call(self,t):
        a=tuple(map(U,self.arguments(COUNTS[t])))
        self.calls.append((t,a))
        if t==ENTRY:assert read(self.memory,SLOT)==0x73456780
    def hook(self,t):
        a=self.calls[-1][1];c=self.cfg
        if t in COLORS:
            for p,n in zip(a,COLORS[t]):put(self.memory,p,U(n)&65535,2)
            value=0xfefefefe
        else:
            if t!=GEO:
                sync=a[9] if t==BIND else a[-1]
                assert sync==SYNC
                self.syncs.append(self.memory[sync])
                self.memory[sync]=0
            if t==MODE and c.mutate:
                put(self.memory,0x800be628,0x82000000)
                put(self.memory,NODE+16,bits(6.75));self.memory[NODE+32]=23
                put(self.memory,TEX+23*12+6,27,2);put(self.memory,TEX+23*12+8,45,2)
            value=a[0]+(8 if (c.seed+t//4)%3 else 0)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)]
        self.r[2]=value
def expect(c):
    events=[];out=OUT
    def call(t,*args):
        nonlocal out
        events.append((t,tuple(map(U,args))))
        if t not in COLORS and t not in (ACTIVE,TIME) and (c.seed+t//4)%3:out+=8
    if c.flags&16 and c.owner!=c.view:return events,out,'view'
    if c.flags&64 and c.mode==1:return events,out,'mode'
    if c.flags&(1<<(11+c.view)):
        call(ACTIVE,c.view)
        if c.active&0x7fffffff:return events,out,'active'
        call(TIME,c.view)
        if c.progress>200:return events,out,'time'
    if c.tex!=255:call(BIND,out,TEX+12*c.tex,0,0 if c.flags&512 else 2,0,0,c.tex,0,0,SYNC,62 if c.flags&1024 else 3)
    call(GEO,out,0x401,0x402)
    for t,base,mode in [(PRIM,166,-128),(ENV,158,-1)]:
        call(t,*[SP+base-2*i for i in range(4)],16,78,190,213,82,133,255,71,243,mode)
    call(SETENV,out,*COLORS[ENV],SYNC)
    call(SETPRIM,out,0,0,*COLORS[PRIM],SYNC)
    call(MAT,out,0xe5,SYNC)
    call(MODE,out,0x492c80,0x80201126,SYNC)
    return events,out,'draw'
def run(program,c,via=True,cut=None):
    desc,m=fixture(c)
    links=dict(providers)
    if via:
        links.update(dict(zip(range(ENTRY,ENTRY+1804,4),program)));links[END]=0
    a=Draw(window if via else program,m,entry=START if via else ENTRY,connected=links,arguments=(OUT,NODE,0xabcd0000|c.view))
    a.cfg=c;a.syncs=[];a.visited=set();a.cut=cut
    if via:a.r[16]=NODE;a.r[17]=SLOT;a.r[19]=OUT;a.r[20]=desc;a.r[22]=0x98760000|c.view
    a.code=Watch(a.code,a);a.code.ends=(END,)
    saved=a.r[16:24]
    if via:saved[2]=OUT
    try:a.run()
    except WindowBoundary:assert via
    except AccessBoundary:
        assert cut is not None
        return a
    else:assert not via
    assert cut is None
    events,out,why=expect(c)
    expected=([(ENTRY,(OUT,NODE,c.view))] if via else [])+events
    assert a.calls==expected,(a.calls,expected)
    assert a.r[16:24]==saved and a.r[29]==STACK,(a.r[16:24],saved,a.r[29],STACK)
    assert read(a.memory,SP+148)==VP+((c.view+1)%4)*384
    words=rectangle(c) if why=='draw' else []
    assert a.syncs==([1]+[0]*(3+(c.tex!=255)) if words else [])
    buf={p:0xcd for p in range(OUT-16,OUT+160)}
    for i,w in enumerate(words):put(buf,out+4*i,w)
    actual=[read(a.memory,out+i*4) for i in range(len(words))]
    assert actual==words,(c,actual,words)
    assert all(a.memory[p]==x for p,x in buf.items())
    assert a.r[2]==out+len(words)*4
    assert [(p,n,x)for rw,p,n,x in a.trace if rw=='W' and OUT-16<=p<OUT+160]==[(out+4*i,4,w)for i,w in enumerate(words)]
    return a


def main():
    dest=O/'guest-v34.json';assert not dest.exists()
    programs=streams();assert programs[0]==programs[1]==programs[2]
    seen=set();counts=Counter();cuts=0;profiles=list(cases())
    for c in profiles:
        for via in (True,False):
            for p in programs:
                a=run(p,c,via)
                seen.update(a.visited);counts[expect(c)[2]]+=1
    for c in (Case(),Case(kind=93,flags=0x7f86,mutate=1),Case(kind=93,tex=255,flags=0x7800,progress=201)):
        ref=run(code,c)
        for i in range(ref.all_accesses):
            rows=[run(p,c,True,i) for p in programs]
            snap=lambda r:(r.trace,r.memory,r.r,r.f,r.calls,r.current_pc,r.delay_of)
            assert all(snap(r)==snap(rows[0]) for r in rows)
            assert rows[0].trace==ref.trace[:i] and len(rows[0].trace)==i
            cuts+=len(rows)
    controls=[]
    for name,index,mask in [('view',20,16),('progress',48,1),('bind',54,1),('geometry',87,4),('opacity',111,1),
            ('mode',138,1),('sync',143,4),('table',183,4),('scale',256,4),('flip',263,4),('offset',308,4),
            ('clip',340,1),('st',433,1),('gradient',441,1),('cursor',444,8)]:
        changed=list(code);changed[index]^=mask
        for c in profiles:
            try:run(changed,c)
            except (KeyError,AssertionError):controls.append(name);break
        else:raise AssertionError(name)
    result=dict(passed=True,executions=sum(counts.values()),caller_cases=len(profiles),registry_columns=[87,93],streams=len(programs),
        outcomes=dict(counts),real_visibility_helpers=True,modeled_graphics_calls=8,cut_executions=cuts,mutations=controls,
        visited=len(seen),miss=sorted(set(range(451))-seen),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':main()
