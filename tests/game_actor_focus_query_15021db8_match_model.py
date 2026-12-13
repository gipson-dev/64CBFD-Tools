"""Independent byte/return/write-order reference for the six-argument leaf."""
from tools.experiments.game_actor_focus_query_15021db8_match import *
from dataclasses import dataclass,replace
import itertools,math
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x15021DB8
ACTORS=0x800CC2D0;CAMERA=0x150000;GATES=0x152000;DESCS=0x160000
HEADERS=0x170000;KEYS=0x180000;OUTPUT=0x190000;VALUES=0x200000
VALUE_STRIDE=512*68
REGIONS=((0x800C3500,4096),(0x800DBFEC,16),(0x80096A10,4),(ACTORS,26*812),(CAMERA,1024),(GATES,1024),(DESCS,4096),(HEADERS,2048),(KEYS,2048),(OUTPUT,64),(VALUES-32,2*VALUE_STRIDE+64))
ROOT_LABEL='candidate-final-v10'
U=lambda n:n&0xFFFFFFFF
def byte_signed(n):return (n^128)-128
def half_signed(n):return (n^32768)-32768
def fadd(a,b):return bits(floating(a)+floating(b))
@dataclass(frozen=True)
class Case:
    seed:int=0
    phase:int=0
    group:int=0
    enabled:int=1
    count:int=2
    selected:int=1
    gates:int=0
    kind:int=2
    identity:int=255
    descriptor_id:int=255
    primary:int=255
    fallback:int=255
    reference:int=0
    height:int=0
    alias:int=0
    pattern:int=0
    actor_index:int=1

def record_base(g):return VALUES+g*VALUE_STRIDE+128*68
def arguments(c):
    value=record_base(c.group)+c.selected*68
    focus=OUTPUT+16
    first,second,third=OUTPUT,OUTPUT+4,OUTPUT+8
    if c.alias==1:first=second=third=focus=OUTPUT
    elif c.alias==2:focus=record_base(c.group)+c.reference*68
    elif c.alias==3:focus=record_base(c.group)+c.reference*68-4
    elif c.alias==4:focus=CAMERA+0x2F8
    elif c.alias==5:first,second,third=value+0x24,value+0x28,value+0x2C
    elif c.alias==6:first,second,third=OUTPUT+4,OUTPUT+8,OUTPUT+4;focus=OUTPUT+4
    return tuple(map(U,(first,second,third,focus,c.actor_index,c.group)))

