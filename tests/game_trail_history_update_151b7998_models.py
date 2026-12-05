"""Independent ring/opacity reference and concrete complete MIPS leaf execution."""
from pathlib import Path
from dataclasses import dataclass
from collections import Counter
import itertools,json,struct,sys
from tools.experiments import game_trail_history_update_151b7998_match as p
from tools.tests import game_trail_history_update_151b7998_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
ENTRY=p.ENTRY;LIMIT=p.SYMBOLS['D_800AA484'];OWNER,RECORDS=0x30000,0x50000
U=lambda n:n&0xffffffff;S8=lambda n:((n&255)^128)-128;bits=fp.bits;floating=fp.floating
@dataclass(frozen=True)
class Case:
    capacity:int=20;head:int=0;tail:int=0;count:int=19;pattern:int=0;limit:int=0x4495c000;rm:int=0;seed:int=0;phase:int=0;null_records:bool=False;entry_csr:object=None
def home(c):return STACK+c.phase
def initial_csr(c):return c.entry_csr if c.entry_csr is not None else c.rm|((c.seed&3)<<2)|((c.seed&4)<<10)|((c.seed&8)<<20)
def data(m,a,n):return bytes(m[a+i]for i in range(n))
def public(m,c):return{a:v for a,v in m.items()if not home(c)-1024<=a<home(c)+256}
def distances(c):
    patterns=((0.,),(100.,),(400.,),(1198.,),(1199.,),(0.,800.,400.,0.),(.125,3.5,700.,900.),(-.25,400.,800.,0.),(float('nan'),100.,200.),(float('inf'),100.),(-0.,0.,0.),(0.,2.**-24,1.,-1.))
    return tuple(bits(patterns[c.pattern%len(patterns)][i%len(patterns[c.pattern%len(patterns)])])for i in range(128))
def fixture(c):
    m={home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-1024,256)}
    for a,n in((OWNER-32,256),(RECORDS-32,128*20+64),(LIMIT-4,12)):m.update({a+j:(j*29+c.seed*11+90)&255 for j in range(n)})
    put(m,OWNER+148,0 if c.null_records else RECORDS);m[OWNER+37]=c.capacity;m[OWNER+44]=c.count&255;m[OWNER+45]=c.tail&255;m[OWNER+46]=c.head&255;put(m,LIMIT,c.limit)
    for i,distance in enumerate(distances(c)):
        for j in range(3):put(m,RECORDS+20*i+4*j,bits(float(i*(j+1)-10+j*3)))
        put(m,RECORDS+20*i+12,distance)
    return m
def reference(initial,c):
    m=dict(initial);csr=initial_csr(c);events=[];scan=prune=fade=0
    def calc(fn,a,b=0):
        nonlocal csr
        events.append((fn,a,b,csr&3));value,csr=fp.calc(fn,a,b,csr);return value
    def eq(a,b):return bool(calc(50,a,b))
    def lt(a,b):return bool(calc(60,a,b))
    def unsigned(a):
        nonlocal csr
        old=csr;csr=1;v=calc(13,a)
        if csr&0x78:
            shifted=calc(1,a,0x4f000000);csr=1;v=calc(13,shifted)
            v=0xffffffff if csr&0x78 else v|0x80000000
        elif v&0x80000000:v=0xffffffff
        csr=old;return v
    records=read(m,OWNER+148)
    if S8(m[OWNER+44])>=2:
        total=bits(0.);index=S8(m[OWNER+46])-1
        if index<0:index=m[OWNER+37]-1
        tail=S8(m[OWNER+45])
        if index!=tail:
            limit=read(m,LIMIT)
            while True:
                scan+=1;assert scan<=256,('Nonterminating scan',c)
                newer=index;index-=1
                if index<0:index=m[OWNER+37]-1
                point=U(records+20*newer);distance=read(m,point+12);total=calc(0,total,distance)
                if lt(limit,total):
                    if not eq(bits(0.),distance):
                        numerator=calc(1,total,limit);new=[read(m,point+4*j)for j in range(3)];ratio=calc(3,numerator,distance);older=U(records+20*index);old=[read(m,older+4*j)for j in range(3)]
                        dx=calc(1,old[0],new[0]);dy=calc(1,old[1],new[1]);px=calc(2,dx,ratio);dz=calc(1,old[2],new[2]);py=calc(2,dy,ratio);x=calc(1,old[0],px);pz=calc(2,dz,ratio);y=calc(1,old[1],py);put(m,older,x);put(m,older+4,y);z=calc(1,old[2],pz);one_minus=calc(1,bits(1.),ratio);put(m,older+8,z);put(m,point+12,calc(2,read(m,point+12),one_minus));tail=S8(m[OWNER+45])
                    total=limit
                    while index!=tail:
                        prune+=1;assert prune<=512,('Nonterminating prune',c)
                        m[OWNER+45]=(tail+1)&255;tail=S8(m[OWNER+45])
                        if tail==m[OWNER+37]:m[OWNER+45]=0;tail=S8(m[OWNER+45])
                        m[OWNER+44]=(S8(m[OWNER+44])-1)&255
                if index==tail:break
        reciprocal=bits(0.)if eq(total,bits(0.))else calc(3,bits(1.),total)
    if S8(m[OWNER+44])>=2:
        remaining=total;scale=calc(2,bits(255.),reciprocal);index=S8(m[OWNER+46])-1
        while True:
            fade+=1;assert fade<=256,('Nonterminating fade',c)
            alpha=calc(2,remaining,scale)
            if index<0:index=m[OWNER+37]-1
            point=U(records+20*index);converted=unsigned(alpha);distance=read(m,point+12);m[point+16]=converted&255;remaining=calc(1,remaining,distance)
            if index==S8(m[OWNER+45]):break
            index-=1
    return m,csr,events,(scan,prune,fade)
