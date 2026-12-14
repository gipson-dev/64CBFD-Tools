"""Run the retail wrapper, material updater, index helper, loader and queue together."""
"""Measure the saved-local store's literal JAL-delay exception boundary."""
from tools.tests.game_material_animation_1511a494_match_qualify import *
from dataclasses import dataclass
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read

ENTRY=0x1511A494;ACTOR=0x30000;COMMANDS=0x50000;TABLE=0x80089324;CATEGORY=0x800BE9F0

from functools import lru_cache
@dataclass(frozen=True)
class Case:
    phase:int=0

TABLE_BYTES=(O/'original-animation-table-v13.bin').read_bytes()
FRAME_BYTES=(O/'original-frame-list-00-v13.bin').read_bytes()
def fixture(c):
    m={STACK+c.phase+i:(i*17+165)&255 for i in range(-512,256)}
    m.update({ACTOR+i:(i*19+90)&255 for i in range(256)})
    m.update({COMMANDS+i:0 for i in range(64)})
    raw=TABLE_BYTES;m.update({TABLE+i:b for i,b in enumerate(raw)})
    put(m,CATEGORY,41);put(m,ACTOR+0x54,0x800B,2);put(m,ACTOR+0x1C,COMMANDS);put(m,ACTOR+0x80,0);put(m,ACTOR+0x84,0)
    m[COMMANDS]=253;m[COMMANDS+8]=253;m[COMMANDS+16]=223
    return m


