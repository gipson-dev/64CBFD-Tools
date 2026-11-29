"""Fresh connected guest screen for the complete pair and original lookup.

Finite executions are screening evidence, not a whole-state symbolic proof or
production credit. All public bytes, private memory, calls, ordered FP operands,
FCSR and the machine pointer return are checked independently of scratch roles.
"""
from pathlib import Path
from tools.experiments import game_coordinate_bounds_update_15039ed0_packet as target_packet
from dataclasses import dataclass,replace
import itertools,json,struct,sys
root=target_packet.ROOT;out=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits
from tools.tests.game_state_command_update_150f5a54_reference import calc,less
from tools.experiments.game_coordinate_bounds_update_15039ed0_projection import project
U=lambda x:x&0xffffffff
PROVIDER,WRAPPER,LOOKUP=0x15039a78,0x15039ed0,0x15039a54
TABLE,SLOTS,OBJECT,VALUES=0x80098068,0x800cc5e8,0x50000,0x70000
FN={PROVIDER:'func_15039A78',WRAPPER:'func_15039ED0',LOOKUP:'func_15039A54'}

@dataclass(frozen=True)
class Case:
    x:int=bits(0.);y:int=bits(0.);mode:int=1;index:int=0
    object_state:int=1;outputs:bool=True;alias:int=0;phase:int=0;seed:int=0;fcsr:int=0
    bounds:tuple=tuple(bits(v)for v in(10.,-10.,20.,-20.,3.,4.))
    fallback_x:int=bits(101.);fallback_y:int=bits(202.)

def active_table(entry,c):return U(TABLE+(0 if entry==PROVIDER else c.mode)*24)
def pointers(entry,c):
    table=active_table(entry,c);x,y=VALUES,VALUES+4;ox,oy=(VALUES+16,VALUES+20)if c.outputs else(0,0xbad00000)
    if c.alias==1:y=x
    elif c.alias==2:ox,oy=x,y
    elif c.alias==3:ox,oy=y,x
    elif c.alias==4:ox,oy=table,table+4
    elif c.alias==5:x,y=table+16,table+8
    elif c.alias==6:ox,oy=table+20,table+8
    elif c.alias==7:ox,oy=y,table+16
    elif c.alias==8:x,y,ox,oy=VALUES+20,VALUES+16,VALUES+16,VALUES+20
    elif c.alias==9:ox=oy=x
    return x,y,ox,oy

def fixture(entry,c):
    memory={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-512,512)}
    for base,n in[(OBJECT,64),(VALUES,64)]:memory.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    table=active_table(entry,c)
    for base in{TABLE,table}:
        for i,value in enumerate(c.bounds):put(memory,U(base+4*i),value)
    slot=U(SLOTS+U(c.index)*812);put(memory,slot,OBJECT if c.object_state else 0)
    put(memory,OBJECT+44,0x100 if c.object_state==2 else 7)
    x,y,ox,oy=pointers(entry,c);put(memory,x,c.x);put(memory,y,c.y)
    return memory

def arguments(entry,c):
    p=pointers(entry,c)
    return tuple(map(U,((*p,c.fallback_x,c.fallback_y,c.index)if entry==PROVIDER else(c.mode,*p,c.fallback_x,c.fallback_y,c.index))))

def public(memory):return{p:v for p,v in memory.items()if not STACK-512<=p<STACK+528}

def reference(entry,c,initial):
    m=dict(initial);x,y,ox,oy=pointers(entry,c);table=active_table(entry,c);fcsr=c.fcsr;operations=[]
    def comparison(a,b):
        nonlocal fcsr
        operations.append((60,a,b));predicate,flags=less(a,b)
        fcsr=(fcsr&~(0x3f000|0x800000))|flags|(0x800000 if predicate else 0)
        return predicate
    def arithmetic(a,b,fn):
        nonlocal fcsr
        operations.append((fn,a,b));value,flags=calc(a,b,fn,fcsr&3)
        fcsr=(fcsr&~0x3f000)|flags;return value
    def get(i):return read(m,U(table+4*i))
    def clamp(p,lo,hi):
        value=read(m,p);lower=get(lo)
        value=lower if comparison(value,lower) else get(hi)if comparison(get(hi),value)else value
        put(m,p,value)
    expanded=entry==WRAPPER and c.mode!=0
    if not expanded:
        object=read(m,U(SLOTS+U(c.index)*812));expanded=object!=0 and read(m,U(object+44))!=0x100
    if expanded:
        margin=get(4);value=read(m,x)
        outside=comparison(arithmetic(get(0),margin,0),value)
        if not outside:outside=comparison(value,arithmetic(get(1),margin,1))
        if outside:
            put(m,x,c.fallback_x);put(m,y,c.fallback_y)
            if ox:put(m,ox,read(m,x));put(m,oy,read(m,y))
        else:
            if ox:put(m,ox,value);put(m,oy,read(m,y))
            clamp(x,1,0)
            upper=get(2);margin=get(5);value=read(m,y)
            outside=comparison(arithmetic(upper,margin,0),value)
            if not outside:outside=comparison(value,arithmetic(get(3),margin,1))
            if outside:put(m,y,c.fallback_y)
            else:clamp(y,3,2)
    else:clamp(x,1,0);clamp(y,3,2)
    calls=[]
    if entry==WRAPPER and c.mode==0:calls.append((PROVIDER,arguments(PROVIDER,c)))
    calls.append((LOOKUP,(U(c.index),0 if entry==PROVIDER else U(c.mode))))
    return public(m),calls,table,fcsr,operations