class Machine(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,args=None,connected=None):
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s=p.SYMBOLS,arguments=(OWNER,)if args is None else args,connected=connected);self.c=c;self.fcsr=initial_csr(c);self.condition=bool(self.fcsr&0x800000);self.fp_events=[];self.initial=dict(self.memory);self.before_f=self.f[:]
    def execute(self,w):
        op,rs,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and rs in(2,6):
            if rs==2:self.r[rt]=self.fcsr
            else:self.fcsr=U(self.r[rt]);self.condition=bool(self.fcsr&0x800000)
        elif op==17 and rs==16 and fn in(0,1,2,3,4,36,50,60):
            actual=13 if fn==36 else fn;a,b=self.f[fs],0 if fn in(4,36)else self.f[rt];self.fp_events.append((actual,a,b,self.fcsr&3));v,self.fcsr=fp.calc(actual,a,b,self.fcsr)
            if fn in(50,60):self.condition=bool(v)
            else:self.f[fd]=v
        else:super().execute(w)
        self.r[0]=0
    def record_call(self,t):raise AssertionError(('Unexpected leaf call',hex(t)))
    def verify(self):
        expected,csr,events,iterations=reference(self.initial,self.c)
        assert public(self.memory,self.c)==public(expected,self.c),(self.c,'memory')
        # Equality's operand order is immaterial; arithmetic operand order is retained.
        def normalize(rows):return Counter((fn,*(sorted((a,b))if fn==50 else(a,b)),rm)for fn,a,b,rm in rows)
        assert normalize(self.fp_events)==normalize(events),(self.c,'FP operands',normalize(self.fp_events)-normalize(events),normalize(events)-normalize(self.fp_events))
        assert self.fcsr==csr and self.r[2]==1 and self.r[29]==home(self.c)and self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:],(self.c,'ABI/FCSR',hex(self.fcsr),hex(csr))
        return iterations
def streams():
    out=[struct.unpack('>168I',(p.O/'original-target.bin').read_bytes())]
    for name in('selected-owner.o','selected-generated.o'):
        blob,refs=p.payload(p.O/name,p.FN);out.append(tuple(p.bound_blob(blob,refs,p.SYMBOLS)))
    return tuple(out)
def corpus():
    capacities=(1,2,3,4,7,10,12,20,32,127)
    for i in range(640):
        cap=capacities[i%len(capacities)];yield Case(capacity=cap,head=(i//3)%cap,tail=(i//7)%cap,count=(-128,-1,0,1,2,3,19,127)[i%8],pattern=(i//5)%11,rm=i%4,seed=i%16,phase=(i&1)*8)
    for head,tail,rm in itertools.product((-128,-1),(0,3,-1),range(4)):yield Case(capacity=20,head=head,tail=tail,count=127,pattern=4,rm=rm)
    for limit,rm in itertools.product((0,0x80000000,bits(1.),0x7fc12345,0x7f800000,0xff800000),range(4)):yield Case(limit=limit,rm=rm,pattern=2)
    for count,rm in itertools.product((-128,-1,0,1),range(4)):yield Case(count=count,head=-128,tail=-1,null_records=True,rm=rm)
    for rm in range(4):yield Case(capacity=4,head=0,tail=0,count=3,pattern=11,rm=rm)
def main():
    fp.main();programs=streams();seen=[set(),set(),set()];count=0;iterations=[0,0,0]
    for c in corpus():
        states=[]
        for side,words in enumerate(programs):
            m=Machine(words,c).run();t=m.verify();states.append(m);seen[side]|=m.visits
        a,b,n=states;assert(a.memory,a.r,a.f,a.fcsr,a.condition,a.trace)==(n.memory,n.r,n.f,n.fcsr,n.condition,n.trace)
        assert public(a.memory,c)==public(b.memory,c)and a.fcsr==b.fcsr
        for j,v in enumerate(t):iterations[j]+=v
        count+=1
    assert set(range(ENTRY,ENTRY+672,4))-{ENTRY+400}<=seen[0]and set(range(ENTRY,ENTRY+664,4))-{ENTRY+400}<=seen[1],([hex(x)for x in set(range(ENTRY,ENTRY+672,4))-seen[0]],[hex(x)for x in set(range(ENTRY,ENTRY+664,4))-seen[1]])
    row=dict(cases=count,executions=count*3,scan_iterations=iterations[0],prune_iterations=iterations[1],fade_iterations=iterations[2],all_four_rounding_modes=True,actual_capacity20_and_max_signed_capacity127=True,full_128_record_arena_and_owner_compared=True,negative_signed_ring_fields_and_early_null_records=True,raw_original_public_state_ABI_FCSR_equal=True,normalized_literal_memory_registers_FP_status_and_accesses_equal=True,original_words_reached=len(seen[0]),raw_words_reached=len(seen[1]),unreachable_duplicate_word100_byte_qualified=True,masked_SSE_backend_only=True,hardware_FP_traps_or_gameplay_acceptance_claimed=False,source_installed=False,matching_credit=0)
    (p.O/'semantic-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