def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-256,512)}
    for base,n in REGIONS:m.update({base+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    for g in range(2):
        m[0x800C35EA+g]=c.enabled;m[0x800C363A+g]=c.count
        put(m,0x800C35C8+4*g,GATES+512*g);put(m,0x800C35F0+4*g,DESCS+2048*g);put(m,0x800C3958+4*g,record_base(g))
        for j in range(256):
            gate=0 if c.gates==1 or c.gates==2 and j==c.selected or c.gates==3 and j&1 else 0x8001
            put(m,GATES+512*g+2*j,gate,2);d=DESCS+2048*g+j*8
            put(m,d,c.kind if j==c.selected or j==c.selected+1 else 1,2)
            m[d+2]=c.descriptor_id if j==c.selected or j==c.selected+1 else(c.descriptor_id^0x55)
            h=HEADERS+1024*g+4*j
            m[h]=0;m[h+1]=c.fallback;m[h+2]=c.primary;m[h+3]=0xA5
        for j in range(-128,384):
            p=record_base(g)+j*68
            for off in range(0,68,4):put(m,p+off,bits((j*17+off-c.seed*3)*.125))
            if c.pattern==1:
                for off,w in((0,0x80000000),(4,0x80000000),(8,1),(36,0x80000000),(40,0),(44,0x80000000)):put(m,p+off,w)
            elif c.pattern==2:
                for off,w in((0,0x7FC12345),(8,0xFFC00001),(36,0x7FC2468A),(40,0xFFC98765),(44,0x7FC11223)):put(m,p+off,w)
            elif c.pattern==3:
                for off,w in((0,0x71400000),(4,0x501502F9),(8,0xF1400000),(36,1),(40,0x80000001),(44,0x3F000000)):put(m,p+off,w)
        if 0<=c.selected<256:
            # Set the actual shared table words only for the selected record.
            # Guest indices past a 30-element row are tested separately from C.
            put(m,0x800C3960+120*g+4*c.selected,HEADERS+1024*g+4*c.selected)
            put(m,0x800C3688+120*g+4*c.selected,KEYS)
    for j in range(256):m[KEYS+8*j+5]=c.reference&255;put(m,KEYS+8*j+6,c.height,2)
    put(m,0x800DBFF0,CAMERA)
    for off,v in((0x2F8,-42.25),(0x2FC,-0.0 if c.pattern==1 else 17.5),(0x300,64.75)):put(m,CAMERA+off,bits(v))
    address=U(ACTORS+U(c.actor_index)*812+0x3B);m[address]=c.identity
    put(m,0x80096A10,0xC7C34F80)
    return m

def public(m):return {p:v for p,v in m.items()if not STACK-256<=p<STACK+512}
def wire(m):return b''.join(bytes(m[p+i]for i in range(n))for p,n in REGIONS)
def reference(initial,c):
    m=dict(initial);writes=[];a0,a1,a2,a3,actorIndex,g=arguments(c)
    def store(p,v):put(m,p,v);writes.append(('W',p,4,v))
    def value(j):return read(m,0x800C3958+4*g)+j*68
    if m[0x800C35EA+g]!=1:return m,0,writes
    limit=m[0x800C363A+g];gate=read(m,0x800C35C8+4*g)
    for j in range(limit):
        if not read(m,gate+2*j,2):continue
        d=read(m,0x800C35F0+4*g)+8*j
        if read(m,d,2)!=2:continue
        if m[U(ACTORS+actorIndex*812+0x3B)]!=m[d+2]:continue
        header=read(m,0x800C3960+120*g+4*j);preferred=m[header+2]
        if preferred!=255:
            key=read(m,0x800C3688+120*g+4*j)+8*preferred;ref=byte_signed(m[key+5])
            store(a3,read(m,value(ref)))
            # The first output can overlap the height or value storage.
            height=half_signed(read(m,key+6,2));store(a3+4,fadd(read(m,value(ref)+4),bits(float(height))))
            store(a3+8,read(m,value(ref)+8));return m,0,writes
        fallback=m[header+1]
        if fallback!=255:
            key=read(m,0x800C3688+120*g+4*j)+8*fallback
            if m[key+5]==0:
                store(a0,read(m,value(j)+40));store(a1,read(m,value(j)+36));store(a2,read(m,value(j)+44));return m,1,writes
            camera=read(m,0x800DBFF0)
            store(a3,read(m,camera+0x2F8));height=half_signed(read(m,key+6,2));store(a3+4,fadd(read(m,camera+0x2FC),bits(float(height))))
            store(a3+8,read(m,camera+0x300));return m,0,writes
        missing=read(m,0x80096A10)
        for off in(0,4,8):store(a3+off,missing)
        return m,0,writes
    return m,0,writes

class Oracle(FactoryOracle):
    def __init__(self,words,memory,c,entry=ENTRY,connected=None):
        super().__init__(words,memory,c,entry=entry,s={},arguments=arguments(c),connected=connected)
        self.before=self.r[:];self.before_f=self.f[:];self.fcsr=self.initial_fcsr=0
    def record_call(self,t):raise AssertionError(('leaf made an unexpected call',hex(t)))

def roots():
    truth=struct.unpack('>155I',(O/'original-target.bin').read_bytes())
    raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),dict(SYMBOLS,**{'.rodata':0x800969E0})))
    return truth,raw