from tools.check_game_data_layout import load_section
from tools.patch_generated_slice_ld import load_game_data_layout
import itertools
WRAPPER=0x1511A6FC;INDEX=0x1511A410;LOADER=0x1510D0EC;QUEUE=0x1510D874
OFFSET=0x1510D374;ALLOC=0x10003C6C;DMA=0x10004514;FREE=0x10004074
COUNT=0x800D9ED0;SLOTS=0x800D9ED8;FRAMES=0x8009177C;ID=7195;U=lambda x:x&0xffffffff
LENGTH=0x80091D20+2*ID;CACHE=0x800B0E58+4*ID;EXPANDED=0x800B87A0+2*ID;PRIORITY=0x800BC448+ID
@lru_cache(None)
def load(address):
    raw=(O/('original-func_%08X.bin'%address)).read_bytes()
    return struct.unpack('>%dI'%(len(raw)//4),raw)
def connected(w):
    result={}
    for pc,words in [(ENTRY,w),(INDEX,load(INDEX)),(LOADER,load(LOADER)),(QUEUE,load(QUEUE))]:
        result.update({pc+4*i:v for i,v in enumerate(words)})
    return result
def actual():
    va,data=load_section(B/'conker/build/conker.us.elf','.game_data')
    start,base,end,owners=load_game_data_layout(B/'conker')
    assert va==base
    rom=(C/'conker.us.bin').read_bytes()
    assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    for p in [ENTRY,WRAPPER,INDEX,LOADER,QUEUE]:
        raw=(O/('original-target.bin'if p==ENTRY else 'original-func_%08X.bin'%p)).read_bytes()
        off=p-0x15000000+0x2d4b0
        assert raw==rom[off:off+len(raw)]
    for a,b in [(TABLE,(O/'original-animation-table-v13.bin').read_bytes()),(FRAMES,(O/'original-frame-list-00-v13.bin').read_bytes()),(LENGTH,b'\x07\x15')]:
        assert b==data[a-va:a-va+len(b)]==rom[start+a-va:start+a-va+len(b)]
def build(c,seed,mode,material,count):
    m=fixture(c);put(m,ACTOR+0x3c,0);put(m,ACTOR+0x80,material);put(m,STACK+c.phase-32,seed)
    m.update({FRAMES+i:b for i,b in enumerate(FRAME_BYTES)})
    put(m,0x800d9f58,0x7fffffff);put(m,0x800d9f5c,0);put(m,LENGTH,0 if mode=='size_zero_control'else 0x715,2)
    put(m,CACHE,0x80012340 if mode=='cached' else 0xffffffff)
    put(m,EXPANDED,0x340,2);m[PRIORITY]=0;m[0x800dbdba]=0;m[COUNT]=count
    for i in range(128):m[SLOTS+i]=0x55
    return m
class Chain(Instructions):
    def __init__(self,w,c,seed,mode,material,count):
        self.allocator_scenario=mode;self.allocs=0;self.h=STACK+c.phase;self.extent=self.h-32
        super().__init__(load(WRAPPER),build(c,seed,mode,material,count),c,entry=WRAPPER,arguments=(ACTOR,),connected=connected(w))
        self.initial=dict(self.memory)
    def record_call(self,t):
        counts={ENTRY:3,INDEX:2,LOADER:4,QUEUE:5,OFFSET:1,ALLOC:5,DMA:4,FREE:1}
        assert t in counts,hex(t)
        a=tuple(map(U,self.arguments(counts[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        args=self.calls[-1][1]
        assert t in(OFFSET,ALLOC,DMA,FREE),hex(t)
        if t==OFFSET:assert args==(ID,);v=0x102000
        elif t==ALLOC:
            self.allocs+=1
            if self.allocs==1:
                assert args==(0x720,1,2,1,2),args;v=0 if self.allocator_scenario=='fail1' else 0x65000
            else:assert self.allocator_scenario=='fail2' and args==(0x340,1,1,0,2),(self.allocator_scenario,args);v=0
        elif t==DMA:assert args==(0x102000,0x65000,0x720,1);v=0
        else:assert args==(0x65000,);v=0
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
        self.r[2]=v;self.hi,self.lo=0xdead1010,0xdead1011
def check(w,c,seed,mode,material,count):
    m=Chain(w,c,seed,mode,material,count);m.run()
    fail=mode in ('fail1','fail2')
    extent=seed if fail else 0x340
    hasSecond=material==0 or (material>>16)!=0
    address=0x80012340 if mode=='cached' else 0x80000000
    palette=U(address+extent-32) if hasSecond else 0
    order=[ENTRY]+([INDEX]if material==0 else[])+[LOADER]+([OFFSET,ALLOC]if fail else[])+([DMA,ALLOC,FREE]if mode=='fail2'else[])+[QUEUE]
    assert [t for t,a in m.calls]==order,m.calls
    assert m.calls[0]==(ENTRY,(ACTOR,ACTOR+128,ACTOR+132))
    assert (LOADER,(ID,m.extent,62,0))in m.calls,m.calls
    assert m.calls[-1]==(QUEUE,(ACTOR,address,palette,4,5)),(m.calls,palette)
    accesses=[e for e in m.trace if e[1]==m.extent]
    assert accesses==([]if fail else[('W',m.extent,4,extent)])+([('R',m.extent,4,extent)]if hasSecond else[]),accesses
    assert read(m.memory,m.extent)==extent and m.r[29]==m.h
    assert read(m.memory,ACTOR+128)==(material or 0x10000) and read(m.memory,ACTOR+132)==0x10001
    expected=bytearray(b'\x55'*128)
    if count<8:struct.pack_into('>IIIBB',expected,count*16,ACTOR,address,palette,4,5)
    assert bytes(m.memory[SLOTS+i]for i in range(128))==expected and m.memory[COUNT]==min(count+1,8)
    return m,dict(phase=c.phase,mode=mode,material=hex(material),count=count,seed=hex(seed),extent=hex(extent),address=hex(address),palette=hex(palette),queued=count<8,home_access=''.join(e[0]for e in accesses),indeterminate_native_read=bool(fail and hasSecond))
def main():
    actual();dest=O/'witness-v46.json';assert not dest.exists()
    orig=struct.unpack('>154I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS))
    assert [i for i in range(154)if orig[i]!=raw[i]]==[10,12]
    padded=tuple(bound_blob(*payload(O/"selected-v40-generated.o",FN),SYMBOLS))
    assert padded==orig
    rows=[]
    for phase,seed,mode,material,count in itertools.product((0,8),(0,0x1234,0xffffffe0),('fail1','fail2','cached','size_zero_control'),(0x10001,1,0),(0,7,8)):
        a,item=check(orig,Case(phase),seed,mode,material,count);b,other=check(raw,Case(phase),seed,mode,material,count)
        assert item==other and a.memory==b.memory and a.trace==b.trace and a.calls==b.calls and a.r==b.r and (a.hi,a.lo)==(b.hi,b.lo)
        d,third=check(padded,Case(phase),seed,mode,material,count)
        assert item==third and a.memory==d.memory and a.trace==d.trace and a.calls==d.calls and a.r==d.r and (a.hi,a.lo)==(d.hi,d.lo)
        rows.append(item)
    result=dict(passed=True,cases=len(rows),runs=3*len(rows),original_raw_padded=LABEL,original_bodies=['wrapper','index','loader','queue'],bounded=['offset','alloc','DMA','free'],actual_game_data='row 0; resource 7195; compressed size 0x715 except synthetic size zero control',synthetic_BSS_extent=0x340,untouched_and_read=sum(r['indeterminate_native_read']for r in rows),untouched_read_and_queued=sum(r['indeterminate_native_read'] and r['queued']for r in rows),source_installed=False,new_matching_credit=0,rows=rows)
    dest.write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k!='rows'})
if __name__=='__main__':main()
