"""Independent event/queue bytes, with both actual original helpers connected."""
from tools.experiments.game_sequence_event_dispatch_150242f8_match import *
from dataclasses import dataclass,replace
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import signed
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x150242F8;INSERT=0x150241B4;FLUSH=0x15024130;DISPATCH=0x1502A8A0
EVENTS=0x200000;QUEUES=0x300000;COUNTS=0x400000;MARK=0x500000
MAXEVENTS=32;ROW=MAXEVENTS*8;QCAP=512;QB=QCAP*12
INHIBIT=0x800C3C8C;ENABLED=0x800C35EA;BUSY=0x800C3638;CHANNELS=0x800C363A;DONE=0x800C35C0;CURRENT=0x800C35B0;PREVIOUS=0x800C35B8;LIMIT=0x800C3C9A;TABLE=0x800C3688;COUNT_TABLE=0x800C35D8;QUEUE=0x800C3D50
REGIONS=((0x800C3500,3072),(EVENTS-16,60*ROW+32),(QUEUES-16,2*QB+32),(COUNTS-16,152),(MARK,16))
ROOT_LABEL='candidate-final-v24';U=lambda x:x&0xFFFFFFFF;H=lambda x:((x&65535)^32768)-32768
@dataclass(frozen=True)
class Case:
    seed:int=0
    phase:int=0
    group:int=0
    pass_:int=0
    inhibit:int=0
    enabled:int=1
    capacity:int=3
    channels:int=3
    count:int=12
    current:int=10
    previous:int=-1
    start:int=0
    pattern:int=0
    null:int=0
    mutation:int=0
    alias:int=0