def compare(c,words):
    initial=fixture(c);want,result,writes=reference(initial,c);m=Oracle(words,initial,c);m.run()
    a,b=public(m.memory),public(want)
    assert a==b,(c,'public bytes',[(hex(p),a.get(p),b.get(p))for p in sorted(a.keys()|b.keys())if a.get(p)!=b.get(p)][:8])
    assert m.r[2]==result,(c,'return',m.r[2],result)
    actual=[e for e in m.trace if e[0]=='W'and not STACK-256<=e[1]<STACK+512]
    assert actual==writes,(c,'public write sequence',actual,writes)
    assert not m.calls and all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:]and m.fcsr==m.initial_fcsr,(c,'saved ABI/control')
    return m
def cases():
    rows=[Case(count=n,selected=j,enabled=e)for n,j,e in itertools.product((0,1,30,255),(0,1,29,254),(0,2,255))]
    rows += [Case(count=n,selected=j,group=g,gates=k,kind=kind,identity=uid,descriptor_id=uid)for n,j,g,k,kind,uid in itertools.product((1,3,30,255),(0,2,29,254),(0,1),(0,1,2,3),(0,1,2,3,65535),(0,128,255))if (n+j+g+k+kind+uid)%31==0]
    rows += [Case(count=30,selected=17,group=g,primary=sel,reference=ref,height=h,alias=a,pattern=p)for g,sel,ref,h,a,p in itertools.product((0,1),(0,128,254),(-128,-1,0,1,127),(-32768,-1,0,32767),range(7),range(4))if (g+sel+ref+h+a+p)%151==0]
    rows += [Case(count=30,selected=29,group=g,fallback=sel,reference=ref,height=h,alias=a,pattern=p)for g,sel,ref,h,a,p in itertools.product((0,1),(0,128,254),(0,-128,127),(-32768,0,32767),range(7),range(4))if (g+sel+ref+h+a+p)%53==0]
    rows += [Case(count=30,selected=29,group=g,alias=a,pattern=p)for g,a,p in itertools.product((0,1),range(7),range(4))]
    rows += [Case(count=255,selected=254,group=g,primary=s,reference=r,height=-32768)for g,s,r in itertools.product((0,1),(0,254),(-128,127))]
    rows += [Case(count=3,selected=j,primary=2,reference=r,height=h,alias=a,pattern=p)for j,r,h,a,p in ((0,-128,-32768,0,0),(1,-1,32767,1,1),(2,127,-1,3,2),(1,0,0,2,3))]
    rows += [Case(count=1,selected=0,identity=i,descriptor_id=d)for i,d in ((128,0),(255,127),(255,255))]
    rows += [Case(count=30,selected=29,primary=254,reference=-128,height=h,alias=a)for h,a in itertools.product((-32768,32767),(2,3))]
    return [replace(c,seed=i,phase=8 if i&1 else 0,actor_index=i%26)for i,c in enumerate(rows)]
def main():
    dest=O/'model-v14.json';assert not dest.exists()and json.loads((O/'selected-source-v10.json').read_bytes())['passed']
    truth,raw=roots();visited=set();rows=cases()
    for j,c in enumerate(rows):
        a,b=compare(c,truth),compare(c,raw);visited.update(a.visits)
        if j%100==0:print('CASES',j,flush=True)
    row=dict(passed=True,cases=len(rows),runs=2*len(rows),raw_words=len(raw),retail_words=155,frame=8,wire_bytes=sum(n for _,n in REGIONS),retail_words_visited=sum(ENTRY<=p<ENTRY+620 for p in visited),unvisited_retail_indices=[i for i in range(155)if ENTRY+4*i not in visited],all_public_bytes_returns_float_bits_ordered_writes_and_saved_ABI_equal=True,zero_child_calls=True,guest_extended_row_indices_not_portable_C_claim=True,providers_and_hardware_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
