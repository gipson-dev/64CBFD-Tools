"""Independent fixed-point resampling reference and the complete retail route."""
from tools.experiments.game_framebuffer_resampler_150ce450_match import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
assert sha(R/'conker/conker.us.bin')==json.loads((B/'fingerprints.json').read_text())['inputs']['conker/conker.us.bin']
ROM=(R/'conker/conker.us.bin').read_bytes()
ENTRY=0x150ce450;COPY=0x10022ec0;CALLER=0x1515fda0
RECORD=0x30000;DATA=RECORD+24;PIXELS=0x50000;STRIDE=0x800be620
HEAD=0x800dcf20;DEPTH=0x800dd190;CURSORS=0x800dd198;PAUSE=0x800c35ea;TABLE=0x8008b0d8
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
H=lambda v:((v&65535)^32768)-32768
@dataclass(frozen=True)
class Case:
    x0:int=1;x1:int=4;y0:int=1;y1:int=3;step:int=0x8000;enabled:int=1
    stride:int=16;alias:int=0;caller:int=0;flags:int=0;mutation:int=0;phase:int=0;seed:int=1
def framebuffer(c):return DATA+0x30 if c.alias else PIXELS
def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-512,256)}
    for at,n in((RECORD,24+0x8f0),(PIXELS,1024),(STRIDE,4),(HEAD,832),(DEPTH-8,48),(CURSORS,64),(PAUSE,1),(TABLE,12)):
        m.update({at+i:(i*29+c.seed*7+90)&255 for i in range(n)})
    put(m,RECORD+8,0);m[RECORD+14]=c.flags;m[RECORD+16]=0
    for at,value in((DATA+0x10,c.step),(DATA+0x18,c.x0),(DATA+0x1c,c.y0),(DATA+0x20,c.x1),(DATA+0x24,c.y1),(STRIDE,c.stride),(HEAD,RECORD),(HEAD+416,0)):
        put(m,at,U(value))
    m[DATA+0x14]=c.enabled;m[DEPTH]=0;m[PAUSE]=0
    for i in range(16):put(m,CURSORS+i*4,0)
    for i,t in enumerate((ENTRY,0x151cb110,0x150af790)):put(m,TABLE+i*4,t)
    for i in range(1120):put(m,DATA+0x30+i*2,(c.seed*31+i*7)&65535,2)
    for i in range(512):put(m,PIXELS+i*2,(c.seed*4099+i*113)&65535,2)
    return m
def copied(m,c,a,count):
    dst,src,n=a;assert 0<=n<=16 and dst+n<=src,('Row-copy range',c,a)
    values=bytes(m[src+i]for i in range(n))
    for i,v in enumerate(values):m[dst+i]=v
    if count==1 and c.mutation==1:
        row=(dst-framebuffer(c))//(2*read(m,STRIDE));put(m,DATA+0x1c,row)
    if count==1 and c.mutation==2:put(m,STRIDE,8 if c.stride==16 else 16)
def reference(initial,c):
    m=dict(initial);calls=[]
    if c.caller and c.flags&4:m[RECORD+14]^=4;return m,calls
    if c.caller:calls.append((ENTRY,(RECORD,framebuffer(c))));put(m,CURSORS+4,0)
    if not m[DATA+0x14]&1:return m,calls
    for lo,hi,offset in((0x18,0x20,0x30),(0x1c,0x24,0x530)):
        first,last=read(m,DATA+lo),read(m,DATA+hi);fraction=0;sample=first
        if first<=last:
            assert last-first<16,(c,first,last)
            for index in range(first,last+1):
                put(m,U(DATA+offset+U(2*index)),sample,2);fraction=U(fraction+read(m,DATA+0x10))
                if fraction>=0x10000:sample=index;fraction=U(fraction-0x10000)
    row=S(read(m,DATA+0x24));copies=0
    while row>=S(read(m,DATA+0x1c)):
        x0=S(read(m,DATA+0x18));x1=S(read(m,DATA+0x20));stride=read(m,STRIDE)
        if row!=S(read(m,DATA+0x24)) and read(m,U(DATA+0x530+2*row),2)==read(m,U(DATA+0x532+2*row),2):
            a=(U(framebuffer(c)+2*U(row*stride+x0)),U(framebuffer(c)+2*U((row+1)*stride+x0)),U(2*(x1-x0)+2));calls.append((COPY,a));copies+=1;copied(m,c,a,copies)
        else:
            for x in range(x1,x0-1,-1):
                sy=H(read(m,U(DATA+0x530+2*row),2));sx=H(read(m,U(DATA+0x30+2*x),2));stride=read(m,STRIDE)
                src=U(framebuffer(c)+2*U(sy*stride+sx));dst=U(framebuffer(c)+2*U(row*stride+x));put(m,dst,read(m,src,2),2)
        row-=1
    return m,calls