def event_base(g,j):return EVENTS+(g*30+j)*ROW
def count_address(c):return STACK+c.phase-16
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-768,544)}
    for p,n in REGIONS:m.update({p+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    m[INHIBIT]=c.inhibit;m[BUSY]=0xA5;put(m,LIMIT,c.capacity,2);put(m,QUEUE,QUEUES)
    sequences=(
      ((1,0,0),(17,3,0),(2,0,0),(0,0,10),(3,255,0),(17,0,0),(0,5,0),(4,1,0)),
      ((1,255,0),(17,255,0),(2,0,0),(17,1,0),(3,128,0),(0,0,32767),(17,255,0),(4,1,0)),
      ((-128,128,0),(17,255,0),(-1,0,0),(0,0,-1),(1,255,0),(17,0,0),(0,1,0),(2,128,0)),
      ((1,0,0),(2,0,0),(17,0,0),(3,0,0),(0,0,10),(17,0,0),(4,1,0),(5,2,0)),
    )
    for g in range(2):
        m[ENABLED+g]=c.enabled;m[CHANNELS+g]=c.channels;put(m,CURRENT+4*g,c.current);put(m,PREVIOUS+4*g,c.previous);put(m,COUNT_TABLE+4*g,COUNTS+60*g)
        for j in range(30):
            base=event_base(g,0 if c.alias==1 else j);put(m,TABLE+120*g+4*j,0 if c.null==1 or c.null==2 and j%2==0 else base);put(m,COUNTS+60*g+2*j,c.count,2)
            real=event_base(g,j)
            for k in range(MAXEVENTS):
                p=real+8*k;tag,delta,value=sequences[c.pattern%4][k-4]if 4<=k<12 else(1,1,0)
                if k==0:value=c.start;tag=0;delta=0
                m[p]=tag&255;m[p+1]=delta;put(m,p+2,value,2)
    for b in range(2):
        for j in range(QCAP):
            p=QUEUES+b*QB+12*j;put(m,p,event_base(0,j%30)+8*(j%MAXEVENTS));put(m,p+4,0xABCD0000+j);m[p+8]=j&255;put(m,p+10,j*3,2)
    return m
def public(m):return{p:v for p,v in m.items()if not STACK-768<=p<STACK+544}
def wire(m):return b''.join(bytes(m[p+i]for i in range(n))for p,n in REGIONS)
def effect(m,c,ordinal,args):
    put(m,MARK,0x13570000+ordinal)
    if c.mutation==1:put(m,CURRENT+4*c.group,0x80000000)
    elif c.mutation==2:m[CHANNELS+c.group]=0
    elif c.mutation==3:
        cell=TABLE+120*c.group;put(m,cell,event_base(c.group,0)+8);put(m,COUNTS+60*c.group,7,2)
    elif c.mutation==4:put(m,QUEUE,QUEUES+QB);put(m,LIMIT,1,2)
    elif c.mutation==5:
        p=event_base(c.group,0)+8*5;m[p]=0;m[p+1]=0;put(m,p+2,-32768,2)
    elif c.mutation==6:put(m,PREVIOUS+4*c.group,0x7FFFFFFF)
    elif c.mutation==7:put(m,LIMIT,0,2)
def reference(initial,c):
    m=dict(initial);calls=[];observations=[];root_writes=[];g=c.group;countp=count_address(c);ordinal=0
    def store(p,v,n=4,root=False):
        put(m,p,U(v),n)
        if root:root_writes.append(('W',p,n,v&((1<<(8*n))-1)))
    def flush(n,group):
        nonlocal ordinal
        calls.append((FLUSH,(U(n),U(group))))
        for j in range(n):
            p=read(m,QUEUE)+12*j;a=(read(m,p),m[p+8],read(m,p+10,2),read(m,p+4),U(group));calls.append((DISPATCH,a));observations.append((a,wire(m)));ordinal+=1;effect(m,c,ordinal,a)
    def insert(value,channel,index,time):
        entries=read(m,QUEUE);a=(entries,countp,value,U(channel),U(index),U(time),g);calls.append((INSERT,a));size=signed(read(m,countp))
        if size>=read(m,LIMIT,2):flush(size,g);store(countp,0);return
        at=size
        for j in range(size):
            if signed(read(m,entries+12*j+4))>=time:at=j;break
        for j in range(size-1,at-1,-1):
            packet=bytes(m[entries+12*j+i]for i in range(12))
            for i,v in enumerate(packet):m[entries+12*(j+1)+i]=v
        p=entries+12*at;store(p,value);store(p+8,channel,1);store(p+4,time);store(p+10,index,2);store(countp,read(m,countp)+1)
    if m[INHIBIT]==2 or m[ENABLED+g]!=1 or read(m,LIMIT,2)==0:return m,calls,observations,root_writes
    store(BUSY,0,1,True);store(countp,0);channels=m[CHANNELS+g];channel=0
    while channel<channels:
        assert channel<30,('ordinary fixture would leave its row',c,channel)
        cell=TABLE+120*g+4*channel;base=read(m,cell)
        if base:
            now=signed(read(m,CURRENT+4*g))
            if signed(read(m,PREVIOUS+4*g))!=now:
                event=base+32;count=read(m,read(m,COUNT_TABLE+4*g)+2*channel,2);offset=32;index=4;time=H(read(m,base+2,2))
                if U(index)<count:
                    budget=0
                    while True:
                        budget+=1;assert budget<10000,(c,'event budget')
                        delta=m[event+1]
                        if delta==0 and m[event]==0:time=H(read(m,event+2,2))
                        else:
                            if now>=time and signed(read(m,PREVIOUS+4*g))<time:
                                while U(index)<count:
                                    tag=m[event]
                                    if c.pass_==0 and tag!=17 or c.pass_==1 and tag==17:insert(event,channel,index,time)
                                    delta=m[event+1]
                                    if delta!=0 or delta==0 and m[event]==0:break
                                    event+=8;offset=signed(U(event-read(m,cell)));count=read(m,read(m,COUNT_TABLE+4*g)+2*channel,2);index=offset>>3
                                now=signed(read(m,CURRENT+4*g))
                            if now<time:break
                            delta=m[event+1];count=read(m,read(m,COUNT_TABLE+4*g)+2*channel,2);offset=signed(U(event-read(m,cell)))
                            if delta==0:
                                while True:
                                    if m[event]==0:time=H(read(m,event+2,2));break
                                    offset=signed(U(offset+8));event+=8
                                    if U(offset>>3)>=count:delta=m[event+1];break
                                    delta=m[event+1]
                                    if delta!=0:break
                            time=signed(U(time+delta))
                        offset=signed(U(offset+8));index=offset>>3;event+=8
                        if U(index)>=count:break
                    channels=m[CHANNELS+g]
        channel+=1
    flush(signed(read(m,countp)),g);store(BUSY,1,1,True)
    if c.pass_==0:store(DONE+g,1,1,True)
    return m,calls,observations,root_writes
def helper_code():
    rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes();out={}
    for entry,n in((FLUSH,33),(INSERT,81)):
        at=entry-0x15000000+0x2D4B0;data=rom[at:at+4*n];off=elf_slot_offset(elf,entry,4*n);assert data==elf[off:off+4*n]
        out.update(zip(range(entry,entry+4*n,4),struct.unpack('>%dI'%n,data)))
        p=O/('original-helper-%08X.bin'%entry)
        if p.exists():assert p.read_bytes()==data
        else:p.write_bytes(data)
    return out
class Oracle(FactoryOracle):
    def __init__(self,words,c,initial=None):
        super().__init__(words,fixture(c)if initial is None else initial,c,entry=ENTRY,s={},arguments=(U(c.pass_),U(c.group)),connected=helper_code());self.before=self.r[:];self.before_f=self.f[:];self.dispatch_observations=[];self.root_writes=[]
    def put(self,p,v,n):
        super().put(p,v,n)
        if getattr(self,'recording',False)and getattr(self,'own_instruction',False)and ENTRY<=self.current_pc<ENTRY+788 and not STACK-768<=p<STACK+544:self.root_writes.append(('W',p,n,v&((1<<(8*n))-1)))
    def record_call(self,t):
        assert t in(INSERT,FLUSH,DISPATCH),hex(t);a=tuple(map(U,self.arguments({INSERT:7,FLUSH:2,DISPATCH:5}[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==DISPATCH:self.dispatch_observations.append((a,wire(self.memory)))
    def hook(self,t):
        assert t==DISPATCH;effect(self.memory,self.case,len(self.dispatch_observations),self.calls[-1][1])
        for i in range(5):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.r[2]=0xDEADBEEF;self.hi=0xA5000010;self.lo=0xA5000011
def compare(words,c,initial=None):
    initial=fixture(c)if initial is None else initial;want,calls,observations,writes=reference(initial,c);m=Oracle(words,c,initial);m.run();a,b=public(m.memory),public(want)
    assert a==b,(c,'public',[(hex(p),a.get(p),b.get(p))for p in sorted(a.keys()|b.keys())if a.get(p)!=b.get(p)][:8])
    assert m.calls==calls,(c,'calls',[(i,a,b)for i,(a,b)in enumerate(zip(m.calls,calls))if a!=b][:2],len(m.calls),len(calls))
    assert m.dispatch_observations==observations,(c,'command-boundary queue/global snapshots')
    assert m.root_writes==writes,(c,'root writes',m.root_writes,writes)
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:],(c,'saved ABI')
    return m
def cases():
    rows=[Case(pass_=p,inhibit=i,enabled=e,capacity=q,channels=n,null=z)for p,i,e,q,n,z in itertools.product((0,1,2,-1),(0,2,255),(0,1,255),(0,1,3),(0,1,3),(0,1,2))if(p+i+e+q+n+z)%53==0]
    rows +=[Case(pass_=p,capacity=q,channels=n,count=k,current=now,previous=prev,start=start,pattern=pat,mutation=mut,alias=alias)for p,q,n,k,now,prev,start,pat,mut,alias in itertools.product((0,1,2),(1,2,3,20),(1,3),(0,4,5,8,12),(-1,0,3,10,33300),(-32768,-1,0,3,32600),(0,32700),range(4),range(8),(0,1))if(p*3+q*5+n*7+k*11+now*13+prev*17+start*19+pat*23+mut*29+alias*31)%3001==0]
    rows +=[Case(pass_=p,capacity=q,channels=n,pattern=pat,mutation=mut,start=32700 if pat==1 else 0,current=33300 if pat==1 else 10,previous=32600 if pat==1 else -1)for p,q,n,pat,mut in itertools.product((0,1),(1,3,20),(1,3,30),range(4),range(8))if(p+q+n+pat+mut)%17==0]
    rows +=[Case(pass_=p,pattern=pat,capacity=1,mutation=2,channels=n)for p,pat,n in itertools.product((0,1),(0,3),(127,128,255))]
    rows +=[Case(pass_=p,current=0,previous=-1,start=32767,count=k,channels=1)for p,k in itertools.product((0,1),(32768,65535))]
    return[replace(c,seed=j,group=j%2,phase=8 if j&1 else 0)for j,c in enumerate(rows)]
def main():
    dest=O/'model-v14.json';assert not dest.exists();truth=struct.unpack('>197I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),SYMBOLS));rows=cases();vis=set()
    for j,c in enumerate(rows):
        for label,words in(('retail',truth),('raw',raw)):
            m=compare(words,c)
            if label=='retail':vis.update(m.visits)
        if j%100==0:print('CASES',j,flush=True)
    (O/'cases-v14.json').write_text(json.dumps([c.__dict__ for c in rows],indent=2)+'\n')
    row=dict(passed=True,cases=len(rows),runs=2*len(rows),raw_words=197,retail_words=197,frame=152,private_queue_count_SP_offset=136,public_wire_bytes=sum(n for _,n in REGIONS),both_actual_original_helpers_connected=True,all_public_bytes_insert_flush_dispatch_args_and_command_boundary_snapshots_equal=True,root_flag_writes_and_saved_ABI_equal=True,void_V0_not_observed=True,high_channel_bytes_use_early_callback_shrink=True,retail_words_visited=sum(ENTRY<=p<ENTRY+788 for p in vis),unvisited_retail_indices=[j for j in range(197)if ENTRY+4*j not in vis],source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
