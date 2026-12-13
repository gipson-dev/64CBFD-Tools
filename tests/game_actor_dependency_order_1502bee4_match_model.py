"""Independent actor bytes and cached dependency order with actual original bzero."""
from tools.experiments.game_actor_dependency_order_1502bee4_match import *
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x1502BEE4;INIT=0x1503F964;BZERO=0x100226F0;UPDATE=0x1502BD84;ATTACH=0x1502F3C8;COPY=0x1502F948;POST=0x15030468;OPTION=0x1507C22C
BASE=0x800CC2D0;END=0x800D121C;STRIDE=0x32C;MASK=0x800C3E74;STARTFLAG=0x800C3E90;FINALFLAG=0x800C3E70;ENABLE=0x800BEAC0;MARK=0x600000
REGIONS=((BASE-16,26*STRIDE+32),(0x800C3E60,64),(ENABLE-16,32),(MARK,16));ROOT_LABEL='candidate-v7';U=lambda x:x&0xFFFFFFFF
ARGC={INIT:0,BZERO:2,UPDATE:2,ATTACH:0,COPY:1,POST:0,OPTION:1}
@dataclass(frozen=True)
class Case:
    seed:int=0
    phase:int=0
    pattern:int=1
    masks:int=2
    mutation:int=0
    enable:int=0