def original(name,path):
    s=(B/path).read_text();a=s.index('glabel '+name+'\n');z=s.index('endlabel '+name,a)
    pairs=re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',s[a:z]);rom=ROM;raw=b''.join(bytes.fromhex(w)for _,_,w in pairs)
    start=int(pairs[0][0],16);assert raw==rom[start:start+len(raw)];return int(pairs[0][1],16),tuple(int(w,16)for _,_,w in pairs)
import re
CALLER_ENTRY,CALLER_WORDS=original('func_1515FDA0','conker/asm/18D250.s');assert CALLER_ENTRY==CALLER
def external(m,c):
    home=STACK+c.phase;return{p:v for p,v in m.items()if not home-512<=p<home+256}
class Machine(FactoryOracle):
    def __init__(self,words,c,connect_copy=False):
        self.c=c;memory=fixture(c);connected={};entry=ENTRY;body=words;args=(RECORD,framebuffer(c))
        if c.caller:
            entry=CALLER;body=CALLER_WORDS;args=(framebuffer(c),);connected.update(zip(range(ENTRY,ENTRY+len(words)*4,4),words))
        if connect_copy:
            rom=ROM;copy=struct.unpack_from('>11I',rom,0x22ec0);image=(B/'conker/build/conker.us.elf').read_bytes();p=elf_slot_offset(image,COPY,44);assert image[p:p+44]==rom[0x22ec0:0x22eec]
            connected.update(zip(range(COPY,COPY+44,4),copy))
        super().__init__(body,memory,c,entry=entry,s={},connected=connected,arguments=args)
        self.copy_count=0;self.connected_copy=connect_copy;self.counts={}
    def record_call(self,t):
        assert t in(ENTRY,COPY),hex(t);a=tuple(map(U,self.arguments(2 if t==ENTRY else 3)))
        self.calls.append((t,a));self.events.append(('CALL',t,a));self.counts[t]=self.counts.get(t,0)+1
    def hook(self,t):
        assert t==COPY and not self.connected_copy;t,a=self.calls[-1];self.copy_count+=1;copied(self.memory,self.c,a,self.copy_count)
        for i in range(4):self.put(self.r[29]+i*4,0xb5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.lo=self.hi=0xa5000010;self.r[2]=a[0]
    def verify(self):
        want,calls=reference(fixture(self.c),self.c)
        assert external(self.memory,self.c)==external(want,self.c),('memory',self.c,[(hex(p),v,want.get(p))for p,v in external(self.memory,self.c).items()if v!=want.get(p)][:10])
        assert self.calls==calls,('calls',self.c,self.calls,calls)
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:],('ABI',self.c)
        return self
def corpus():
    n=0
    for x0,x1 in((0,0),(0,1),(1,4),(2,7),(7,7),(5,4)):
        for y0,y1 in((0,0),(0,1),(1,3),(3,3),(3,2)):
            if x0>x1 and y1>y0:continue
            for step in(0,1,0x7fff,0x8000,0xffff,0x10000,0x10001,0x1ffff,0xffffffff):
                for enabled in(0,1,2,3,128,129):
                    n+=1;yield Case(x0,x1,y0,y1,step,enabled,8 if n%2 else 16,phase=8*(n%2),seed=n)
    for alias in(0,1):
        for step in(0,0x8000,0x10000,0xffffffff):
            for caller in(0,1):
                for flags in(0,4):
                    for mutation in(0,1,2):
                        n+=1;yield Case(step=step,alias=alias,caller=caller,flags=flags,mutation=mutation,phase=8*(n%2),seed=n)
    for x0,x1,y0,y1 in((-1,-2,0,0),(0,0,-1,-2),(0x7fffffff,0x7ffffffe,0,0)):
        n+=1;yield Case(x0,x1,y0,y1,seed=n)
def streams():
    a=struct.unpack('>145I',(O/'original-target.bin').read_bytes());d,r=payload(O/'operand-v5-byte-addresses-owner.o',FN);b=tuple(bound_blob(d,r,SYMBOLS));assert a==b;return a,b
def main():
    assert not(O/'guest-v6.json').exists();a,b=streams();coverage=set();n=0
    for c in corpus():
        n+=1
        for w in(a,b):
            m=Machine(w,c).run().verify();coverage.update(m.visits)
    connected=0;copycov=set()
    for c in(Case(step=0),Case(step=0x8000),Case(step=0,caller=1),Case(step=0x8000,alias=1)):
        for w in(a,b):
            m=Machine(w,c,True).run().verify();copycov.update(p for p in m.visits if COPY<=p<COPY+44);connected+=1
    reached=len({ENTRY+i*4 for i in range(145)}&coverage);assert reached==145,reached;assert len(copycov)==11
    q=dict(passed=True,cases=n,executions=n*2,all_target_words=reached,connected_original_copy_executions=connected,original_copy_words=len(copycov),full_original_caller_words=len(CALLER_WORDS),all_saved_registers_fixed=True,source_installed=False,matching_credit=0)
    (O/'guest-v6.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