class Oracle(FactoryOracle):
    def __init__(self,entry,c,bodies):
        initial=fixture(entry,c);code={}
        for address,words in bodies.items():code.update(zip(range(address,address+4*len(words),4),words))
        super().__init__(bodies[entry],initial,c,entry=entry,connected=code,arguments=arguments(entry,c))
        self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000);self.fp_events=[]
        self.f[:20]=[U(0x3f000000+c.seed*31+i)for i in range(20)]
    def execute(self,w):
        op,fmt,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and fmt==16 and fn in(0,1,60):
            a,b=self.f[fs],self.f[rt];self.fp_events.append((fn,a,b))
            if fn==60:
                self.condition,flags=less(a,b);self.fcsr=(self.fcsr&~(0x3f000|0x800000))|flags|(0x800000 if self.condition else 0)
            else:self.f[fd],flags=calc(a,b,fn,self.fcsr&3);self.fcsr=(self.fcsr&~0x3f000)|flags
            self.r[0]=0
        elif op==17 and fmt==16 and fn==6:self.f[fd]=self.f[fs]
        else:super().execute(w)
    def record_call(self,target):
        assert target in(PROVIDER,LOOKUP),hex(target)
        args=tuple(map(U,self.arguments(7 if target==PROVIDER else 2)))
        self.calls.append((target,args));self.events.append(('CALL',target,args))
    def hook(self,target):raise AssertionError(('Unconnected provider',hex(target)))

def corpus():
    values=[bits(v)for v in(-14.,-13.,-10.,-0.,0.,10.,13.,14.,-24.,20.,24.)]
    values+=[0x7f800000,0xff800000,0x7fc12345]
    rows=[]
    for n,(x,y)in enumerate(itertools.product(values,repeat=2)):
        for mode,obj in[(0,0),(0,1),(0,2),(1,1),(2,1)]:
            rows.append(Case(x=x,y=y,mode=mode,object_state=obj,outputs=n%2==0,index=n%7,phase=8*(n%2),seed=n,fcsr=n%4|0x24))
    for alias in range(1,10):
        for mode,obj in[(0,0),(0,1),(0,2),(1,1),(2,1)]:
            for x,y in[(bits(-13.),bits(24.)),(bits(7.),bits(-5.)),(0x7fc12345,0x80000000)]:
                rows.append(Case(x=x,y=y,mode=mode,object_state=obj,alias=alias,phase=8*(alias%2),seed=alias,fcsr=alias%4|0x24))
    for mode,index in itertools.product((0,1,0x7fffffff,0x80000000,0xffffffff),(0,0x7fffffff,0x80000000,0xffffffff)):
        rows.append(Case(mode=mode,index=index,x=bits(8.),y=bits(-12.)))
    return rows

def main():
    target_packet.prepare()
    projected={};raw={};original={}
    for address,fn in FN.items():
        original[address]=list(struct.unpack('>'+str((out/(fn+'-original.bin')).stat().st_size//4)+'I',(out/(fn+'-original.bin')).read_bytes()))
        if address==LOOKUP:raw[address]=projected[address]=original[address]
        else:
            row=project(fn);raw[address]=row['raw_words_bound'];projected[address]=row['projected']
    streams=[original,raw,projected];cases=0;coverage={fn:set()for fn in FN.values()};boundaries=set();initials=corpus()
    for entry in(PROVIDER,WRAPPER):
        selected=[c for c in initials if entry==WRAPPER or c.mode==0]
        for c in selected:
            expected=reference(entry,c,fixture(entry,c));models=[Oracle(entry,c,s).run()for s in streams]
            for i,m in enumerate(models):
                actual=(public(m.memory),m.calls,m.r[2],m.fcsr,m.fp_events)
                assert actual==expected,('Semantic mismatch',hex(entry),i,c,[(j,a,b)for j,(a,b)in enumerate(zip(actual,expected))if a!=b][:2])
            assert models[0].memory==models[1].memory==models[2].memory,('Private/public memory mismatch',hex(entry),c)
            for pc in models[0].visits:
                for address,fn in FN.items():
                    if address<=pc<address+4*len(original[address]):coverage[fn].add((pc-address)//4)
            boundaries.add((entry,c.mode==0,c.object_state,c.alias,c.outputs));cases+=1
    q=dict(cases=cases,streams=3,executions=cases*3,original_complete_pair_and_lookup_connected=True,
           complete_public_bytes_private_memory_calls_return_FP_operands_FCSR_equal=True,
           roots=['func_15039A78','func_15039ED0'],aliases=9,sparse_full_word_indices_and_modes=True,
           original_word_coverage={fn:len(v)for fn,v in coverage.items()},
           unvisited_original_indices={fn:sorted(set(range(len(original[address])))-coverage[fn])for address,fn in FN.items()},
           raw_literal_scratch_GPR_FPR_EPC_parity_claimed=False,symbolic_whole_state_proof=False,
           source_installed=target_packet.installed(),matching_credit=0)
    (out/'guest-pair-probe.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