def actor(i):return BASE+i*STRIDE
def depth_pointer(c):return STACK+c.phase-136+60
def fixture(c):
    m={STACK+i:(i*17+c.seed*13+0xA5)&255 for i in range(-640,544)}
    for p,n in REGIONS:m.update({p+i:(i*29+c.seed*11+0x5A)&255 for i in range(n)})
    order=[(i*7+c.seed)%25 for i in range(25)];rank={slot:j for j,slot in enumerate(order)}
    for i in range(26):
        active=0 if c.pattern==0 or i==25 else(0x80000000 if (i+c.seed)%3==0 else 1)
        if c.pattern==6:active=1 if i==c.seed%25 else 0
        if c.pattern==4 and (i+c.seed)%3==0:active=0
        pred=0
        if i<25:
            if c.pattern in(2,6):pred=i if i else 0
            elif c.pattern==3:pred=i+2 if i<24 else 0
            elif c.pattern in(4,5):pred=order[(rank[i]-1)//2]+1 if rank[i]else 0
            elif c.pattern==7:pred=26
        put(m,actor(i),active);m[actor(i)+0x65]=pred
        values=(0,(i+c.seed)%32+1,(i*13+c.seed*47)&255,255,(0,1,16,17,31,32,33,127,128,255)[i%10])
        m[actor(i)+0x274]=values[c.masks]
    m[ENABLE]=c.enable;m[STARTFLAG]=0xC7;m[FINALFLAG]=0xA5;put(m,MASK,0xDEADBEEF)
    return m
def public(m):return{p:v for p,v in m.items()if not STACK-640<=p<STACK+544}
def wire(m):return b''.join(bytes(m[p+i]for i in range(n))for p,n in REGIONS)
def effect(m,c,target,args,ordinal,occurrence):
    put(m,MARK,0x13570000+ordinal)
    if c.mutation==1 and target==INIT:
        i=(c.seed+3)%25;put(m,actor(i),1);m[actor(i)+0x65]=0;m[actor(i)+0x274]=129;m[STARTFLAG]=0xB6
    elif c.mutation==2 and target==UPDATE and occurrence==1:put(m,actor((args[1]+1)%25),0)
    elif c.mutation==3 and target==UPDATE and occurrence==1:
        p=actor((args[1]+2)%25);put(m,p,1);m[p+0x65]=0
    elif c.mutation==4 and target==UPDATE and occurrence==1:m[actor((args[1]+3)%25)+0x65]=0
    elif c.mutation==5 and target==UPDATE:put(m,args[0],0)
    elif c.mutation==6 and target==ATTACH:
        for i in range(25):put(m,actor(i),1 if (i+c.seed)%2==0 else 0)
    elif c.mutation==7 and target==POST:m[ENABLE]=0 if c.enable else 255
    elif c.mutation==8 and target==OPTION:m[FINALFLAG]=0xAB
    elif c.mutation==9 and target==COPY and occurrence==1:
        i=(args[0]-BASE)//STRIDE;put(m,actor((i+1)%25),0)
    elif c.mutation==10 and target==INIT:
        for i in range(25):put(m,actor(i),0)
    elif c.mutation==11 and target==UPDATE and occurrence==1:put(m,MASK,0xF00D0000)
    elif c.mutation==12 and target==COPY and occurrence==1:m[ENABLE]=0 if c.enable else 255
def reference(initial,c):
    m=dict(initial);calls=[];observations=[];writes=[];occurrences={};ordinal=0
    def call(target,*args):
        nonlocal ordinal
        args=tuple(map(U,args));assert len(args)==ARGC[target];calls.append((target,args));observations.append((target,args,wire(m)));occurrences[target]=occurrences.get(target,0)+1
        if target==BZERO:
            for j in range(args[1]):m[args[0]+j]=0
        else:ordinal+=1;effect(m,c,target,args,ordinal,occurrences[target])
    def store(p,value,n=4):
        put(m,p,U(value),n);writes.append(('W',p,n,value&((1<<(8*n))-1)))
    call(INIT);store(STARTFLAG,0,1);store(MASK,0);maximum=0
    for i in range(25):
        ident=m[actor(i)+0x274]
        if ident:store(MASK,read(m,MASK)|(1<<((ident+31)&31)))
    call(BZERO,depth_pointer(c),25);depths=[0]*25
    for i in range(25):
        p=actor(i)
        if read(m,p)!=0:
            if m[p+0x65]!=0:
                cursor=p;depths[i]=0;budget=0
                while m[cursor+0x65]!=0:
                    budget+=1;assert budget<=26,('Cyclic ordinary fixture',c,i)
                    index=m[cursor+0x65]-1;assert 0<=index<26;cursor=actor(index);depths[i]=(depths[i]+1)&255
                maximum=max(maximum,depths[i])
            else:call(UPDATE,p,i)
    ordered=[i for level in range(1,maximum+1)for i in range(25)if depths[i]==level]
    for i in ordered:call(UPDATE,actor(i),i)
    call(ATTACH)
    for i in range(25):
        if read(m,actor(i))!=0:call(COPY,actor(i))
    call(POST)
    if m[ENABLE]==0:call(OPTION,0)
    store(FINALFLAG,0,1)
    return m,calls,observations,writes
@lru_cache(maxsize=1)
def helper_code():
    rom=(R/'conker/conker.us.bin').read_bytes();pins=json.loads((B/'fingerprints.json').read_bytes());assert hashlib.sha256(rom).hexdigest()==pins['inputs']['conker/conker.us.bin'];elf=(B/'conker/build/conker.us.elf').read_bytes()
    rows=list(csv.reader((B/'conker/retail_layout.us.txt').read_text().splitlines()))[1:];row=next(r for r in rows if r[2]=='bzero');start,end=int(row[3],0),int(row[4],0);assert start==BZERO;size=end-start;at=start-0x10000000;data=rom[at:at+size];off=elf_slot_offset(elf,start,size);assert data==elf[off:off+size]
    p=O/'original-helper-bzero.bin'
    if p.exists():assert p.read_bytes()==data
    else:p.write_bytes(data)
    return dict(zip(range(start,end,4),struct.unpack('>%dI'%(size//4),data)))
class Oracle(FactoryOracle):
    def __init__(self,words,c,initial=None):
        super().__init__(words,fixture(c)if initial is None else initial,c,entry=ENTRY,s={},arguments=(),connected=helper_code());self.before=self.r[:];self.before_f=self.f[:];self.observations=[];self.root_writes=[]
    def put(self,p,v,n):
        super().put(p,v,n)
        if getattr(self,'recording',False)and getattr(self,'own_instruction',False)and ENTRY<=self.current_pc<ENTRY+704 and not STACK-640<=p<STACK+544:self.root_writes.append(('W',p,n,v&((1<<(8*n))-1)))
    def record_call(self,t):
        assert t in ARGC,hex(t);a=tuple(map(U,self.arguments(ARGC[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append((t,a,wire(self.memory)))
        if t==BZERO:assert a==(depth_pointer(self.case),25)
    def hook(self,t):
        assert t!=BZERO and t in ARGC;args=self.calls[-1][1];ordinal=sum(k!=BZERO for k,_ in self.calls);occurrence=sum(k==t for k,_ in self.calls);effect(self.memory,self.case,t,args,ordinal,occurrence)
        for i in range(5):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
        self.f[:20]=[0xA5000000+i for i in range(20)];self.r[2]=0xDEADBEEF;self.hi=0xA5000010;self.lo=0xA5000011
def compare(words,c,initial=None):
    initial=fixture(c)if initial is None else initial;want,calls,observations,writes=reference(initial,c);m=Oracle(words,c,initial);m.run();a,b=public(m.memory),public(want)
    assert a==b,(c,'public',[(hex(p),a.get(p),b.get(p))for p in sorted(a.keys()|b.keys())if a.get(p)!=b.get(p)][:8])
    assert m.calls==calls,(c,'calls',[(j,a,b)for j,(a,b)in enumerate(zip(m.calls,calls))if a!=b][:2],len(m.calls),len(calls))
    assert m.observations==observations,(c,'provider boundary entire public state')
    assert m.root_writes==writes,(c,'root writes',m.root_writes,writes)
    assert all(m.r[i]==m.before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==m.before_f[20:],(c,'saved ABI')
    return m
def cases():
    rows=[Case(pattern=p,masks=ms,mutation=mu,enable=e)for p,ms,mu,e in itertools.product(range(8),range(5),range(13),(0,1,255))if(p*7+ms*11+mu*17+e)%47==0]
    rows +=[Case(pattern=p,masks=2,mutation=mu,enable=e)for p,mu,e in itertools.product((1,2,3,5),range(13),(0,255))if(p+mu+e)%7==0]
    rows=[replace(c,seed=j,phase=8 if j&1 else 0)for j,c in enumerate(rows)]
    seen=set()
    for c in rows:
        values=(0,)*25 if c.masks==0 else tuple((i+c.seed)%32+1 for i in range(25))if c.masks==1 else tuple((i*13+c.seed*47)&255 for i in range(25))if c.masks==2 else(255,)*25 if c.masks==3 else(0,1,16,17,31,32,33,127,128,255)
        seen.update(values)
    remaining=set(range(256))-seen
    while remaining:
        gain,seed=max((len({(i*13+seed*47)&255 for i in range(25)}&remaining),seed)for seed in range(1000,1256))
        assert gain>0;rows.append(Case(seed=seed,phase=8 if seed&1 else 0,pattern=1,masks=2,enable=255 if seed&1 else 0));remaining-={(i*13+seed*47)&255 for i in range(25)}
    return rows
def main():
    dest=O/'model-v9.json';assert not dest.exists();truth=struct.unpack('>176I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),SYMBOLS));rows=cases();vis=set();values=set()
    assert SYMBOLS['D_800D121C']==SYMBOLS['D_800CC2D0']+25*STRIDE
    for j,c in enumerate(rows):
        initial=fixture(c);values.update(initial[actor(i)+0x274]for i in range(25))
        for label,words in(('retail',truth),('raw',raw)):
            m=compare(words,c)
            if label=='retail':vis.update(m.visits)
        if j%25==0:print('CASES',j,flush=True)
    assert values==set(range(256)),len(values)
    (O/'cases-v9.json').write_text(json.dumps([c.__dict__ for c in rows],indent=2)+'\n')
    row=dict(passed=True,cases=len(rows),runs=2*len(rows),raw_words=175,retail_words=176,frame=136,actual_original_bzero_connected=True,immutable_helper_code_cached_after_exact_ROM_hash_and_whole_ELF_slot_check=True,private_depth_buffer_SP_offset=60,private_order_buffer_SP_offset=88,public_wire_bytes=sum(n for _,n in REGIONS),all_public_bytes_all_child_arguments_all_call_boundary_snapshots_root_writes_saved_ABI_equal=True,all256_maskId_bytes_tested=True,ordinary_fixtures_acyclic_valid_actor_storage=True,fixed_table_end_alias_preserved=True,void_V0_not_observed=True,retail_words_visited=sum(ENTRY<=p<ENTRY+704 for p in vis),unvisited_retail_indices=[j for j in range(176)if ENTRY+4*j not in vis],source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
